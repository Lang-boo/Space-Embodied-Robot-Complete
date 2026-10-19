"""Call the public dynamics API using the existing Chrono-enabled interpreter."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import spacecraft_dynamics as dynamics


def main():
    contract = dynamics.load_contract()
    contract["demo"]["duration_s"] = 0.05
    trajectory, runtime = dynamics.run(contract)
    print(json.dumps({"library_version": dynamics.__version__,
                      "diagnostics": dynamics.diagnostics(trajectory),
                      "runtime": runtime}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
