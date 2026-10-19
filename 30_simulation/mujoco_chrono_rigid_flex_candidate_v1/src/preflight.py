"""Fail-closed deployment checks for MuJoCo and official Project Chrono."""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any

if __package__:
    from .contracts import load_contract
    from .chrono_model import ChronoUnavailable, chrono_version as installed_chrono_version, require_chrono_fea
else:
    from contracts import load_contract
    from chrono_model import ChronoUnavailable, chrono_version as installed_chrono_version, require_chrono_fea


def _module_available(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, OSError):
        return False


def _gpu() -> dict[str, Any]:
    binary = shutil.which("nvidia-smi")
    if binary is None:
        return {"available": False, "reason": "NVIDIA_SMI_NOT_FOUND"}
    try:
        text = subprocess.check_output(
            [binary, "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"],
            text=True, stderr=subprocess.STDOUT, timeout=10,
        ).strip()
        name, vram, driver = [part.strip() for part in text.splitlines()[0].split(",")]
        return {"available": True, "name": name, "vram_mb": int(vram), "driver": driver}
    except (OSError, subprocess.SubprocessError, ValueError, IndexError) as exc:
        return {"available": False, "reason": f"NVIDIA_SMI_QUERY_FAILED:{type(exc).__name__}"}


def evaluate() -> dict[str, Any]:
    contract = load_contract()
    gpu = _gpu()
    chrono_version = None
    chrono_path = None
    chrono_error = None
    try:
        chrono, _ = require_chrono_fea()
        chrono_fea = True
        chrono_version = installed_chrono_version(chrono)
        chrono_path = chrono.__file__
    except ChronoUnavailable as exc:
        chrono_fea = False
        chrono_error = str(exc)
    mujoco_available = _module_available("mujoco")
    mujoco_version = None
    if mujoco_available:
        import mujoco  # type: ignore
        mujoco_version = mujoco.__version__
    return {
        "schema": "MUJOCO_CHRONO_PREFLIGHT_V1",
        "candidate_status": contract["status"],
        "python": sys.executable,
        "chrono": {
            "module_available": _module_available("pychrono"),
            "fea_module_available": chrono_fea,
            "import_name": "pychrono.fea",
            "version": chrono_version,
            "module_path": chrono_path,
            "error": chrono_error,
            "status": "READY" if chrono_fea else "BLOCKED_OFFICIAL_PYCHRONO_FEA_NOT_AVAILABLE",
        },
        "mujoco": {
            "module_available": mujoco_available,
            "version": mujoco_version,
            "gpu": gpu,
            "status": "READY" if mujoco_available and mujoco_version == "3.12.0" else "BLOCKED_MUJOCO_3_12_0_REQUIRED",
        },
        "authorization": contract["authority"],
    }


def main() -> int:
    print(json.dumps(evaluate(), indent=2, ensure_ascii=False, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
