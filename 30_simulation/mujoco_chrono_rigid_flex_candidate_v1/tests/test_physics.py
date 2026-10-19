"""Behavioral checks; passing these does not promote any project science gate."""
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from contracts import load_contract, validate_contract, ContractError
from chrono_model import CoupledModel
from simulation import run, diagnostics
from mujoco_scene import build_visualization_model, apply_frame, display_nodes, append_panels


def short_contract(duration):
    c = load_contract()
    c["demo"]["duration_s"] = duration
    return c


@pytest.mark.parametrize("value", [0, -1, float("nan"), float("inf"), True])
def test_invalid_material_is_rejected(value):
    c = load_contract()
    c["solar_wings"]["youngs_modulus_pa"] = value
    with pytest.raises(ContractError):
        validate_contract(c)


def test_consistent_shell_mass_and_inertia_match_closed_form():
    m = CoupledModel()
    c = m.contract
    p = c["solar_wings"]
    b = c["spacecraft_rigid_assembly"]
    mass, chord, span, thick = (p[k] for k in ("mass_per_wing_kg", "chord_m", "span_m", "thickness_m"))
    y2 = (b["bus_size_m"][1]/2+span/2)**2+span**2/12
    inertia = np.array(b["inertia_diag_kg_m2"])+2*mass*np.array([y2+thick**2/12, (chord**2+thick**2)/12, y2+chord**2/12])
    v, w = np.array([.13, -.07, .09]), np.array([.11, .17, -.05])
    m.add_rigid_velocity(v, w)
    ledger = m.momentum()
    assert ledger["mass_kg"] == pytest.approx(b["mass_kg"]+2*mass, abs=1e-14)
    np.testing.assert_allclose(ledger["linear_momentum"], ledger["mass_kg"]*v, atol=1e-14)
    np.testing.assert_allclose(ledger["angular_momentum_origin"], inertia*w, atol=1e-14)
    assert all(not node.IsFixed() for wing in m.wings for node in wing.nodes)


def test_stationary_unloaded_state_does_not_drift():
    data, _ = run(short_contract(.02), excitation=False)
    assert np.max(np.abs(data["panel_displacement_local_m"])) < 1e-10
    assert np.max(np.abs(data["body_position_m"])) < 1e-10


def test_uniform_translation_moves_roots_with_body_without_strain():
    v = np.array([.12, -.08, .03])
    data, _ = run(short_contract(.05), excitation=False, velocity=v)
    expected = data["time_s"][:, None]*v
    np.testing.assert_allclose(data["body_position_m"], expected, atol=1e-10)
    assert np.max(np.abs(data["panel_displacement_local_m"])) < 1e-10


@pytest.fixture(scope="module")
def response():
    return run(short_contract(.2))


def test_flexible_wing_reacts_on_bus_and_other_wing_with_conserved_momentum(response):
    data, runtime = response
    d = diagnostics(data)
    assert min(d["tip_displacement_peak_abs_m_left_right"]) > 1e-4
    assert d["body_omega_change_peak_rad_s"] > 1e-3
    assert d["linear_momentum_max_drift_kg_m_s"] < 1e-10
    assert d["angular_momentum_origin_max_drift_kg_m2_s"] < 1e-8
    assert d["root_position_max_error_m"] < 1e-9
    assert d["root_direction_max_error"] < 1e-9
    assert runtime["nonconverged_steps"] == 0


def test_replay_uses_true_states_and_scales_only_visual_displacement(response):
    import mujoco
    trajectory, _ = response
    frozen = trajectory["panel_nodes_m"].copy()
    index = 12
    np.testing.assert_allclose(display_nodes(trajectory, index, 1), frozen[index], atol=1e-14)
    model, _ = build_visualization_model()
    data = mujoco.MjData(model)
    apply_frame(model, data, trajectory, index)
    np.testing.assert_array_equal(data.qpos[:3], trajectory["body_position_m"][index])
    scene = mujoco.MjvScene(model, maxgeom=1000)
    append_panels(scene, trajectory, index, 20)
    assert scene.ngeom > 100
    for g in scene.geoms[:scene.ngeom]:
        np.testing.assert_allclose(g.mat.T@g.mat, np.eye(3), atol=3e-7)
    np.testing.assert_array_equal(trajectory["panel_nodes_m"], frozen)


def test_fixed_bus_component_static_bending_matches_beam_limit():
    m = CoupledModel(fixed_bus=True)
    w, force = m.wings[0], .01
    for i in w.tips:
        w.nodes[int(i)].SetForce(m.chrono.ChVector3d(0, 0, force/len(w.tips)))
    m.system.DoStaticLinear()
    p = m.contract["solar_wings"]
    expected = force*p["span_m"]**3/(3*p["youngs_modulus_pa"]*p["chord_m"]*p["thickness_m"]**3/12)
    actual = m.snapshot()["panel_displacement_local_m"][0, w.tips, 2].mean()
    assert abs(actual/expected-1) < .05
