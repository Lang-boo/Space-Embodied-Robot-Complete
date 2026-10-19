"""Unit-checked, solver-owning Chrono-to-MuJoCo state protocol."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence


@dataclass(frozen=True)
class RigidState:
    position_m: tuple[float, float, float]
    quaternion_wxyz: tuple[float, float, float, float]


def rigid_state_to_mujoco_qpos(state: RigidState) -> Mapping[str, tuple[float, ...]]:
    """MuJoCo freejoint qpos uses x,y,z followed by scalar-first quaternion."""
    w, x, y, z = state.quaternion_wxyz
    return {"freejoint_qpos": (*state.position_m, w, x, y, z)}


def panel_nodes_to_mujoco(points_m: Sequence[Sequence[float]]) -> list[tuple[float, float, float]]:
    result = [tuple(float(value) for value in point) for point in points_m]
    if not all(len(point) == 3 for point in result):
        raise ValueError("PANEL_NODES_MUST_BE_3D_METRES")
    return result


# Compatibility for earlier skeleton callers; no USD/Isaac runtime is used.
panel_nodes_to_usd = panel_nodes_to_mujoco
