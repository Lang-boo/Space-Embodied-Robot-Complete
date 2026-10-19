"""Numerical refinement evidence for this candidate, separate from historical gates."""
from pathlib import Path
import argparse
import json
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from contracts import PACKAGE, load_contract
from simulation import run, save_run
from chrono_model import CoupledModel


def tip_trace(data):
    return np.stack([data["panel_displacement_local_m"][:, side, ids, 2].mean(axis=1)
                     for side, ids in enumerate(data["tip_indices"])], axis=1)


def relative_trace_difference(a, b):
    np.testing.assert_allclose(a["time_s"], b["time_s"], atol=1e-12)
    ta, tb = tip_trace(a), tip_trace(b)
    return float(np.linalg.norm(ta-tb)/np.linalg.norm(tb))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=PACKAGE/"results"/"validation_20261019")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    cases = [("dt_500us_mesh6", .0005, 6), ("dt_250us_mesh6", .00025, 6),
             ("dt_250us_mesh12", .00025, 12), ("dt_250us_mesh24", .00025, 24)]
    trajectories, records = [], []
    for name, dt, span in cases:
        c = load_contract()
        c["demo"]["duration_s"] = .25
        c["time_integration"]["step_s"] = dt
        c["solar_wings"]["mesh"]["span_elements"] = span
        print(f"Checking {name}", flush=True)
        trajectory, runtime = run(c, progress=True)
        records.append(save_run(args.output/name, c, trajectory, runtime))
        trajectories.append(trajectory)
    temporal = relative_trace_difference(*trajectories[:2])
    spatial = [relative_trace_difference(*trajectories[i:i+2]) for i in (1, 2)]
    static = []
    for ny in (6, 12, 24):
        c = load_contract()
        c["solar_wings"]["mesh"]["span_elements"] = ny
        m = CoupledModel(c, fixed_bus=True)
        wing = m.wings[0]
        for i in wing.tips:
            wing.nodes[int(i)].SetForce(m.chrono.ChVector3d(0, 0, .01/len(wing.tips)))
        m.system.DoStaticLinear()
        p = c["solar_wings"]
        expected = .01*p["span_m"]**3/(3*p["youngs_modulus_pa"]*p["chord_m"]*p["thickness_m"]**3/12)
        actual = float(m.snapshot()["panel_displacement_local_m"][0, wing.tips, 2].mean())
        static.append({"span_elements": ny, "tip_m": actual, "beam_reference_m": expected,
                       "relative_difference": abs(actual/expected-1)})
    checks = {"dt_trace_difference_below_2pct": temporal < .02,
              "mesh_12_to_24_trace_difference_below_5pct": spatial[-1] < .05,
              "mesh_refinement_reduces_trace_difference": spatial[-1] < spatial[0],
              "static_beam_comparison_below_5pct": all(s["relative_difference"] < .05 for s in static),
              "all_newton_steps_converged": all(r["runtime"]["nonconverged_steps"] == 0 for r in records)}
    result = {"schema": "CHRONO_CANDIDATE_NUMERICAL_CHECKS_V1",
              "status": "NUMERICAL_CHECKS_PASS" if all(checks.values()) else "NUMERICAL_CHECKS_REQUIRE_REVIEW",
              "scope": "0.25_s_left_wing_initial_velocity_only__PROVISIONAL",
              "checks": checks, "dt_relative_tip_trace_difference": temporal,
              "mesh_relative_tip_trace_differences_6_12_24": spatial, "static_component": static,
              "not_certified": ["historical_sim07_same_parameters_same_excitation_comparison",
                                "sim05_articulated_arm_limit", "full_rigid_torque_free_limit",
                                "total_mechanical_energy", "hardware_parameters", "contact_or_control"],
              "authority": load_contract()["authority"]}
    (args.output/"validation.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
