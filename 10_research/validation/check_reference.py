"""Read-only S29-R input and playback checks. Python 3.10+, standard library."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE.parents[1] / "01_project/model_inputs/research_inputs.json"
IDENTITY = (1.0, 0.0, 0.0, 0.0)
JOINTS = [f"{side}{n}" for side in "AB" for n in range(1, 7)]
Q_COLS = ("星体姿态四元数 w", "x", "y", "z")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def separation_deg(q, ref):
    """Shortest rotation between unit quaternions, stable near zero and under sign flips."""
    require(all(len(v) == 4 and abs(math.hypot(*v) - 1) <= 1e-9 for v in (q, ref)),
            "Expected unit quaternions in w,x,y,z order")
    minus = math.dist(q, ref)
    plus = math.dist(q, tuple(-x for x in ref))
    return math.degrees(4 * math.atan2(min(minus, plus), max(minus, plus)))


def check_inputs(root, spec):
    require(spec["revision"] == "S29-R" and len(spec["files"]) == 35, "Wrong manifest")
    inventory = root / "INVENTORY.csv"
    require(sha256(inventory) == spec["inventory_sha256"], "Inventory digest mismatch")
    with inventory.open(encoding="utf-8-sig", newline="") as stream:
        entries = {item["path"]: item for item in csv.DictReader(stream)}
    seen = set()
    for item in spec["files"]:
        name = item["path"]
        path = (root / name).resolve()
        require(path.is_relative_to(root) and name not in seen, f"Invalid input path: {name}")
        seen.add(name)
        require(int(entries[name]["size"]) == item["bytes"] == path.stat().st_size and
                entries[name]["SHA256"] == item["sha256"] == sha256(path), name)
    expected = [f"01_model/TRAJ_CYCLE{n}.csv" for n in (1, 2)]
    require([c["path"] for c in spec["cycles"]] == expected and
            set(expected + ["01_model/REFERENCE_29.json", "01_model/ARM_JOINTS.csv"]) <= seen,
            "Missing required inputs")
    ref = json.loads((root / "01_model/REFERENCE_29.json").read_bytes())
    for pose in ("O01", "SVC00"):
        for mass in ("BASIC", "PREDICTED"):
            expected_kg = spec["mass_models"][mass]["mass_kg"]
            require(abs(ref[pose][mass]["m_kg"] - expected_kg) <= 0.5e-6, f"{pose}/{mass}")
    with (root / "01_model/ARM_JOINTS.csv").open(encoding="utf-8-sig", newline="") as stream:
        joints = list(csv.DictReader(stream))
    require([int(j["J"]) for j in joints] == list(range(1, 7)), "Joint order")
    return [(float(j["lo_rad"]), float(j["hi_rad"])) for j in joints] * 2


def read_cycle(path, cycle, limits):
    initial = previous = step = None
    count = 0
    deviation = 0.0
    margin = math.inf
    peaks = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for count, row in enumerate(csv.DictReader(stream), start=1):
            require(None not in row and all(v is not None and math.isfinite(float(v))
                                            for v in row.values()), f"Bad record {count}")
            t = float(row["时间 s"])
            stage = int(row["段号"])
            q = tuple(float(row[key]) for key in Q_COLS)
            if initial is None:
                require(t == cycle["start_s"], "Cycle start")
                initial = q
            else:
                step = t - previous
                require(step > 0, "Non-increasing time")
            previous = t
            for key, (low, high) in zip(JOINTS, limits, strict=True):
                angle = math.radians(float(row[key + " °"]))
                margin = min(margin, angle - low, high - angle)
            for label, ref in (("identity", IDENTITY), ("cycle_start", initial)):
                angle = separation_deg(q, ref)
                if label == "identity":
                    deviation = max(deviation, abs(angle - float(row["星体转角 °"])))
                if label not in peaks or angle > peaks[label]["angle_deg"]:
                    peaks[label] = dict(angle_deg=angle, time_s=t, stage=stage)
    require(count == cycle["data_rows"] and step is not None, "Cycle sample count")
    require(abs(previous - cycle["last_s"]) < 1e-8 and
            abs(step - cycle["last_interval_s"]) < 1e-8, "Cycle end or last interval")
    require(margin >= 0, "Joint limit exceeded at a playback sample")
    require(deviation <= 1e-6, "Recorded rotation inconsistent with quaternion")
    return dict(rows=count, end_s=previous, initial_deg=separation_deg(initial, IDENTITY),
                min_sampled_margin_rad=margin, max_column_difference_deg=deviation, peaks=peaks)


def self_test():
    a = math.sqrt(0.5)
    quarter = (a, 0.0, 0.0, a)
    require(abs(separation_deg(quarter, IDENTITY) - 90) < 1e-10, "Quarter turn")
    require(separation_deg(quarter, tuple(-v for v in quarter)) == 0, "Opposite signs")
    require(abs(separation_deg((0, 1, 0, 0), IDENTITY) - 180) < 1e-10, "Half turn")
    require(abs(separation_deg((math.cos(1e-9), 0, math.sin(1e-9), 0), IDENTITY)
                - math.degrees(2e-9)) < 1e-14, "Small angle")
    try:
        separation_deg((0, 0, 0, 0), IDENTITY)
    except ValueError:
        return {"self_test": "pass", "external_data_read": False}
    raise ValueError("Zero quaternion accepted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--root", type=Path, help="S29-R delivery directory containing INVENTORY.csv")
    group.add_argument("--self-test", action="store_true", help="Synthetic quaternions only")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    root = args.root.resolve(strict=True)
    spec = json.loads(MANIFEST.read_bytes())
    limits = check_inputs(root, spec)
    cycles = [read_cycle(root / c["path"], c, limits) for c in spec["cycles"]]
    return dict(revision=spec["revision"], verified_files=len(spec["files"]), cycles=cycles)


if __name__ == "__main__":
    try:
        print(json.dumps(main(), indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as exc:
        raise SystemExit(f"Reference check failed: {exc}") from exc
