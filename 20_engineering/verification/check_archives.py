"""Verify one S29-R distribution archive, or the full set. Does not extract or execute files."""
import argparse
import csv
import hashlib
from pathlib import Path
import re
import sys
from zipfile import ZipFile, BadZipFile

INDEX = Path(__file__).resolve().with_name("archives.csv")
NAMES = {"B2_MOTION.zip", "B2_HANDOFF.zip"} | {
    f"B2_{name}_AP214.zip" for name in ("O01", "SVC00", "FULL", "HANDOFF", "SECTORS")
}


def catalog():
    with INDEX.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != len(NAMES) or {r["filename"] for r in rows} != NAMES:
        raise ValueError("交付清单的文件名不全或重复")
    for row in rows:
        if not re.fullmatch("[0-9a-f]{64}", row["sha256"]):
            raise ValueError(f"摘要格式有误 {row['filename']}")
        if min(int(row[key]) for key in ("payload_files", "archive_bytes")) <= 0:
            raise ValueError(f"长度或文件数有误 {row['filename']}")
    return {r["filename"]: r for r in rows}


def check(path, row):
    with path.open("rb") as data:
        data.seek(0, 2)
        if data.tell() != int(row["archive_bytes"]):
            raise ValueError("压缩包长度不同")
        data.seek(0)
        h = hashlib.sha256()
        for block in iter(lambda: data.read(4 * 1024 * 1024), b""):
            h.update(block)
        if h.hexdigest() != row["sha256"]:
            raise ValueError("文件摘要不同")
        with ZipFile(data) as pack:
            names = pack.namelist()
            if len({name.casefold() for name in names}) != len(names):
                raise ValueError("包内有同名文件")
            members = set(names) - {"SHA256.txt"}
            if len(members) != int(row["payload_files"]):
                raise ValueError("包内文件数不同")
            if path.name.endswith("_AP214.zip"):
                if "SHA256.txt" not in names or not any(n.lower().endswith(".step") for n in members):
                    raise ValueError("缺少 STEP 或成员清单")
            else:
                top = "B2_S29_MOTION.SLDASM" if path.name == "B2_MOTION.zip" else "B2_HANDOFF.SLDASM"
                if top not in members or not all(n.upper().endswith((".SLDPRT", ".SLDASM")) for n in members):
                    raise ValueError("未找到原生总装或包内类型与记录不同")
    return len(members)


def main():
    parser = argparse.ArgumentParser(description="核对 S29-R 原始压缩包，无需解压。")
    parser.add_argument("source", type=Path, help="七包所在目录或单个压缩包")
    args = parser.parse_args()
    try:
        index = catalog()
    except (OSError, KeyError, ValueError) as exc:
        parser.error(str(exc))
    directory = args.source.is_dir()
    if not directory and args.source.name not in index:
        parser.error("请提供存在的交付目录或清单内的压缩包")
    items = list(index) if directory else [args.source.name]
    errors = 0
    for name in items:
        path = args.source / name if directory else args.source
        try:
            count = check(path, index[name])
        except (OSError, ValueError, BadZipFile) as exc:
            print(f"未通过  {name}  {exc}", file=sys.stderr)
            errors += 1
        else:
            print(f"一致    {name}  {count} 份")
    print(f"压缩包通过 {len(items) - errors}/{len(items)}")
    return int(errors != 0)


if __name__ == "__main__":
    sys.exit(main())
