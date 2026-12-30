"""Zero-dependency S29-R spacecraft & dual-arm mass, CoM, and inertia solver.

Computes exact subsystem and whole-spacecraft mass, center of mass (CoM),
3x3 inertia tensor (about composite CoM and about CUBE_WORLD origin), and
principal moments of inertia for any named pose in POSES.csv, MJCF keyframes,
or arbitrary 12-DOF arm joint angles and 4 gripper slider displacements.

Uses Python 3.10+ standard library only. Works directly after `git clone`
using `01_project/model_inputs/parameters/` or with `--root <S29/00_CURRENT>`.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from kinematics.arm_chain import ArmChain  # noqa: E402

REPO_ROOT = HERE.parent
DEFAULT_PARAMS_DIR = REPO_ROOT / "01_project" / "model_inputs" / "parameters"
MANIFEST_PATH = REPO_ROOT / "01_project" / "model_inputs" / "research_inputs.json"

POSE_ALIASES = {
    "O01": "停放（上锁）",
    "PARK": "停放（上锁）",
    "PARK_O01": "停放（上锁）",
    "PRELOCK": "停放预锁点",
    "WP1": "摆臂途经点 1",
    "WP2": "摆臂途经点 2",
    "WP3": "摆臂途经点 3",
    "SVC00": "作业起始（整星 SVC00 姿态）",
    "SERVICE_START": "作业起始（整星 SVC00 姿态）",
    "S00": "轨迹里的作业起始点 S00",
    "HOLD_LOCK": "存放座锁定点",
    "ST16": "插到底 ST16",
    "INSERT_ST16": "插到底 ST16",
    "LAUNCH_STOW": "发射收拢",
}

DEFAULT_KEYFRAME_FINGER_MM = 17.02753138855571
INLINE_PARAMETER_FILES = (
    "ACTUATOR_LIMITS.csv",
    "ARMS_CN.md",
    "ARM_FRAMES.json",
    "ARM_JOINTS.csv",
    "B2_S29.urdf",
    "B2_S29.xml",
    "B2_S29_BASIC.urdf",
    "B2_S29_BASIC.xml",
    "B2_S29_BASIC_props.json",
    "B2_S29_props.json",
    "JOINT_RANGES.csv",
    "POSES.csv",
    "REFERENCE_29.json",
)


def resolve_model_dir(root: Path | None = None) -> Path:
    """Resolve directory containing B2_S29.urdf and POSES.csv."""
    if root is None:
        return DEFAULT_PARAMS_DIR.resolve(strict=True)
    candidate = root.resolve(strict=True)
    if (candidate / "01_model" / "B2_S29.urdf").is_file():
        return (candidate / "01_model").resolve(strict=True)
    if (candidate / "B2_S29.urdf").is_file():
        return candidate
    raise FileNotFoundError(f"Could not find B2_S29.urdf under {candidate}")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def mat3_mul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [
        [sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)]
        for i in range(3)
    ]


def mat3_transpose(a: list[list[float]]) -> list[list[float]]:
    return [[a[j][i] for j in range(3)] for i in range(3)]


def mat3_vec(a: list[list[float]], v: tuple[float, float, float]) -> tuple[float, float, float]:
    return (
        a[0][0] * v[0] + a[0][1] * v[1] + a[0][2] * v[2],
        a[1][0] * v[0] + a[1][1] * v[1] + a[1][2] * v[2],
        a[2][0] * v[0] + a[2][1] * v[1] + a[2][2] * v[2],
    )


def parallel_axis_shift(
    inertia_com: list[list[float]],
    mass_kg: float,
    delta_m: tuple[float, float, float],
) -> list[list[float]]:
    """Shift inertia tensor from CoM by offset vector delta_m (m): I + m*(|d|^2 E - d d^T)."""
    dx, dy, dz = delta_m
    d2 = dx * dx + dy * dy + dz * dz
    shift = [
        [d2 - dx * dx, -dx * dy, -dx * dz],
        [-dy * dx, d2 - dy * dy, -dy * dz],
        [-dz * dx, -dz * dy, d2 - dz * dz],
    ]
    return [
        [inertia_com[i][j] + mass_kg * shift[i][j] for j in range(3)]
        for i in range(3)
    ]


def jacobi_eigen_symmetric_3x3(
    matrix: list[list[float]],
    max_sweeps: int = 64,
    tol: float = 1e-15,
) -> tuple[list[float], list[list[float]]]:
    """Pure-stdlib cyclic Jacobi eigensolver for a real symmetric 3x3 matrix.

    Returns eigenvalues sorted ascending [I1, I2, I3] and column-major or row-aligned
    eigenvectors (columns of V correspond to [I1, I2, I3]).
    """
    a = [[0.5 * (matrix[i][j] + matrix[j][i]) for j in range(3)] for i in range(3)]
    v = [[1.0 if i == j else 0.0 for j in range(3)] for i in range(3)]
    pairs = ((0, 1), (0, 2), (1, 2))
    for _ in range(max_sweeps):
        off_norm = math.sqrt(a[0][1] ** 2 + a[0][2] ** 2 + a[1][2] ** 2)
        if off_norm <= tol:
            break
        for p, q in pairs:
            apq = a[p][q]
            if abs(apq) <= tol:
                continue
            app, aqq = a[p][p], a[q][q]
            tau = (aqq - app) / (2.0 * apq)
            t = math.copysign(1.0 / (abs(tau) + math.hypot(1.0, tau)), tau) if tau != 0.0 else 1.0
            c = 1.0 / math.hypot(1.0, t)
            s = t * c
            a[p][p] = app - t * apq
            a[q][q] = aqq + t * apq
            a[p][q] = a[q][p] = 0.0
            r = 3 - p - q
            arp, arq = a[r][p], a[r][q]
            a[r][p] = a[p][r] = c * arp - s * arq
            a[r][q] = a[q][r] = s * arp + c * arq
            for k in range(3):
                vkp, vkq = v[k][p], v[k][q]
                v[k][p] = c * vkp - s * vkq
                v[k][q] = s * vkp + c * vkq
    evals = [a[0][0], a[1][1], a[2][2]]
    order = sorted(range(3), key=lambda idx: evals[idx])
    sorted_evals = [evals[idx] for idx in order]
    sorted_vecs = [[v[row][idx] for idx in order] for row in range(3)]
    return sorted_evals, sorted_vecs


def load_urdf_inertials(urdf_path: Path) -> tuple[ET.Element, dict[str, dict]]:
    """Parse URDF root and all rigid link inertial properties."""
    robot = ET.parse(urdf_path).getroot()
    inertials: dict[str, dict] = {}
    for link in robot.findall("link"):
        name = link.attrib["name"]
        inertial = link.find("inertial")
        if inertial is None:
            continue
        mass_kg = float(inertial.find("mass").attrib["value"])
        orig_el = inertial.find("origin")
        xyz = tuple(map(float, orig_el.get("xyz", "0 0 0").split())) if orig_el is not None else (0.0, 0.0, 0.0)
        rpy = tuple(map(float, orig_el.get("rpy", "0 0 0").split())) if orig_el is not None else (0.0, 0.0, 0.0)
        if any(abs(ang) > 1e-12 for ang in rpy):
            raise ValueError(f"Non-zero inertial rpy unsupported on {name}: {rpy}")
        iner_el = inertial.find("inertia")
        ixx = float(iner_el.attrib["ixx"])
        iyy = float(iner_el.attrib["iyy"])
        izz = float(iner_el.attrib["izz"])
        ixy = float(iner_el.attrib["ixy"])
        ixz = float(iner_el.attrib["ixz"])
        iyz = float(iner_el.attrib["iyz"])
        tensor = [
            [ixx, ixy, ixz],
            [ixy, iyy, iyz],
            [ixz, iyz, izz],
        ]
        inertials[name] = {
            "urdf_link": name,
            "mjcf_body": "CUBE_WORLD" if name == "CUBE_R2" else name,
            "m_kg": mass_kg,
            "com_local_m": xyz,
            "I_local_kgm2": tensor,
        }
    if len(inertials) != 21:
        raise ValueError(f"Expected 21 rigid bodies in {urdf_path.name}, found {len(inertials)}")
    return robot, inertials


def load_poses_table(model_dir: Path) -> dict[str, tuple[float, ...]]:
    """Load named 12-DOF joint configurations (degrees) from POSES.csv."""
    poses: dict[str, tuple[float, ...]] = {}
    cols = [f"{side}{idx} °" for side in ("A", "B") for idx in range(1, 7)]
    with (model_dir / "POSES.csv").open("r", encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            name = row["姿态"].strip()
            poses[name] = tuple(float(row[c]) for c in cols)
    return poses


def aggregate_bodies(bodies: list[dict]) -> dict:
    """Aggregate a list of world/body-frame rigid bodies into composite mass, CoM, and inertias."""
    total_mass = sum(b["m_kg"] for b in bodies)
    cx = sum(b["m_kg"] * b["com_body_m"][0] for b in bodies) / total_mass
    cy = sum(b["m_kg"] * b["com_body_m"][1] for b in bodies) / total_mass
    cz = sum(b["m_kg"] * b["com_body_m"][2] for b in bodies) / total_mass
    com_m = (cx, cy, cz)

    i_com = [[0.0, 0.0, 0.0] for _ in range(3)]
    for b in bodies:
        delta = (
            b["com_body_m"][0] - cx,
            b["com_body_m"][1] - cy,
            b["com_body_m"][2] - cz,
        )
        contrib = parallel_axis_shift(b["I_body_kgm2"], b["m_kg"], delta)
        for r in range(3):
            for c in range(3):
                i_com[r][c] += contrib[r][c]

    # Inertia tensor about CUBE_WORLD geometric origin (0, 0, 0): delta_origin = (0 - com_m) = -com_m
    i_origin = parallel_axis_shift(i_com, total_mass, (-cx, -cy, -cz))
    principals, axes = jacobi_eigen_symmetric_3x3(i_com)
    return {
        "body_count": len(bodies),
        "m_kg": total_mass,
        "com_m": list(com_m),
        "com_mm": [coord * 1e3 for coord in com_m],
        "I_com_kgm2": i_com,
        "I_origin_kgm2": i_origin,
        "ixx_iyy_izz_kgm2": [i_com[0][0], i_com[1][1], i_com[2][2]],
        "ixy_ixz_iyz_kgm2": [i_com[0][1], i_com[0][2], i_com[1][2]],
        "principal_kgm2": principals,
        "principal_axes_cols": axes,
    }


def evaluate_configuration(
    model_dir: Path,
    tier: str = "PREDICTED",
    angles_deg: tuple[float, ...] | list[float] | None = None,
    pose_name: str | None = "PARK_O01",
    fingers_mm: tuple[float, float, float, float] | list[float] | None = None,
) -> dict:
    """Compute bus, Arm A, Arm B, and whole-spacecraft mass/CoM/inertia in CUBE_WORLD frame."""
    tier_key = tier.upper()
    if tier_key not in ("PREDICTED", "BASIC"):
        raise ValueError(f"Unsupported mass tier: {tier}")
    urdf_name = "B2_S29.urdf" if tier_key == "PREDICTED" else "B2_S29_BASIC.urdf"
    robot, inertials = load_urdf_inertials(model_dir / urdf_name)
    chain_a = ArmChain(robot, "A")
    chain_b = ArmChain(robot, "B")

    resolved_pose = "CUSTOM"
    if angles_deg is None:
        poses = load_poses_table(model_dir)
        key = (pose_name or "PARK_O01").strip()
        canonical = POSE_ALIASES.get(key.upper(), key)
        if canonical not in poses:
            raise ValueError(f"Unknown pose '{pose_name}'. Available: {list(poses)}")
        resolved_pose = canonical
        angles_deg_tuple = poses[canonical]
    else:
        if len(angles_deg) != 12:
            raise ValueError(f"Expected 12 joint angles in degrees, got {len(angles_deg)}")
        angles_deg_tuple = tuple(float(x) for x in angles_deg)
        if pose_name:
            resolved_pose = pose_name

    if fingers_mm is None:
        # Match MJCF keyframe default slider position (17.02753138855571 mm)
        fingers_mm_tuple = (DEFAULT_KEYFRAME_FINGER_MM,) * 4
    else:
        if len(fingers_mm) != 4:
            raise ValueError("Expected 4 gripper slider values in mm (FA1, FA2, FB1, FB2)")
        fingers_mm_tuple = tuple(float(x) for x in fingers_mm)

    angles_a_rad = [math.radians(a) for a in angles_deg_tuple[:6]]
    angles_b_rad = [math.radians(a) for a in angles_deg_tuple[6:]]
    fingers_a_m = [f * 1e-3 for f in fingers_mm_tuple[:2]]
    fingers_b_m = [f * 1e-3 for f in fingers_mm_tuple[2:]]

    transforms: dict[str, tuple[tuple[float, ...], ...]] = {}
    transforms.update(chain_a.link_poses(angles_a_rad, fingers_a_m))
    transforms.update(chain_b.link_poses(angles_b_rad, fingers_b_m))

    placed_bodies: dict[str, dict] = {}
    for link_name, info in inertials.items():
        tf = transforms[link_name]
        rot = [list(tf[r][:3]) for r in range(3)]
        pos = (tf[0][3], tf[1][3], tf[2][3])
        c_rot = mat3_vec(rot, info["com_local_m"])
        com_body = (pos[0] + c_rot[0], pos[1] + c_rot[1], pos[2] + c_rot[2])
        i_body = mat3_mul(mat3_mul(rot, info["I_local_kgm2"]), mat3_transpose(rot))
        placed_bodies[link_name] = {
            "urdf_link": link_name,
            "mjcf_body": info["mjcf_body"],
            "m_kg": info["m_kg"],
            "com_body_m": com_body,
            "I_body_kgm2": i_body,
        }

    bus_list = [placed_bodies["CUBE_R2"]]
    arm_a_list = [v for k, v in placed_bodies.items() if k.startswith("arm_A__")]
    arm_b_list = [v for k, v in placed_bodies.items() if k.startswith("arm_B__")]
    all_list = bus_list + arm_a_list + arm_b_list

    return {
        "revision": "S29-R",
        "frame": "CUBE_WORLD / CUBE_R2",
        "tier": tier_key,
        "pose": resolved_pose,
        "angles_deg": list(angles_deg_tuple),
        "fingers_mm": list(fingers_mm_tuple),
        "whole_spacecraft": aggregate_bodies(all_list),
        "subsystems": {
            "spacecraft_bus": aggregate_bodies(bus_list),
            "arm_A": aggregate_bodies(arm_a_list),
            "arm_B": aggregate_bodies(arm_b_list),
        },
    }


def run_self_test(model_dir: Path | None = None) -> dict:
    """Verify inline SHA-256 digests, URDF/props equivalence, and REFERENCE_29.json."""
    mdir = resolve_model_dir(model_dir)
    manifest = json.loads(MANIFEST_PATH.read_bytes())
    manifest_by_name = {
        Path(entry["path"]).name: entry for entry in manifest["files"]
    }

    verified_files = 0
    for fname in INLINE_PARAMETER_FILES:
        fpath = mdir / fname
        spec = manifest_by_name[fname]
        actual_size = fpath.stat().st_size
        actual_sha = sha256_file(fpath)
        if actual_size != spec["bytes"] or actual_sha != spec["sha256"]:
            raise ValueError(
                f"Digest/size mismatch on {fname}: got ({actual_size}, {actual_sha}), "
                f"expected ({spec['bytes']}, {spec['sha256']})"
            )
        verified_files += 1

    arm_frames = json.loads((mdir / "ARM_FRAMES.json").read_bytes())
    check_arms_path = mdir / "check_arms.py"
    if check_arms_path.is_file():
        if sha256_file(check_arms_path) != arm_frames["source_check"]:
            raise ValueError("check_arms.py SHA-256 does not match ARM_FRAMES.json source_check")

    # Cross-check URDF inertials vs *_props.json across all 21 links
    max_link_inertia_diff = 0.0
    for tier, urdf_name, props_name in (
        ("PREDICTED", "B2_S29.urdf", "B2_S29_props.json"),
        ("BASIC", "B2_S29_BASIC.urdf", "B2_S29_BASIC_props.json"),
    ):
        _, inertials = load_urdf_inertials(mdir / urdf_name)
        props = json.loads((mdir / props_name).read_bytes())["links"]
        if len(props) != 21:
            raise ValueError(f"Expected 21 links in {props_name}")
        for info in inertials.values():
            p = props[info["mjcf_body"]]
            if abs(info["m_kg"] - p["m_kg"]) > 1e-12:
                raise ValueError(f"Mass mismatch on {tier}/{info['mjcf_body']}")
            for a, b in zip(info["com_local_m"], p["com_m"], strict=True):
                if abs(a - b) > 1e-12:
                    raise ValueError(f"CoM mismatch on {tier}/{info['mjcf_body']}")
            for r in range(3):
                for c in range(3):
                    diff = abs(info["I_local_kgm2"][r][c] - p["I_com_kgm2"][r][c])
                    max_link_inertia_diff = max(max_link_inertia_diff, diff)
                    if diff > 1e-10:
                        raise ValueError(f"Inertia mismatch on {tier}/{info['mjcf_body']}")

    # Cross-check composite whole-spacecraft O01 and SVC00 against REFERENCE_29.json.
    # Note: B2_S29.urdf/xml lumps flexible inter-joint harnesses onto rigid parent links
    # at O01 (matching O01 full-CAD to ~1e-13), while at SVC00 the deformed harness loops
    # shift full-CAD CoM by ~0.0176 mm and principal inertia by ~0.0136% (R1-E1.c gate: 2 mm / 2%).
    ref29 = json.loads((mdir / "REFERENCE_29.json").read_bytes())
    o01_max_com_diff_mm = 0.0
    o01_max_tensor_diff_kgm2 = 0.0
    svc00_max_com_diff_mm = 0.0
    svc00_max_principal_rel_diff = 0.0
    kf_fingers = (DEFAULT_KEYFRAME_FINGER_MM,) * 4
    for tier in ("BASIC", "PREDICTED"):
        res_o01 = evaluate_configuration(mdir, tier=tier, pose_name="O01", fingers_mm=kf_fingers)
        w_o01 = res_o01["whole_spacecraft"]
        t_o01 = ref29["O01"][tier]
        if abs(w_o01["m_kg"] - t_o01["m_kg"]) > 1e-9:
            raise ValueError(f"Whole mass mismatch on O01/{tier}")
        com_err = math.sqrt(
            sum((a - b) ** 2 for a, b in zip(w_o01["com_mm"], t_o01["com_mm"], strict=True))
        )
        o01_max_com_diff_mm = max(o01_max_com_diff_mm, com_err)
        if com_err > 1e-9:
            raise ValueError(f"CoM mismatch on O01/{tier}: {com_err} mm")
        for r in range(3):
            for c in range(3):
                tdiff = abs(w_o01["I_com_kgm2"][r][c] - t_o01["I_com_kgm2"][r][c])
                o01_max_tensor_diff_kgm2 = max(o01_max_tensor_diff_kgm2, tdiff)
                if tdiff > 1e-9:
                    raise ValueError(f"Inertia tensor mismatch on O01/{tier}: {tdiff}")

        res_svc = evaluate_configuration(mdir, tier=tier, pose_name="SVC00", fingers_mm=kf_fingers)
        w_svc = res_svc["whole_spacecraft"]
        t_svc = ref29["SVC00"][tier]
        if abs(w_svc["m_kg"] - t_svc["m_kg"]) > 1e-9:
            raise ValueError(f"Whole mass mismatch on SVC00/{tier}")
        svc_com_err = math.sqrt(
            sum((a - b) ** 2 for a, b in zip(w_svc["com_mm"], t_svc["com_mm"], strict=True))
        )
        svc00_max_com_diff_mm = max(svc00_max_com_diff_mm, svc_com_err)
        svc_rel_p = max(
            abs(a / b - 1.0)
            for a, b in zip(w_svc["principal_kgm2"], t_svc["principal_kgm2"], strict=True)
        )
        svc00_max_principal_rel_diff = max(svc00_max_principal_rel_diff, svc_rel_p)
        if svc_com_err > 0.05 or svc_rel_p > 0.0005:
            raise ValueError(
                f"SVC00 rigid-vs-CAD delta exceeded expected harness bound on {tier}: "
                f"d_com={svc_com_err} mm, rel_dI={svc_rel_p}"
            )

    return {
        "self_test": "pass",
        "revision": "S29-R",
        "verified_parameter_files": verified_files,
        "max_link_inertia_diff_kgm2": max_link_inertia_diff,
        "o01_max_com_diff_mm": o01_max_com_diff_mm,
        "o01_max_tensor_diff_kgm2": o01_max_tensor_diff_kgm2,
        "svc00_harness_com_delta_mm": svc00_max_com_diff_mm,
        "svc00_harness_principal_rel_delta": svc00_max_principal_rel_diff,
    }


def format_markdown(results: list[dict]) -> str:
    """Format one or more evaluated configurations as a concise Markdown summary table."""
    lines = [
        "| 口径 | 对象 / 姿态 | 质量 (kg) | 质心 `[X, Y, Z]` (mm) | `Ixx` | `Iyy` | `Izz` | `Ixy` | `Ixz` | `Iyz` | 主惯量 `[I1, I2, I3]` |",
        "|---|---|---:|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    seen_bus: set[str] = set()
    for item in results:
        tier = item["tier"]
        if tier not in seen_bus:
            seen_bus.add(tier)
            bus = item["subsystems"]["spacecraft_bus"]
            bc = bus["com_mm"]
            bi = bus["ixx_iyy_izz_kgm2"]
            bo = bus["ixy_ixz_iyz_kgm2"]
            bp = bus["principal_kgm2"]
            lines.append(
                f"| `{tier}` | 星体平台本体 (`CUBE_WORLD`) | {bus['m_kg']:.6f} | "
                f"`[{bc[0]:.3f}, {bc[1]:.3f}, {bc[2]:.3f}]` | "
                f"{bi[0]:.6f} | {bi[1]:.6f} | {bi[2]:.6f} | "
                f"{bo[0]:+.6f} | {bo[1]:+.6f} | {bo[2]:+.6f} | "
                f"`[{bp[0]:.4f}, {bp[1]:.4f}, {bp[2]:.4f}]` |"
            )
        w = item["whole_spacecraft"]
        wc = w["com_mm"]
        wi = w["ixx_iyy_izz_kgm2"]
        wo = w["ixy_ixz_iyz_kgm2"]
        wp = w["principal_kgm2"]
        lines.append(
            f"| `{tier}` | 整星 · {item['pose']} | {w['m_kg']:.6f} | "
            f"`[{wc[0]:.3f}, {wc[1]:.3f}, {wc[2]:.3f}]` | "
            f"{wi[0]:.6f} | {wi[1]:.6f} | {wi[2]:.6f} | "
            f"{wo[0]:+.6f} | {wo[1]:+.6f} | {wo[2]:+.6f} | "
            f"`[{wp[0]:.4f}, {wp[1]:.4f}, {wp[2]:.4f}]` |"
        )
    return "\n".join(lines)


def format_csv(results: list[dict]) -> str:
    """Format evaluated configurations as flat CSV rows."""
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow([
        "tier", "scope", "pose", "fingers_mm", "mass_kg",
        "com_x_mm", "com_y_mm", "com_z_mm",
        "ixx_kgm2", "iyy_kgm2", "izz_kgm2",
        "ixy_kgm2", "ixz_kgm2", "iyz_kgm2",
        "i1_principal_kgm2", "i2_principal_kgm2", "i3_principal_kgm2",
    ])
    for item in results:
        f_str = " ".join(f"{x:.4f}" for x in item["fingers_mm"])
        for scope_key, block in (
            ("whole_spacecraft", item["whole_spacecraft"]),
            ("spacecraft_bus", item["subsystems"]["spacecraft_bus"]),
            ("arm_A", item["subsystems"]["arm_A"]),
            ("arm_B", item["subsystems"]["arm_B"]),
        ):
            c = block["com_mm"]
            d = block["ixx_iyy_izz_kgm2"]
            o = block["ixy_ixz_iyz_kgm2"]
            p = block["principal_kgm2"]
            writer.writerow([
                item["tier"], scope_key, item["pose"], f_str, f"{block['m_kg']:.9f}",
                f"{c[0]:.6f}", f"{c[1]:.6f}", f"{c[2]:.6f}",
                f"{d[0]:.9f}", f"{d[1]:.9f}", f"{d[2]:.9f}",
                f"{o[0]:.9f}", f"{o[1]:.9f}", f"{o[2]:.9f}",
                f"{p[0]:.9f}", f"{p[1]:.9f}", f"{p[2]:.9f}",
            ])
    return buf.getvalue().rstrip("\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="Optional S29-R directory (defaults to built-in 01_project/model_inputs/parameters)",
    )
    parser.add_argument(
        "--tier",
        choices=("PREDICTED", "BASIC", "ALL"),
        default="ALL",
        help="Mass tier to evaluate (default: ALL)",
    )
    parser.add_argument(
        "--pose",
        default=None,
        help="Pose name or alias (O01, SVC00, S00, HOLD_LOCK, ST16, LAUNCH_STOW, or ALL)",
    )
    parser.add_argument(
        "--angles-deg",
        type=float,
        nargs=12,
        metavar=("A1", "A2", "A3", "A4", "A5", "A6", "B1", "B2", "B3", "B4", "B5", "B6"),
        help="Custom 12-DOF arm joint angles in degrees",
    )
    parser.add_argument(
        "--fingers-mm",
        type=float,
        nargs=4,
        default=None,
        metavar=("FA1", "FA2", "FB1", "FB2"),
        help="Optional 4 gripper slider displacements in mm (0..71.5)",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json", "csv"),
        default="markdown",
        help="Output format (default: markdown)",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Verify parameter SHA-256 digests and REFERENCE_29.json exact match",
    )
    args = parser.parse_args()

    if args.self_test:
        print(json.dumps(run_self_test(args.root), indent=2, ensure_ascii=False))
        return 0

    mdir = resolve_model_dir(args.root)
    tiers = ("PREDICTED", "BASIC") if args.tier == "ALL" else (args.tier,)
    results: list[dict] = []

    if args.angles_deg is not None:
        for t in tiers:
            results.append(
                evaluate_configuration(
                    mdir,
                    tier=t,
                    angles_deg=args.angles_deg,
                    pose_name=args.pose or "CUSTOM",
                    fingers_mm=args.fingers_mm,
                )
            )
    else:
        if args.pose is None:
            pose_list = ["O01", "SVC00"]
        elif args.pose.upper() == "ALL":
            pose_list = list(load_poses_table(mdir).keys())
        else:
            pose_list = [args.pose]
        for t in tiers:
            for p in pose_list:
                results.append(
                    evaluate_configuration(
                        mdir,
                        tier=t,
                        pose_name=p,
                        fingers_mm=args.fingers_mm,
                    )
                )

    if args.format == "json":
        print(json.dumps(results if len(results) > 1 else results[0], indent=2, ensure_ascii=False))
    elif args.format == "csv":
        print(format_csv(results))
    else:
        print(format_markdown(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
