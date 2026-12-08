"""ABSmod: discrete-event simulation in the Activity-Object world view.

A Python port of ABSmodJ by Gilbert Arbez, the companion library for
CSI4124/SYS5110 (Birta & Arbez, *Modelling and Simulation*).

You describe a system as a set of rules: what can happen, when it can happen,
and how long it takes. The framework runs these rules forward in simulated time
and records how the system behaved.

A model is a subclass of ``AOSimulationModel`` holding:

- Entities: ordinary attributes, such as how many customers are waiting or
  whether a server is busy.
- Behaviour classes: one small class per thing that can happen.
- Recorders: one per quantity you want to measure.
- A ``test_preconditions`` method: called after every event, it decides what
  can start. Most of a model's logic is there.

Randomness comes from numpy. Hold a ``numpy.random.default_rng(seed)`` on the
model, and a run is reproducible from its seed.
"""

from .behaviour import (
    Action,
    Activity,
    Behaviour,
    ConditionalAction,
    ConditionalActivity,
    ConditionalInterruptibleActivity,
    InterruptibleActivity,
    ScheduledAction,
)
from .engine import AOSimulationModel
from .recording import Recorder
from .schedule import ScheduleEntry, ScheduleList
from .stats import TrajectoryStats, trajectory_stats

__version__ = "0.1.0"

__all__ = [
    "AOSimulationModel",
    "Behaviour",
    "Action",
    "ScheduledAction",
    "ConditionalAction",
    "Activity",
    "ConditionalActivity",
    "InterruptibleActivity",
    "ConditionalInterruptibleActivity",
    "Recorder",
    "TrajectoryStats",
    "trajectory_stats",
    "ScheduleEntry",
    "ScheduleList",
]
