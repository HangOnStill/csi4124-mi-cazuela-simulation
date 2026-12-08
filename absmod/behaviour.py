"""The vocabulary for describing what happens in a model.

Everything in a system is one of two kinds of thing:

- Actions are instantaneous. A customer walks in; a car arrives. No duration.
- Activities have a duration. Serving a customer; unloading a ship. They have a
  beginning and an end.

The classes below are almost empty on purpose. They exist to set what shape each
kind of behaviour has. You need to override the methods to make them functional.
"""

from abc import ABC, abstractmethod


class Behaviour(ABC):
    """Base class of all behaviours (actions and activities).

    Parameters
    ----------
    model : AOSimulationModel
        The model the behaviour belongs to, available as ``self.model``.
    """

    def __init__(self, model):
        self.model = model


# --------------------------------------------------------------------------
# Actions: instantaneous
# --------------------------------------------------------------------------

class Action(Behaviour):
    """Base class of all actions (instantaneous behaviours)."""

    @abstractmethod
    def action_event(self) -> None:
        """What changes when the action takes place."""


class ScheduledAction(Action):
    """An action that schedules the next time it takes place."""

    @abstractmethod
    def time_set(self) -> float | None:
        """The next time the action takes place.

        Returns
        -------
        float or None
            An absolute clock time, or None if the action does not take place
            again.
        """


class ConditionalAction(Action):
    """An action that takes place when its precondition becomes true."""

    @staticmethod
    def precondition(model) -> bool:
        """Whether the action should take place, given the model's state.

        Never called by the engine. You need to call it yourself from the
        model's ``test_preconditions``.

        Parameters
        ----------
        model : AOSimulationModel
            The model whose state is tested.

        Returns
        -------
        bool
            True if the precondition holds.
        """
        return True


# --------------------------------------------------------------------------
# Activities: behaviours with a duration
# --------------------------------------------------------------------------

class Activity(Behaviour):
    """Base class of all activities (behaviours with a duration)."""

    @abstractmethod
    def starting_event(self) -> None:
        """What changes when the activity begins."""

    @abstractmethod
    def duration(self) -> float:
        """How long the activity takes.

        Returns
        -------
        float
            A length of time, not a finishing time.
        """

    @abstractmethod
    def terminating_event(self) -> None:
        """What changes when the activity finishes."""


class ConditionalActivity(Activity):
    """An activity that starts when its precondition becomes true."""

    @staticmethod
    def precondition(model) -> bool:
        """Whether the activity can begin, given the model's state.

        Never called by the engine. You need to call it yourself from the
        model's ``test_preconditions``.

        Parameters
        ----------
        model : AOSimulationModel
            The model whose state is tested.

        Returns
        -------
        bool
            True if the precondition holds.
        """
        return True


class InterruptibleActivity(Activity):
    """An activity that can be interrupted before it finishes."""

    @abstractmethod
    def interruption_precondition(self) -> int:
        """Which interruption applies now, if any.

        Returns
        -------
        int
            0 if none, otherwise a number identifying the interruption.
        """

    @abstractmethod
    def interruption_event(self, interrupt_id: int) -> None:
        """What changes when an interruption takes place.

        Parameters
        ----------
        interrupt_id : int
            The number returned by ``interruption_precondition``.
        """

    @abstractmethod
    def preemption_event(self) -> None:
        """What changes when the activity is cut short instead of finishing."""


class ConditionalInterruptibleActivity(InterruptibleActivity):
    """An interruptible activity that starts when its precondition becomes true."""

    @staticmethod
    def precondition(model) -> bool:
        """Whether the activity can begin, given the model's state.

        Never called by the engine. You need to call it yourself from the
        model's ``test_preconditions``.

        Parameters
        ----------
        model : AOSimulationModel
            The model whose state is tested.

        Returns
        -------
        bool
            True if the precondition holds.
        """
        return True
