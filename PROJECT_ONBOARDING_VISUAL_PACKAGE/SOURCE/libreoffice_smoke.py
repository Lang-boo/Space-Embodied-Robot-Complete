from __future__ import annotations

import argparse
import json
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt
from PIL import Image, ImageDraw


def build_documents(output_dir: Path) -> dict[str, str]:
    output_dir.mkdir(parents=True, exist_ok=True)

    text_docx = output_dir / "smoke_text_only.docx"
    text_doc = Document()
    text_doc.styles["Normal"].font.name = "Microsoft YaHei"
    text_doc.styles["Normal"].font.size = Pt(11)
    text_doc.add_heading("LibreOffice 转换冒烟测试", level=1)
    text_doc.add_paragraph(
        "这是一份仅包含中文、英文与数字的最小文档。"
        "若它能成功转为 PDF，则 LibreOffice 的基础 Writer 链路可用。"
    )
    text_doc.add_paragraph("LibreOffice / DOCX / PDF / 2026-07-29")
    text_doc.save(text_docx)

    png_path = output_dir / "smoke_image.png"
    image = Image.new("RGB", (1200, 500), "#f4f8ff")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(
        (40, 40, 1160, 460),
        radius=36,
        fill="#ffffff",
        outline="#1f5f99",
        width=6,
    )
    draw.rectangle((90, 115, 390, 385), fill="#1f5f99")
    draw.rectangle((450, 115, 750, 385), fill="#38a3a5")
    draw.rectangle((810, 115, 1110, 385), fill="#f4a261")
    image.save(png_path, format="PNG", optimize=False)

    image_docx = output_dir / "smoke_with_png.docx"
    image_doc = Document()
    image_doc.styles["Normal"].font.name = "Microsoft YaHei"
    image_doc.styles["Normal"].font.size = Pt(11)
    image_doc.add_heading("LibreOffice PNG 媒体测试", level=1)
    image_doc.add_paragraph(
        "此文档在最小文本基础上插入一张标准 RGB PNG，"
        "用于区分 Writer 基础故障与图片解码故障。"
    )
    image_doc.add_picture(str(png_path), width=Inches(6.2))
    image_doc.save(image_docx)

    result = {
        "text_docx": str(text_docx),
        "image_docx": str(image_docx),
        "png": str(png_path),
    }
    (output_dir / "smoke_inputs.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    print(json.dumps(build_documents(args.output_dir), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
