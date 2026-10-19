from __future__ import annotations

from pathlib import Path
import sys

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from contracts import load_contract
from mujoco_scene import build_visualization_model
from state_bridge import RigidState, rigid_state_to_mujoco_qpos


def test_contract_preserves_candidate_authority() -> None:
    contract = load_contract()
    assert contract["spacecraft_rigid_assembly"]["joint_to_bus"] == "WELDED_INTO_SINGLE_RIGID_BODY"
    assert contract["solar_wings"]["root_connection"] == "SIX_DOF_CONSTRAINED_TO_SPACECRAFT_RIGID_BODY"
    assert contract["authority"]["next_stage_authorized"] is False


def test_state_bridge_preserves_chrono_quaternion_for_mujoco_freejoint() -> None:
    record = rigid_state_to_mujoco_qpos(RigidState((1.0, 2.0, 3.0), (0.5, 0.1, 0.2, 0.3)))
    assert record == {"freejoint_qpos": (1.0, 2.0, 3.0, 0.5, 0.1, 0.2, 0.3)}


def test_mujoco_visualization_model_compiles_with_free_floating_rigid_assembly() -> None:
    import mujoco

    model, _ = build_visualization_model()
    free_joint = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, "spacecraft_free")
    assert free_joint >= 0
    assert int(model.jnt_type[free_joint]) == int(mujoco.mjtJoint.mjJNT_FREE)
