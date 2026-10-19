"""Strict contract loader for the MuJoCo and Chrono candidate."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any


PACKAGE = Path(__file__).resolve().parents[1]
CONTRACT = PACKAGE / "config" / "model_contract_v1.json"
SCHEMA = "MUJOCO_CHRONO_RIGID_FLEX_CONTRACT_V1"


class ContractError(ValueError):
    pass


def _no_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ContractError(f"DUPLICATE_JSON_KEY:{key}")
        result[key] = value
    return result


def load_contract(path: Path = CONTRACT) -> dict[str, Any]:
    document = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_no_duplicate_keys)
    validate_contract(document)
    return document


def validate_contract(document: dict[str, Any]) -> None:
    if document.get("schema") != SCHEMA:
        raise ContractError("SCHEMA_MISMATCH")
    if document.get("status") != "CANDIDATE_NOT_VALIDATED":
        raise ContractError("CANDIDATE_STATUS_MUST_NOT_BE_PROMOTED")
    assembly = document.get("spacecraft_rigid_assembly", {})
    if assembly.get("joint_to_bus") != "WELDED_INTO_SINGLE_RIGID_BODY":
        raise ContractError("SPACECRAFT_AND_ARM_MUST_BE_ONE_RIGID_BODY")
    wings = document.get("solar_wings", {})
    if wings.get("sides") != ["left", "right"]:
        raise ContractError("DUAL_WING_ORDER_MISMATCH")
    if wings.get("root_connection") != "SIX_DOF_CONSTRAINED_TO_SPACECRAFT_RIGID_BODY":
        raise ContractError("WING_ROOT_CONSTRAINT_MISMATCH")
    authority = document.get("authority", {})
    for key in ("hardware_valid", "next_stage_authorized", "release_credit"):
        if authority.get(key) is not False:
            raise ContractError(f"AUTHORITY_PROMOTION:{key}")
    def number(value, label, *, positive=True):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ContractError(f"INVALID_NUMBER:{label}")
        if positive and value <= 0:
            raise ContractError(f"MUST_BE_POSITIVE:{label}")
    for key in ("mass_kg",):
        number(assembly.get(key), key)
    for key in ("bus_size_m", "inertia_diag_kg_m2"):
        values = assembly.get(key, [])
        if len(values) != 3:
            raise ContractError(f"EXPECTED_THREE_COMPONENTS:{key}")
        for value in values:
            number(value, key)
    inertia = assembly["inertia_diag_kg_m2"]
    if 2*max(inertia) > sum(inertia):
        raise ContractError("INERTIA_TRIANGLE_INEQUALITY")
    if assembly.get("mass_includes_arm") is not True:
        raise ContractError("ASSEMBLY_MASS_MUST_INCLUDE_ARM")
    for key in ("length_m", "radius_m", "mass_kg"):
        number(assembly.get("arm_bar", {}).get(key), f"arm.{key}")
    if assembly["arm_bar"]["mass_kg"] >= assembly["mass_kg"]:
        raise ContractError("ARM_MASS_EXCEEDS_ASSEMBLY")
    for key in ("span_m", "chord_m", "thickness_m", "mass_per_wing_kg", "youngs_modulus_pa"):
        number(wings.get(key), key)
    number(wings.get("poisson_ratio"), "poisson_ratio", positive=False)
    if not -1 < wings["poisson_ratio"] < 0.5:
        raise ContractError("INVALID_POISSON_RATIO")
    if wings.get("formulation") != "ChElementShellANCF_3423":
        raise ContractError("UNSUPPORTED_ELEMENT")
    for key in ("span_elements", "chord_elements"):
        value = wings.get("mesh", {}).get(key)
        if type(value) is not int or value < 1:
            raise ContractError(f"INVALID_MESH_COUNT:{key}")
    damping = wings.get("rayleigh_damping", {})
    if damping.get("alpha") != 0:
        raise ContractError("MASS_PROPORTIONAL_DAMPING_NOT_IMPLEMENTED")
    number(damping.get("beta"), "beta", positive=False)
    if damping["beta"] < 0:
        raise ContractError("NEGATIVE_DAMPING")
    settings = document.get("time_integration", {})
    for key in ("step_s", "absolute_tolerance"):
        number(settings.get(key), key)
    number(settings.get("hht_alpha"), "hht_alpha", positive=False)
    if not -1/3 <= settings["hht_alpha"] <= 0:
        raise ContractError("INVALID_HHT_ALPHA")
    if type(settings.get("max_iterations")) is not int or settings["max_iterations"] < 1:
        raise ContractError("INVALID_ITERATION_LIMIT")
    if settings.get("gravity_m_s2") != [0.0, 0.0, 0.0]:
        raise ContractError("THIS_FREE_FLIGHT_CONTRACT_REQUIRES_ZERO_GRAVITY")
    if settings.get("method") != "HHT" or settings.get("linear_solver") != "SparseQR":
        raise ContractError("UNSUPPORTED_SOLVER")
    if settings.get("adaptive_steps") is not False or settings.get("accept_nonconverged_steps") is not False:
        raise ContractError("FIXED_CONVERGED_STEPS_REQUIRED")
    demo = document.get("demo", {})
    for key in ("duration_s", "sample_interval_s", "deformation_display_scale"):
        number(demo.get(key), key)
    number(demo.get("tip_relative_velocity_m_s"), "tip_relative_velocity_m_s", positive=False)
    if demo.get("excited_wing") not in wings["sides"]:
        raise ContractError("INVALID_EXCITED_WING")
