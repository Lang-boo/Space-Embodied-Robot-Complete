from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def find_soffice() -> Path:
    candidates = [
        shutil.which("soffice.com"),
        shutil.which("soffice.exe"),
        r"C:\Program Files\LibreOffice\program\soffice.com",
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.com",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return Path(candidate)
    raise FileNotFoundError("LibreOffice soffice executable was not found.")


def render_docx(input_docx: Path, output_pdf: Path) -> dict[str, object]:
    input_docx = input_docx.resolve(strict=True)
    output_pdf = output_pdf.resolve()
    output_pdf.parent.mkdir(parents=True, exist_ok=True)

    soffice = find_soffice()
    temp_root = Path(r"C:\tmp")
    temp_root.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="lo_profile_", dir=temp_root) as profile_dir:
        profile_uri = Path(profile_dir).resolve().as_uri()
        with tempfile.TemporaryDirectory(prefix="lo_output_", dir=temp_root) as output_dir:
            command = [
                str(soffice),
                "--headless",
                "--nologo",
                "--nodefault",
                "--nolockcheck",
                "--nofirststartwizard",
                f"-env:UserInstallation={profile_uri}",
                "--convert-to",
                "pdf:writer_pdf_Export",
                "--outdir",
                output_dir,
                str(input_docx),
            ]
            environment = os.environ.copy()
            environment["PYTHONIOENCODING"] = "utf-8"
            completed = subprocess.run(
                command,
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=environment,
                timeout=180,
            )
            converted = Path(output_dir) / f"{input_docx.stem}.pdf"
            if completed.returncode != 0 or not converted.is_file():
                raise RuntimeError(
                    "LibreOffice conversion failed.\n"
                    f"exit_code={completed.returncode}\n"
                    f"stdout={completed.stdout}\n"
                    f"stderr={completed.stderr}"
                )
            shutil.copy2(converted, output_pdf)

    return {
        "status": "PASS",
        "input_docx": str(input_docx),
        "output_pdf": str(output_pdf),
        "output_bytes": output_pdf.stat().st_size,
        "soffice": str(soffice),
        "profile_uri_scheme": "file:///",
        "stdout": completed.stdout.strip(),
        "stderr": completed.stderr.strip(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render DOCX to PDF through LibreOffice with an isolated valid profile URI."
    )
    parser.add_argument("input_docx", type=Path)
    parser.add_argument("output_pdf", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            render_docx(args.input_docx, args.output_pdf),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
