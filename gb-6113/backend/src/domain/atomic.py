from .groups import *  # noqa: F401,F403
from .groups import build_groups, simulate_groups

simulate_atomic = simulate_groups
atomic_timeline = build_groups

__all__ = ["build_groups", "simulate_groups", "simulate_atomic", "atomic_timeline"]
