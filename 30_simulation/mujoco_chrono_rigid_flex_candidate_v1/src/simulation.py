"""Headless trajectory recording, with actual ANCF state and independent momentum."""
from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

if __package__:
    from .chrono_model import CoupledModel, chrono_version
    from .contracts import PACKAGE, validate_contract
else:
    from chrono_model import CoupledModel, chrono_version
    from contracts import PACKAGE, validate_contract


def run(contract, *, excitation=True, fixed_bus=False, damping=True, velocity=None, progress=False):
    validate_contract(contract)
    dt = contract["time_integration"]["step_s"]
    duration = contract["demo"]["duration_s"]
    sample = contract["demo"]["sample_interval_s"]
    steps, stride = round(duration/dt), round(sample/dt)
    if steps < 1 or stride < 1 or not np.isclose(steps*dt, duration, atol=1e-12):
        raise ValueError("duration must be a positive integer multiple of dt")
    if not np.isclose(stride*dt, sample, atol=1e-12):
        raise ValueError("sample interval must be a positive integer multiple of dt")
    model = CoupledModel(contract, fixed_bus=fixed_bus, damping=damping)
    if excitation:
        model.excite()
    if velocity is not None:
        model.add_rigid_velocity(velocity, (0, 0, 0))
    snapshots = [model.snapshot()]
    max_iterations = 0
    started = last_update = time.perf_counter()
    for step in range(1, steps+1):
        model.step()
        max_iterations = max(max_iterations, model.stepper.GetNumStepIterations())
        if step % stride == 0 or step == steps:
            snapshots.append(model.snapshot())
        if progress and time.perf_counter()-last_update > 10:
            print(f"Chrono: {step*dt:.3f}/{duration:.3f} s", flush=True)
            last_update = time.perf_counter()
    data = {key: np.array([s[key] for s in snapshots]) for key in snapshots[0]}
    data["reference_nodes_m"] = np.stack([w.reference for w in model.wings])
    data["quads"] = model.wings[0].quads
    data["tip_indices"] = np.stack([w.tips for w in model.wings])
    data["root_indices"] = np.stack([w.roots for w in model.wings])
    info = {"chrono_version": chrono_version(model.chrono), "python": sys.executable,
            "wall_time_s": time.perf_counter()-started, "steps": steps,
            "maximum_newton_iterations": max_iterations,
            "nonconverged_steps": int(model.stepper.GetNumTerminated()),
            "excitation": excitation, "fixed_bus": fixed_bus, "damping": damping,
            "translation_velocity_m_s": None if velocity is None else list(velocity)}
    return data, info


def diagnostics(data):
    def drift(key):
        return float(np.max(np.linalg.norm(data[key]-data[key][0], axis=-1)))
    disp = data["panel_displacement_local_m"]
    tip = np.stack([disp[:, side, indices, 2].mean(axis=1)
                    for side, indices in enumerate(data["tip_indices"])], axis=1)
    omega = data["body_omega_local"]
    return {"mass_kg": float(data["mass_kg"][0]),
            "sample_count": len(data["time_s"]),
            "linear_momentum_max_drift_kg_m_s": drift("linear_momentum"),
            "angular_momentum_origin_max_drift_kg_m2_s": drift("angular_momentum_origin"),
            "com_max_displacement_m": drift("com_m"),
            "root_position_max_error_m": float(data["root_position_error_m"].max()),
            "root_direction_max_error": float(data["root_direction_error"].max()),
            "tip_displacement_peak_abs_m_left_right": np.max(np.abs(tip), axis=0).tolist(),
            "body_omega_change_peak_rad_s": float(np.max(np.linalg.norm(omega-omega[0], axis=1))),
            "kinetic_energy_range_j": [float(data["kinetic_energy_j"].min()), float(data["kinetic_energy_j"].max())],
            "total_energy_audit": "NOT_IMPLEMENTED__kinetic_energy_is_not_total_energy"}


def save_run(folder, contract, data, info):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    np.savez_compressed(folder/"trajectory.npz", **data)
    sources = sorted((PACKAGE/"src").glob("*.py")) + sorted((PACKAGE/"spacecraft_dynamics").glob("*.py"))
    report = {"schema": "CHRONO_COUPLED_CANDIDATE_RUN_V1", "created_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "PROVISIONAL_SOFTWARE_DEMONSTRATOR__NO_SCIENTIFIC_GATE_CREDIT",
              "contract": contract, "runtime": info, "diagnostics": diagnostics(data),
              "source_sha256": {str(p.relative_to(PACKAGE)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in sources},
              "trajectory_sha256": hashlib.sha256((folder/"trajectory.npz").read_bytes()).hexdigest()}
    (folder/"run.json").write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    cols = [data["time_s"], data["body_omega_local"][:, 0]]
    cols += [data["panel_displacement_local_m"][:, side, indices, 2].mean(axis=1)
             for side, indices in enumerate(data["tip_indices"])]
    np.savetxt(folder/"response.csv", np.column_stack(cols), delimiter=",",
               header="time_s,body_omega_x_rad_s,left_tip_local_z_m,right_tip_local_z_m", comments="")
    return report
