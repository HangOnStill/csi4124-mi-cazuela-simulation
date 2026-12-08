"""The pending-event list.

Used internally by the engine. Models do not use it directly.

Entries due at the same time come out in the order they were added, so runs are
reproducible.
"""

import heapq
import itertools
import math


class ScheduleEntry:
    """One scheduled behaviour and the time it is due.

    A ``behaviour`` of None marks the stop entry.
    """

    __slots__ = ("time", "behaviour", "seq", "cancelled")

    _counter = itertools.count()

    def __init__(self, behaviour, time: float):
        self.behaviour = behaviour
        self.time = float(time)
        self.seq = next(ScheduleEntry._counter)
        self.cancelled = False

    def __lt__(self, other: "ScheduleEntry") -> bool:
        if self.time != other.time:
            return self.time < other.time
        return self.seq < other.seq

    def __repr__(self) -> str:
        what = "STOP" if self.behaviour is None else type(self.behaviour).__name__
        flag = " (cancelled)" if self.cancelled else ""
        return f"<ScheduleEntry t={self.time:g} {what}{flag}>"


class ScheduleList:
    """A time-ordered list of pending entries."""

    def __init__(self):
        self._heap: list[ScheduleEntry] = []
        self._live = 0

    def __len__(self) -> int:
        return self._live

    def add(self, behaviour, time: float) -> ScheduleEntry:
        """Schedule ``behaviour`` at ``time`` and return the new entry."""
        entry = ScheduleEntry(behaviour, time)
        if math.isnan(entry.time):
            raise ValueError("cannot schedule at time NaN")
        heapq.heappush(self._heap, entry)
        self._live += 1
        return entry

    def pop(self) -> ScheduleEntry | None:
        """Remove and return the earliest live entry, or None if empty."""
        while self._heap:
            entry = heapq.heappop(self._heap)
            if entry.cancelled:
                continue
            self._live -= 1
            return entry
        return None

    def cancel(self, entry: ScheduleEntry) -> bool:
        """Flag ``entry`` as cancelled. Returns False if already cancelled."""
        if entry.cancelled:
            return False
        entry.cancelled = True
        self._live -= 1
        return True

    def entries(self) -> list[ScheduleEntry]:
        """Every live entry, earliest first."""
        return sorted(e for e in self._heap if not e.cancelled)

    def find(self, behaviour) -> ScheduleEntry | None:
        """The earliest live entry scheduling ``behaviour``, or None."""
        for entry in self.entries():
            if entry.behaviour is behaviour:
                return entry
        return None
