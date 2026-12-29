"""Inspect recorded S29-R samples by stage. No dynamics or contact solver."""
import argparse
import csv
import importlib.util
import json
import math
from itertools import groupby
from pathlib import Path

from kinematics.arm_chain import read_chains

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
FINGERS = [f"{side} 指{n} mm" for side in "AB" for n in (1, 2)]
MODEL = "01_model/B2_S29.urdf"


def reference():
    """Load only the repository checker. Never import code from the input directory."""
    path = PROJECT / "10_research/validation/check_reference.py"
    module = importlib.util.spec_from_file_location("check_reference", path)
    ref = importlib.util.module_from_spec(module)
    module.loader.exec_module(ref)
    return ref


def read_samples(path, ref, limits, chains):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        initial = None
        for line, row in enumerate(csv.DictReader(stream), 2):
            t = float(row["时间 s"])
            q = tuple(float(row[col]) for col in ref.Q_COLS)
            if initial is None:
                initial = q
            angles = [float(row[j + " °"]) for j in ref.JOINTS]
            rates = [float(row[j + " 速度 °/s"]) for j in ref.JOINTS]
            fingers = [float(row[col]) for col in FINGERS]
            ref.require(all(map(math.isfinite, [t, *angles, *rates, *fingers])), f"Line {line}")
            for x, (lo, hi) in zip(fingers, (p for c in chains for p in c.limits[6:]), strict=True):
                ref.require(lo <= x / 1000 <= hi, f"Slider out of range on line {line}")
            margins = [min(math.radians(x) - lo, hi - math.radians(x))
                       for x, (lo, hi) in zip(angles, limits, strict=True)]
            speed = max(range(len(rates)), key=lambda j: abs(rates[j]))
            near = min(range(len(margins)), key=margins.__getitem__)
            yield dict(line=line, stage=int(row["段号"]), t=t, angles=angles, rates=rates,
                       fingers=fingers, identity=ref.separation_deg(q, ref.IDENTITY),
                       cycle_start=ref.separation_deg(q, initial),
                       speed=abs(rates[speed]), speed_joint=ref.JOINTS[speed],
                       margin=math.degrees(margins[near]), margin_joint=ref.JOINTS[near])


def keyframe(row, chains):
    """All displayed joint and slider values belong to this single source sample."""
    points = []
    for i, chain in enumerate(chains):
        radians = [math.radians(a) for a in row["angles"][6*i:6*i+6]]
        metres = [mm / 1000 for mm in row["fingers"][2*i:2*i+2]]
        points.append(chain.points(radians, metres))
    return {**row, "points": points}


def summarize(cycle, stage, records, chains):
    peaks = {key: max(records, key=lambda x: x[key]) for key in ("identity", "cycle_start", "speed")}
    peaks["margin"] = min(records, key=lambda x: x["margin"])
    row = dict(cycle=cycle, stage=stage, samples=len(records),
               first_s=records[0]["t"], last_s=records[-1]["t"])
    frames = {}
    for name, item in peaks.items():
        label = {"speed": "max_abs_rate_deg_s", "margin": "min_limit_margin_deg"}.get(
            name, "max_" + name + "_deg")
        row[label] = item[name]
        row[name + "_time_s"] = item["t"]
        row[name + "_csv_line"] = item["line"]
        if name in ("speed", "margin"):
            row[name + "_joint"] = item[name + "_joint"]
        frames.setdefault(item["line"], item)
    return {"row": row, "frames": {k: keyframe(v, chains) for k, v in frames.items()}}


def inspect(root):
    root = root.resolve(strict=True)
    ref = reference()
    spec = json.loads(ref.MANIFEST.read_bytes())
    limits = ref.check_inputs(root, spec)
    hashes = {entry["path"]: entry["sha256"] for entry in spec["files"]}
    ref.require(MODEL in hashes and spec["default"] == "PREDICTED", "Unexpected model")
    chains = read_chains(root / MODEL)
    ref.require([pair for arm in chains for pair in arm.limits[:6]] == limits,
                "Joint limits differ from URDF")
    results = []
    for index, cycle in enumerate(spec["cycles"], 1):
        path = root / cycle["path"]
        check = ref.read_cycle(path, cycle, limits)
        samples = read_samples(path, ref, limits, chains)
        stages = [summarize(index, stage, list(group), chains)
                  for stage, group in groupby(samples, key=lambda x: x["stage"])]
        ref.require([x["row"]["stage"] for x in stages] == list(range(17)), "Stage sequence")
        ref.require(sum(x["row"]["samples"] for x in stages) == check["rows"], "Sample count")
        for key, target in check["peaks"].items():
            name = "max_" + key + "_deg"
            best = max((x["row"] for x in stages), key=lambda x: x[name])
            ref.require((best[name], best[key + "_time_s"], best["stage"]) ==
                        (target["angle_deg"], target["time_s"], target["stage"]),
                        "Inconsistent attitude peak")
        ref.require(ref.sha256(path) == hashes[cycle["path"]], "Recording changed during read")
        results.append(dict(source=cycle["path"], sha256=hashes[cycle["path"]],
                            check=check, stages=stages))
    ref.require(ref.sha256(root / MODEL) == hashes[MODEL], "Model changed during read")
    return dict(revision=spec["revision"], verified_files=len(hashes), urdf=MODEL,
                model_sha256=hashes[MODEL], cycles=results)


def export(report, destination, root):
    destination = destination.resolve()
    if destination.is_relative_to(root.resolve()):
        raise ValueError("Choose an output directory outside the input tree")
    template = (HERE / "visualization/replay_template.html").read_text(encoding="utf-8")
    if template.count("__RECORDS__") != 1:
        raise ValueError("Invalid HTML template")
    payload = json.dumps(report, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    page = template.replace("__RECORDS__", payload.replace("<", "\\u003c"))
    rows = [stage["row"] for run in report["cycles"] for stage in run["stages"]]
    destination.mkdir(parents=True, exist_ok=False)
    with (destination / "stage_peaks.csv").open("x", encoding="utf-8-sig", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    with (destination / "replay.html").open("x", encoding="utf-8", newline="\n") as output:
        output.write(page)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="S29-R directory with INVENTORY.csv")
    parser.add_argument("--out", type=Path, help="New directory for stage CSV and offline HTML")
    args = parser.parse_args()
    report = inspect(args.root)
    if args.out is not None:
        export(report, args.out, args.root)
    print(json.dumps(dict(revision=report["revision"], verified_files=report["verified_files"],
                          cycles=[run["check"] for run in report["cycles"]]),
                     indent=2, allow_nan=False))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as exc:
        raise SystemExit(f"Replay check failed: {exc}") from exc
