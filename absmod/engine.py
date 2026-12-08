"""The simulation engine: the clock, the pending-event list, and the run loop.

Subclass ``AOSimulationModel`` to build a model.

The engine does not advance time in fixed steps. It keeps a list of scheduled
events, moves the clock to the earliest one and applies it. It then calls the
model's ``test_preconditions``, which starts whatever has become possible. This
repeats until the run stops.
"""

from abc import ABC, abstractmethod

from .behaviour import (
    Action,
    Activity,
    Behaviour,
    InterruptibleActivity,
    ScheduledAction,
)
from .schedule import ScheduleEntry, ScheduleList


class AOSimulationModel(ABC):
    """Base class for an Activity-Object simulation model."""

    #: Current simulated time.
    clock: float
    #: Start of the observation interval.
    time0: float
    #: End of the observation interval. Set when the run stops.
    timef: float

    # ------------------------------------------------------------------
    # Setting up
    # ------------------------------------------------------------------

    def init_model(self, start_time: float = 0.0, end_time: float | None = None) -> None:
        """Prepare the clock and the empty schedule. Call this first.

        Parameters
        ----------
        start_time : float, default 0.0
            Initial clock value and start of the observation interval.
        end_time : float or None, default None
            Time at which the run stops. If None, no stop time is scheduled.
        """
        self.time0 = self.clock = float(start_time)
        self.timef = float(start_time)
        self._sbl = ScheduleList()
        #: Interruptible activities currently running.
        self.esbl: list[ScheduleEntry] = []
        if end_time is not None:
            self._sbl.add(None, end_time)

    # ------------------------------------------------------------------
    # Methods to override
    # ------------------------------------------------------------------

    @abstractmethod
    def test_preconditions(self) -> None:
        """Start whatever can start, given the model's state.

        Called by the engine after every event. This is where conditional and
        interruptible behaviours are handled. Test each precondition with
        ``while``, so a behaviour starts as many times as its precondition
        allows. Starting a behaviour must eventually make its precondition
        false, otherwise the loop never ends.

        Examples
        --------
        ::

            def test_preconditions(self):
                # Conditional action: takes place immediately.
                while MyAction.precondition(self):
                    MyAction(self).action_event()

                # Conditional activity: starts, and is scheduled to finish.
                while MyActivity.precondition(self):
                    self.schedule_activity(MyActivity(self))
        """

    def event_occurred(self) -> None:
        """Called by the engine after every event, after ``test_preconditions``.

        Use it to record trajectory values or print debugging output.
        """

    def implicit_stop_condition(self) -> bool:
        """Whether the run should stop now, given the model's state.

        Returns
        -------
        bool
            True to stop the run. The default always returns False.
        """
        return False

    # ------------------------------------------------------------------
    # Running
    # ------------------------------------------------------------------

    def run_simulation(self) -> None:
        """Run until a stop time, a stop condition, or an empty schedule."""
        while True:
            entry = self._sbl.pop()

            if entry is None:
                # Nothing left to happen: no pending actions or activities,
                # and no stop time. The run ends here.
                self.timef = self.clock
                break

            self.clock = entry.time

            if entry.behaviour is None:  # the stop entry
                self.timef = self.clock
                break

            beh = entry.behaviour
            if isinstance(beh, InterruptibleActivity):
                self._esbl_discard(entry)

            if isinstance(beh, Activity):
                beh.terminating_event()
            elif isinstance(beh, Action):
                beh.action_event()
                if isinstance(beh, ScheduledAction):
                    self.schedule_action(beh)
            else:
                raise TypeError(
                    f"{type(beh).__name__} cannot be scheduled: it is "
                    "neither an activity nor an action"
                )

            self.test_preconditions()
            self.event_occurred()

            if self.implicit_stop_condition():
                self.timef = self.clock
                break

    # ------------------------------------------------------------------
    # Scheduling
    # ------------------------------------------------------------------

    def schedule_action(self, action: ScheduledAction) -> ScheduleEntry | None:
        """Schedule an action at the time its ``time_set`` returns.

        Call it once to start the action. The engine reschedules it after each
        occurrence.

        Parameters
        ----------
        action : ScheduledAction
            The action to schedule.

        Returns
        -------
        ScheduleEntry or None
            The new entry, or None if ``time_set`` returned None.

        Raises
        ------
        ValueError
            If ``time_set`` returns a time before the current clock.
        """
        time = action.time_set()
        if time is None:
            return None
        if time < self.clock:
            raise ValueError(
                f"{type(action).__name__}.time_set() returned {time}, before the "
                f"current time {self.clock}: it must return an absolute time"
            )
        return self._sbl.add(action, time)

    def schedule_activity(self, activity: Activity) -> ScheduleEntry:
        """Start an activity and schedule it to finish after its ``duration``.

        Calls the activity's ``starting_event``.

        Parameters
        ----------
        activity : Activity
            The activity to start.

        Returns
        -------
        ScheduleEntry
            The new entry, due when the activity finishes.

        Raises
        ------
        ValueError
            If ``duration`` returns a negative number or NaN.
        """
        activity.starting_event()
        duration = activity.duration()
        if not duration >= 0:  # also catches NaN
            raise ValueError(
                f"{type(activity).__name__}.duration() returned {duration}: "
                "it must be a non-negative length"
            )
        return self._sbl.add(activity, self.clock + duration)

    def schedule_interruptible_activity(
        self, activity: InterruptibleActivity
    ) -> ScheduleEntry:
        """Like ``schedule_activity``, and also add the activity to ``esbl``.

        Parameters
        ----------
        activity : InterruptibleActivity
            The activity to start.

        Returns
        -------
        ScheduleEntry
            The new entry, due when the activity finishes.
        """
        entry = self.schedule_activity(activity)
        self.esbl.append(entry)
        return entry

    def cancel(self, target: Behaviour | ScheduleEntry) -> ScheduleEntry | None:
        """Unschedule a behaviour, or a specific scheduled entry.

        If a behaviour is scheduled more than once, the earliest entry is
        removed.

        Parameters
        ----------
        target : Behaviour or ScheduleEntry
            The behaviour to unschedule, or the specific entry to remove.

        Returns
        -------
        ScheduleEntry or None
            The entry removed, or None if it was not scheduled.
        """
        if isinstance(target, ScheduleEntry):
            entry = target
        else:
            entry = self._sbl.find(target)
            if entry is None:
                return None
        if not self._sbl.cancel(entry):
            return None
        self._esbl_discard(entry)
        return entry

    def preempt(self, behaviour_class: type) -> Behaviour | None:
        """Unschedule the first activity of ``behaviour_class`` in ``esbl``.

        Does not call the activity's ``preemption_event``.

        Parameters
        ----------
        behaviour_class : type
            The class of activity to interrupt. Subclasses also match.

        Returns
        -------
        Behaviour or None
            The activity removed, or None if none was found.
        """
        for entry in list(self.esbl):
            if isinstance(entry.behaviour, behaviour_class):
                self.cancel(entry)
                return entry.behaviour
        return None

    def _esbl_discard(self, entry: ScheduleEntry) -> None:
        """Drop ``entry`` from the esbl, by identity, if present."""
        for i, e in enumerate(self.esbl):
            if e is entry:
                del self.esbl[i]
                return

    # ------------------------------------------------------------------
    # Debugging
    # ------------------------------------------------------------------

    def show_sbl(self) -> None:
        """Print everything pending, earliest first."""
        print(f"--- pending at t={self.clock:g} ---")
        for entry in self._sbl.entries():
            what = "STOP" if entry.behaviour is None else type(entry.behaviour).__name__
            print(f"  {entry.time:10.4f}  {what}")
        print("---")

    def show_esbl(self) -> None:
        """Print the interruptible activities currently running."""
        print(f"--- interruptible at t={self.clock:g} ---")
        for entry in self.esbl:
            print(f"  {entry.time:10.4f}  {type(entry.behaviour).__name__}")
        print("---")
