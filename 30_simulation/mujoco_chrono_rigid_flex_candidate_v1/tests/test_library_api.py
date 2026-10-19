from pathlib import Path
import subprocess
import sys

import numpy as np

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE))
import spacecraft_dynamics as dynamics


def test_namespaced_import_does_not_load_generic_modules_or_change_sys_path():
    code = (
        "import sys; before=list(sys.path); import spacecraft_dynamics as d; "
        "assert sys.path==before; "
        "assert not {'contracts','geometry','chrono_model','simulation','mujoco_scene'} & set(sys.modules); "
        "assert 'pychrono' not in sys.modules; "
        "assert d.CoupledModel.__module__=='spacecraft_dynamics.chrono_model'; "
        "assert d.load_contract()['authority']['hardware_valid'] is False"
    )
    subprocess.run([sys.executable, "-c", code], cwd=PACKAGE, check=True, capture_output=True, text=True)


def test_public_api_runs_records_and_reloads_independent_trajectory(tmp_path):
    contract = dynamics.load_contract()
    contract["demo"]["duration_s"] = .01
    trajectory, runtime = dynamics.run(contract)
    record = dynamics.save_run(tmp_path/"run", contract, trajectory, runtime)
    with np.load(tmp_path/"run"/"trajectory.npz", allow_pickle=False) as saved:
        np.testing.assert_array_equal(saved["panel_nodes_m"], trajectory["panel_nodes_m"])
    assert record["diagnostics"]["mass_kg"] == 29.56
    assert record["runtime"]["nonconverged_steps"] == 0
    assert record["contract"]["authority"]["release_credit"] is False
    assert "spacecraft_dynamics/__init__.py" in record["source_sha256"]
