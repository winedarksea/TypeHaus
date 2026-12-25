"""A resolved run's elevations, which a reader has only where there is one per vertex."""

from __future__ import annotations


def vertex_zs(run):
    """``run.z_m``, or None where it is not one elevation per path vertex."""
    return run.z_m if run.z_m and len(run.z_m) == len(run.path) else None


def vertex_z(run, index: int) -> float | None:
    zs = vertex_zs(run)
    return None if zs is None else zs[index]
