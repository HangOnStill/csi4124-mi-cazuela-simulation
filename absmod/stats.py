"""Time-weighted statistics for trajectories.

For samples, use numpy directly, e.g. ``recorder.values.mean()``.
"""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class TrajectoryStats:
    """Summary of a trajectory over an observation interval."""

    mean: float
    """Time-weighted average: area divided by the length of the interval."""
    variance: float
    """Time-weighted population variance."""
    std_dev: float
    """Square root of ``variance``."""
    min: float
    max: float
    min_time: float
    """A time at which the minimum was attained."""
    max_time: float
    """A time at which the maximum was attained."""
    area: float
    """Area under the trajectory: the time-weighted total."""
    duration: float
    """Length of the observation interval."""
    n_points: int
    """How many values were recorded."""


def trajectory_stats(times, values, t0: float, tf: float) -> TrajectoryStats:
    """Summarise a step trajectory over the interval ``[t0, tf]``.

    Each value holds until the next recorded time; the last one holds until
    ``tf``. Only the part inside ``[t0, tf]`` counts toward the mean, variance
    and area. The minimum and maximum are taken over all recorded values.

    Parameters
    ----------
    times : array_like
        When each value took effect. Must be non-decreasing.
    values : array_like
        The value taking effect at each time.
    t0, tf : float
        Start and end of the observation interval.

    Returns
    -------
    TrajectoryStats
        Time-weighted mean, variance, extremes and area.

    Raises
    ------
    ValueError
        If the inputs are empty, differ in length or are not non-decreasing in
        time, if ``tf <= t0``, or if the first time is after ``t0``.
    """
    t = np.asarray(times, dtype=float)
    v = np.asarray(values, dtype=float)

    if t.shape != v.shape:
        raise ValueError(f"times and values differ in length: {t.size} vs {v.size}")
    if t.size == 0:
        raise ValueError("cannot summarise an empty trajectory")
    if tf <= t0:
        raise ValueError(f"empty observation interval: t0={t0}, tf={tf}")
    if np.any(np.diff(t) < 0):
        raise ValueError("times must be non-decreasing")
    if t[0] > t0:
        raise ValueError(
            f"first recorded time {t[0]} is after t0={t0}: the value before "
            "it is unknown. Record the initial value at the start of the run."
        )

    # Each value holds from its own time to the next one; the last runs to tf.
    # Clipping to the interval handles a warm-up cut and any stray points.
    starts = np.clip(t, t0, tf)
    ends = np.clip(np.append(t[1:], tf), t0, tf)
    widths = ends - starts

    area = float(np.sum(v * widths))
    area_sq = float(np.sum(v * v * widths))
    duration = float(tf - t0)

    mean = area / duration
    mean_squares = area_sq / duration
    # Population variance, and never negative through rounding.
    variance = max(mean_squares - mean * mean, 0.0)

    i_min = int(np.argmin(v))
    i_max = int(np.argmax(v))

    return TrajectoryStats(
        mean=mean,
        variance=variance,
        std_dev=float(np.sqrt(variance)),
        min=float(v[i_min]),
        max=float(v[i_max]),
        min_time=float(t[i_min]),
        max_time=float(t[i_max]),
        area=area,
        duration=duration,
        n_points=int(v.size),
    )
