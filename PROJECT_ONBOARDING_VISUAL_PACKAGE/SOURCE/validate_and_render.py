from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "PROJECT_ONBOARDING_VISUAL_PACKAGE"
PDF_PATH = PACKAGE / "PDF" / "Space_Embodied_Robot_Onboarding_Book_V1.pdf"
DOCX_PATH = PACKAGE / "EDITABLE" / "Space_Embodied_Robot_Onboarding_Book_V1.docx"
MD_PATH = PACKAGE / "EDITABLE" / "Space_Embodied_Robot_Onboarding_Book_V1.md"
DOCX_PDF_PATH = PACKAGE / "QA" / "docx_render" / "Space_Embodied_Robot_Onboarding_Book_V1_Word.pdf"
DOCX_LO_PDF_PATH = (
    PACKAGE
    / "QA"
    / "docx_render"
    / "Space_Embodied_Robot_Onboarding_Book_V1_LibreOffice.pdf"
)
QA = PACKAGE / "QA"
PDF_RENDER = QA / "pdf_render"
DOCX_RENDER = QA / "docx_render" / "pages"
DOCX_LO_RENDER = QA / "docx_render" / "libreoffice_pages"
CONTACT = QA / "contact_sheets"

FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_BOLD = "C:/Windows/Fonts/msyhbd.ttc"

NEEDLES = [
    "B5.1_REVISE_INTERFACE_COLLISION",
    "B51_REVISE_INTERFACE_COLLISION",
    "B5.2",
    "PHASE1_IN_PROGRESS_FAIL_CLOSED",
    "H10_OPEN_0_OF_28",
    "WAVE1_REPEAT",
    "CONCEPTUAL ONLY",
    "69/69 MATCH",
]

CHAPTERS = [
    "01 · 研究思路",
    "02 · 12U 航天器",
    "03 · B601 机械臂",
    "04 · 数字线程",
    "05 · B5.1 Gate Dashboard",
    "06 · 问题图谱",
    "07 · B5.2",
    "08 · Future Work",
    "09 · 团队角色",
    "10 · 六条工程规则",
]


def clean_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    for item in path.iterdir():
        if item.is_file():
            item.unlink()
        elif item.is_dir():
            shutil.rmtree(item)


def render_pdf(path: Path, out_dir: Path, scale: float = 1.55) -> list[Path]:
    clean_dir(out_dir)
    doc = pdfium.PdfDocument(str(path))
    outputs: list[Path] = []
    for idx in range(len(doc)):
        page = doc[idx]
        bitmap = page.render(scale=scale)
        image = bitmap.to_pil().convert("RGB")
        out = out_dir / f"page_{idx + 1:03d}.png"
        image.save(out, optimize=True)
        outputs.append(out)
        page.close()
    doc.close()
    return outputs


def make_contacts(page_paths: list[Path], prefix: str, group_size: int = 6) -> list[Path]:
    CONTACT.mkdir(parents=True, exist_ok=True)
    for old in CONTACT.glob(f"{prefix}_*.png"):
        old.unlink()
    font = ImageFont.truetype(FONT, 20)
    font_bold = ImageFont.truetype(FONT_BOLD, 23)
    result: list[Path] = []
    thumb_w = 545
    thumb_h = 386
    cell_w = 570
    cell_h = 438
    cols = 3
    rows = 2
    for batch_idx in range(0, len(page_paths), group_size):
        subset = page_paths[batch_idx : batch_idx + group_size]
        sheet = Image.new("RGB", (cell_w * cols, cell_h * rows + 48), "white")
        draw = ImageDraw.Draw(sheet)
        draw.rectangle((0, 0, sheet.width, 48), fill="#0D2A4A")
        draw.text(
            (18, 11),
            f"{prefix.upper()} · pages {batch_idx + 1}–{batch_idx + len(subset)}",
            font=font_bold,
            fill="white",
        )
        for local_idx, path in enumerate(subset):
            with Image.open(path) as source:
                page = source.convert("RGB")
                page.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            col = local_idx % cols
            row = local_idx // cols
            x = col * cell_w + (cell_w - page.width) // 2
            y = 48 + row * cell_h + 28
            sheet.paste(page, (x, y))
            draw.rectangle((x - 1, y - 1, x + page.width, y + page.height), outline="#98A2B3", width=1)
            draw.text(
                (col * cell_w + 12, 48 + row * cell_h + 4),
                f"p.{batch_idx + local_idx + 1:02d}",
                font=font,
                fill="#0D2A4A",
            )
        out = CONTACT / f"{prefix}_{batch_idx // group_size + 1:02d}.png"
        sheet.save(out, optimize=True)
        result.append(out)
    return result


def pdf_checks(path: Path) -> dict:
    reader = PdfReader(str(path))
    texts = [(page.extract_text() or "") for page in reader.pages]
    text = "\n".join(texts)
    normalized_text = " ".join(text.replace("∙", "·").split())
    image_xobjects = 0
    for page in reader.pages:
        try:
            resources = page.get("/Resources", {})
            xobjects = resources.get("/XObject", {})
            for obj in xobjects.values():
                resolved = obj.get_object()
                if resolved.get("/Subtype") == "/Image":
                    image_xobjects += 1
        except Exception:
            pass
    return {
        "pages": len(reader.pages),
        "landscape_pages": sum(
            1 for page in reader.pages if float(page.mediabox.width) > float(page.mediabox.height)
        ),
        "blank_text_pages": [idx + 1 for idx, item in enumerate(texts) if len(item.strip()) < 20],
        "text_chars": len(text),
        "needles": {
            needle: needle in text or needle in normalized_text
            for needle in NEEDLES
        },
        "chapters": {
            chapter: chapter in text or chapter in normalized_text
            for chapter in CHAPTERS
        },
        "image_xobjects": image_xobjects,
    }


def docx_checks(path: Path) -> dict:
    with zipfile.ZipFile(path) as archive:
        bad_member = archive.testzip()
        media = [name for name in archive.namelist() if name.startswith("word/media/")]
        xml_text = archive.read("word/document.xml").decode("utf-8", errors="replace")
    doc = Document(str(path))
    section = doc.sections[0]
    text = "\n".join(paragraph.text for paragraph in doc.paragraphs)
    return {
        "zip_test": "PASS" if bad_member is None else bad_member,
        "paragraphs": len(doc.paragraphs),
        "tables": len(doc.tables),
        "inline_shapes": len(doc.inline_shapes),
        "embedded_media": len(media),
        "landscape": section.page_width > section.page_height,
        "page_width_cm": round(section.page_width.cm, 2),
        "page_height_cm": round(section.page_height.cm, 2),
        "toc_field_present": 'TOC \\o "1-2"' in xml_text,
        "needles": {needle: needle in text or needle in xml_text for needle in NEEDLES},
        "chapters": {chapter: chapter in text for chapter in CHAPTERS},
    }


def markdown_checks(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    return {
        "chars": len(text),
        "needles": {needle: needle in text for needle in NEEDLES},
        "chapters": {chapter: chapter in text for chapter in CHAPTERS},
        "figure_links": text.count("../FIGURES/"),
    }


def main() -> None:
    for required in (PDF_PATH, DOCX_PATH, MD_PATH, DOCX_PDF_PATH, DOCX_LO_PDF_PATH):
        if not required.exists():
            raise FileNotFoundError(required)
    pdf_pages = render_pdf(PDF_PATH, PDF_RENDER)
    docx_pages = render_pdf(DOCX_PDF_PATH, DOCX_RENDER)
    docx_lo_pages = render_pdf(DOCX_LO_PDF_PATH, DOCX_LO_RENDER)
    pdf_contacts = make_contacts(pdf_pages, "pdf")
    docx_contacts = make_contacts(docx_pages, "docx")
    docx_lo_contacts = make_contacts(docx_lo_pages, "docx_libreoffice")
    report = {
        "pdf": pdf_checks(PDF_PATH),
        "docx": docx_checks(DOCX_PATH),
        "docx_word_render_pdf": pdf_checks(DOCX_PDF_PATH),
        "docx_libreoffice_render_pdf": pdf_checks(DOCX_LO_PDF_PATH),
        "markdown": markdown_checks(MD_PATH),
        "rendered": {
            "pdf_pages": len(pdf_pages),
            "docx_pages": len(docx_pages),
            "docx_libreoffice_pages": len(docx_lo_pages),
            "pdf_contacts": [str(path.relative_to(PACKAGE)).replace("\\", "/") for path in pdf_contacts],
            "docx_contacts": [str(path.relative_to(PACKAGE)).replace("\\", "/") for path in docx_contacts],
            "docx_libreoffice_contacts": [
                str(path.relative_to(PACKAGE)).replace("\\", "/")
                for path in docx_lo_contacts
            ],
        },
    }
    out = QA / "qa_machine_report.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
