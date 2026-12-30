"""Minimal S29-R unactuated free-floating vs. RW attitude-controlled benchmark.

Compares two rigid-body, contact-free modes on the frozen S29-R MuJoCo model
(`01_model/B2_S29.xml` or `B2_S29_BASIC.xml`) while both 6-DOF arms track an
initial segment of `01_model/TRAJ_CYCLE1.csv`:
  1. `free_floating`: unactuated free-floating mode (zero external/wheel base
     torque; total system angular momentum conserved).
  2. `rw_pd_controlled`: reaction-wheel attitude-controlled, translation-free
     mode using an ideal triaxial PD proxy clamped to the 4x AAC Hyperion
     RW400-50 (3 orthogonal + 1 skewed) pseudo-inverse guaranteed envelope
     (9.24 mN*m torque / 57.7 mN*m*s momentum; single-wheel datasheet rating:
     +/-8 mN*m conservative torque, +/-50 mN*m*s at 5000 rpm; array optimal
     along body axes: 12.62 mN*m / 78.9 mN*m*s).

Use `--self-test` for a zero-dependency unit check without MuJoCo or external
model files. Full runs require `mujoco` and the S29-R `01_model/` package.
This simplified single-rate benchmark does not model individual wheel rotor
spin dynamics, low-rate (1-10 Hz) ADCS discretization, workpiece contact, or
flexible solar-array modes.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path


def quat_angle_deg(q: tuple[float, float, float, float],
                   qr: tuple[float, float, float, float]) -> float:
    """Shortest rotation angle in degrees between two unit quaternions (w,x,y,z)."""
    a = math.sqrt(sum((x - y) ** 2 for x, y in zip(q, qr)))
    b = math.sqrt(sum((x + y) ** 2 for x, y in zip(q, qr)))
    return math.degrees(4.0 * math.atan2(min(a, b), max(a, b)))


def quat_error_vec(q: tuple[float, float, float, float],
                   qr: tuple[float, float, float, float]) -> tuple[float, float, float]:
    """Small-angle attitude error vector (rad) rotating qr -> q in body frame."""
    w0, x0, y0, z0 = qr
    w1, x1, y1, z1 = q
    # q_err = conj(qr) * q
    ew = w0 * w1 + x0 * x1 + y0 * y1 + z0 * z1
    ex = w0 * x1 - x0 * w1 - y0 * z1 + z0 * y1
    ey = w0 * y1 + x0 * z1 - y0 * w1 - z0 * x1
    ez = w0 * z1 - x0 * y1 + y0 * x1 - z0 * w1
    sign = -1.0 if ew < 0.0 else 1.0
    return (2.0 * sign * ex, 2.0 * sign * ey, 2.0 * sign * ez)


def run_self_test() -> dict:
    """Verify quaternion angle and error conventions without external packages."""
    q0 = (1.0, 0.0, 0.0, 0.0)
    q90 = (math.cos(math.pi / 4.0), 0.0, 0.0, math.sin(math.pi / 4.0))
    q90_neg = tuple(-x for x in q90)
    assert abs(quat_angle_deg(q0, q0)) < 1e-12
    assert abs(quat_angle_deg(q90, q0) - 90.0) < 1e-11
    assert abs(quat_angle_deg(q90_neg, q0) - 90.0) < 1e-11
    th = 0.02
    q_small = (math.cos(th / 2.0), math.sin(th / 2.0), 0.0, 0.0)
    ex, ey, ez = quat_error_vec(q_small, q0)
    assert abs(ex - th) < 1e-5 and abs(ey) < 1e-12 and abs(ez) < 1e-12
    return {"self_test": "pass", "mujoco_required": False}


def _load_trajectory(csv_path: Path, max_time_s: float):
    """Load joint angles (rad) and finger positions (m) up to max_time_s."""
    times, q_arms, q_fingers = [], [], []
    a_cols = [f"A{i} °" for i in range(1, 7)]
    b_cols = [f"B{i} °" for i in range(1, 7)]
    f_cols = ["A 指1 mm", "A 指2 mm", "B 指1 mm", "B 指2 mm"]
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            t = float(row["时间 s"])
            if t > max_time_s + 1e-9 and times:
                break
            times.append(t)
            qa = [math.radians(float(row[c])) for c in a_cols]
            qb = [math.radians(float(row[c])) for c in b_cols]
            qf = [float(row[c]) * 1e-3 for c in f_cols]
            q_arms.append(qa + qb)
            q_fingers.append(qf)
    return times, q_arms, q_fingers


def run_benchmark(root: Path, model_kind: str, duration_s: float,
                  kp_att: float, kd_att: float, rw_tau_max_nm: float,
                  rw_h_max_nms: float = 0.0577) -> dict:
    """Run paired unactuated free-floating vs. RW attitude-controlled benchmark."""
    import numpy as np
    import mujoco

    model_name = "B2_S29.xml" if model_kind == "PREDICTED" else "B2_S29_BASIC.xml"
    xml_path = root / "01_model" / model_name
    traj_path = root / "01_model" / "TRAJ_CYCLE1.csv"
    if not xml_path.is_file() or not traj_path.is_file():
        raise FileNotFoundError(f"Expected S29-R 01_model files under: {root}")

    t_ref, q_arm_ref, q_fing_ref = _load_trajectory(traj_path, duration_s)
    t_ref_arr = np.asarray(t_ref, dtype=float)
    q_arm_arr = np.asarray(q_arm_ref, dtype=float)
    q_fing_arr = np.asarray(q_fing_ref, dtype=float)

    model = mujoco.MjModel.from_xml_path(str(xml_path))
    model.opt.gravity[:] = 0.0
    model.opt.timestep = 0.001
    dt = float(model.opt.timestep)
    base_body_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "CUBE_WORLD")

    # Joint/actuator ordering in B2_S29.xml:
    # qpos[0:7] = freejoint T_I_C; qpos[7:13]=A1..6; qpos[13:15]=Ag1..2; qpos[15:21]=B1..6; qpos[21:23]=Bg1..2
    # ctrl[0:6]=A1..6; ctrl[6:8]=Ag1..2; ctrl[8:14]=B1..6; ctrl[14:16]=Bg1..2
    kp_j = np.array([35.0, 35.0, 25.0, 10.0, 7.0, 5.0, 220.0, 220.0,
                     35.0, 35.0, 25.0, 10.0, 7.0, 5.0, 220.0, 220.0], dtype=float)
    kd_j = np.array([8.0, 8.0, 6.0, 2.5, 1.8, 1.2, 16.0, 16.0,
                     8.0, 8.0, 6.0, 2.5, 1.8, 1.2, 16.0, 16.0], dtype=float)

    def interp_target(t_now: float):
        idx = int(np.searchsorted(t_ref_arr, t_now, side="right")) - 1
        idx = max(0, min(idx, len(t_ref_arr) - 2))
        t0, t1 = t_ref_arr[idx], t_ref_arr[idx + 1]
        span = max(t1 - t0, 1e-9)
        alpha = max(0.0, min(1.0, (t_now - t0) / span))
        qa = (1.0 - alpha) * q_arm_arr[idx] + alpha * q_arm_arr[idx + 1]
        qf = (1.0 - alpha) * q_fing_arr[idx] + alpha * q_fing_arr[idx + 1]
        dqa = (q_arm_arr[idx + 1] - q_arm_arr[idx]) / span
        dqf = (q_fing_arr[idx + 1] - q_fing_arr[idx]) / span
        q_des = np.concatenate([qa[:6], qf[:2], qa[6:], qf[2:]])
        dq_des = np.concatenate([dqa[:6], dqf[:2], dqa[6:], dqf[2:]])
        return q_des, dq_des

    results = {}
    steps = int(round(duration_s / dt))
    q_zero = (1.0, 0.0, 0.0, 0.0)

    for mode in ("free_floating", "rw_pd_controlled"):
        data = mujoco.MjData(model)
        data.qpos[0:3] = 0.0
        data.qpos[3:7] = (1.0, 0.0, 0.0, 0.0)
        q0_des, _ = interp_target(0.0)
        data.qpos[7:23] = q0_des
        data.qvel[:] = 0.0
        mujoco.mj_forward(model, data)

        h_wheel = np.zeros(3, dtype=float)
        peak_angle_deg = 0.0
        peak_rate_deg_s = 0.0
        peak_trans_mm = 0.0
        peak_rw_tau_mnm = 0.0
        peak_rw_h_mnms = 0.0
        rw_saturated = False
        max_arm_track_deg = 0.0

        for k in range(steps):
            t_now = k * dt
            q_des, dq_des = interp_target(t_now)
            q_cur = data.qpos[7:23]
            dq_cur = data.qvel[6:22]
            tau_cmd = kp_j * (q_des - q_cur) + kd_j * (dq_des - dq_cur)
            data.ctrl[:] = np.clip(tau_cmd, model.actuator_ctrlrange[:, 0], model.actuator_ctrlrange[:, 1])

            q_base = tuple(float(x) for x in data.qpos[3:7])
            omega_body = data.qvel[3:6]
            if mode == "rw_pd_controlled":
                err = np.asarray(quat_error_vec(q_base, q_zero), dtype=float)
                tau_base_body = np.clip(-kp_att * err - kd_att * omega_body, -rw_tau_max_nm, rw_tau_max_nm)
                # Enforce triaxial angular momentum saturation envelope
                for ax in range(3):
                    dh = -tau_base_body[ax] * dt
                    if abs(h_wheel[ax] + dh) > rw_h_max_nms:
                        rw_saturated = True
                        if dh > 0.0:
                            allowed = max(0.0, rw_h_max_nms - h_wheel[ax])
                            tau_base_body[ax] = -allowed / dt
                        elif dh < 0.0:
                            allowed = max(0.0, rw_h_max_nms + h_wheel[ax])
                            tau_base_body[ax] = allowed / dt
                # Convert body-frame control torque to world frame for xfrc_applied
                R_world_body = data.xmat[base_body_id].reshape(3, 3)
                data.xfrc_applied[base_body_id, 3:6] = R_world_body @ tau_base_body
                h_wheel += (-tau_base_body) * dt
                peak_rw_tau_mnm = max(peak_rw_tau_mnm, float(np.max(np.abs(tau_base_body)) * 1e3))
                peak_rw_h_mnms = max(peak_rw_h_mnms, float(np.max(np.abs(h_wheel)) * 1e3))
            else:
                data.xfrc_applied[base_body_id, :] = 0.0

            mujoco.mj_step(model, data)

            if k % 50 == 0 or k == steps - 1:
                ang = quat_angle_deg(tuple(float(x) for x in data.qpos[3:7]), q_zero)
                rate = math.degrees(float(np.linalg.norm(data.qvel[3:6])))
                trans = float(np.linalg.norm(data.qpos[0:3]) * 1e3)
                arm_err = math.degrees(float(np.max(np.abs(
                    np.concatenate([q_des[:6] - data.qpos[7:13], q_des[8:14] - data.qpos[15:21]])
                ))))
                peak_angle_deg = max(peak_angle_deg, ang)
                peak_rate_deg_s = max(peak_rate_deg_s, rate)
                peak_trans_mm = max(peak_trans_mm, trans)
                max_arm_track_deg = max(max_arm_track_deg, arm_err)

        mujoco.mj_subtreeVel(model, data)
        h_sys_final_mnms = float(np.linalg.norm(data.subtree_angmom[base_body_id]) * 1e3)

        results[mode] = {
            "peak_base_angle_deg": round(peak_angle_deg, 6),
            "peak_base_rate_deg_s": round(peak_rate_deg_s, 6),
            "peak_base_translation_mm": round(peak_trans_mm, 4),
            "max_arm_tracking_error_deg": round(max_arm_track_deg, 4),
            "peak_rw_axis_torque_mNm": round(peak_rw_tau_mnm, 4),
            "peak_rw_axis_momentum_mNms": round(peak_rw_h_mnms, 4),
            "rw_momentum_saturated": rw_saturated,
            "final_system_angmom_mNms": round(h_sys_final_mnms, 6),
        }

    return {
        "revision": "S29-R",
        "model": model_name,
        "mass_kg": round(float(np.sum(model.body_mass)), 6),
        "duration_s": duration_s,
        "timestep_s": dt,
        "rw_array_model": "4x AAC Hyperion RW400-50 (3 orthogonal + 1 skewed)",
        "rw_axis_torque_cap_mNm": round(rw_tau_max_nm * 1e3, 4),
        "rw_axis_momentum_cap_mNms": round(rw_h_max_nms * 1e3, 4),
        "scope_note": (
            "Single-rate rigid-body contact-free proxy; excludes individual wheel "
            "rotor spin dynamics, 1-10 Hz ADCS delay, contact, and flexible modes."
        ),
        "cases": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="Run zero-dependency math check")
    parser.add_argument("--root", type=Path, help="Path to S29-R delivery root containing 01_model/")
    parser.add_argument("--mass-model", choices=("PREDICTED", "BASIC"), default="PREDICTED")
    parser.add_argument("--duration", type=float, default=15.0, help="Simulation duration in seconds")
    parser.add_argument("--kp-att", type=float, default=12.0, help="Attitude PD proportional gain (N*m/rad)")
    parser.add_argument("--kd-att", type=float, default=8.0, help="Attitude PD derivative gain (N*m*s/rad)")
    parser.add_argument(
        "--rw-max-mnm",
        type=float,
        default=9.24,
        help="Per-axis RW torque clamp in mN*m (default: 9.24, 4x RW400-50 pseudo-inverse guarantee)",
    )
    parser.add_argument(
        "--rw-h-max-mnms",
        type=float,
        default=57.7,
        help="Per-axis RW angular momentum cap in mN*m*s (default: 57.7, 4x RW400-50 pseudo-inverse guarantee)",
    )
    args = parser.parse_args()

    if args.self_test:
        print(json.dumps(run_self_test(), indent=2))
        return
    if not args.root:
        parser.error("Specify --root <S29/00_CURRENT> or --self-test")
    report = run_benchmark(
        args.root.resolve(strict=True),
        args.mass_model,
        args.duration,
        args.kp_att,
        args.kd_att,
        args.rw_max_mnm * 1e-3,
        args.rw_h_max_mnms * 1e-3,
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
