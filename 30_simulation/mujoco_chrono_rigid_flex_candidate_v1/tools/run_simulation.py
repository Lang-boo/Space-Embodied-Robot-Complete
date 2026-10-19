"""Solve once in Chrono; write a new, independently replayable result directory."""
from pathlib import Path
import argparse
import json
import sys
from datetime import datetime

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from contracts import load_contract, PACKAGE
from simulation import run, save_run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--duration", type=float)
    parser.add_argument("--dt", type=float)
    parser.add_argument("--span-elements", type=int)
    parser.add_argument("--tip-speed", type=float)
    parser.add_argument("--no-excitation", action="store_true")
    args = parser.parse_args()
    contract = load_contract()
    for arg, section, key in ((args.duration, "demo", "duration_s"), (args.dt, "time_integration", "step_s"),
                              (args.tip_speed, "demo", "tip_relative_velocity_m_s")):
        if arg is not None:
            contract[section][key] = arg
    if args.span_elements is not None:
        contract["solar_wings"]["mesh"]["span_elements"] = args.span_elements
    folder = args.output or PACKAGE/"results"/datetime.now().strftime("run_%Y%m%d_%H%M%S")
    if folder.exists():
        parser.error(f"Output already exists; choose a new directory: {folder}")
    data, info = run(contract, excitation=not args.no_excitation, progress=True)
    result = save_run(folder, contract, data, info)
    print(json.dumps(result["diagnostics"], indent=2, allow_nan=False))
    print(f"Saved: {folder.resolve()}")


if __name__ == "__main__":
    main()
