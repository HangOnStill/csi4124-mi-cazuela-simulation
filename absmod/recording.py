"""Recording measurements during a run.

Nothing is recorded automatically. You need to call ``Recorder.put`` yourself
from event code.
"""

import numpy as np


class Recorder:
    """Collects ``(time, value)`` pairs during a run.

    Use it for samples (one value per occurrence, such as a waiting time) or
    trajectories (a value that changes in steps, such as a queue length).

    Parameters
    ----------
    name : str, default ""
        Label shown when the recorder is printed.
    """

    def __init__(self, name: str = ""):
        self.name = name
        self._times: list[float] = []
        self._values: list[float] = []

    def put(self, time: float, value: float) -> None:
        """Record ``value`` at ``time``.

        Parameters
        ----------
        time : float
            Usually ``self.model.clock``.
        value : float
            The measured value.
        """
        self._times.append(float(time))
        self._values.append(float(value))

    @property
    def times(self) -> np.ndarray:
        """Recorded times, in the order recorded."""
        return np.asarray(self._times, dtype=float)

    @property
    def values(self) -> np.ndarray:
        """Recorded values, in the order recorded."""
        return np.asarray(self._values, dtype=float)

    def clear(self) -> None:
        """Discard everything recorded so far."""
        self._times.clear()
        self._values.clear()

    def __len__(self) -> int:
        return len(self._times)

    def __repr__(self) -> str:
        label = f" {self.name!r}" if self.name else ""
        return f"<Recorder{label} {len(self._times)} points>"
