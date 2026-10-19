"""Public API for the repository's Chrono/MuJoCo spacecraft dynamics library.

The existing flat source directory remains the single implementation so old
tools and recorded source paths keep working. Extending this package's private
search path does not add generic module names to the application's sys.path.
Keep this directory together with ../src and ../config when using the library.
"""
from pathlib import Path as _Path

__path__.append(str(_Path(__file__).resolve().parents[1] / "src"))

from .contracts import ContractError, load_contract, validate_contract
from .chrono_model import ChronoUnavailable, CoupledModel, build_candidate
from .simulation import diagnostics, run, save_run
from .mujoco_scene import apply_frame, append_panels, build_visualization_model, display_nodes
from .state_bridge import RigidState, panel_nodes_to_mujoco, rigid_state_to_mujoco_qpos

__version__ = "0.1.0"
__all__ = [
    "ContractError", "ChronoUnavailable", "CoupledModel", "RigidState",
    "load_contract", "validate_contract", "build_candidate", "run", "save_run", "diagnostics",
    "build_visualization_model", "apply_frame", "append_panels", "display_nodes",
    "panel_nodes_to_mujoco", "rigid_state_to_mujoco_qpos",
]
