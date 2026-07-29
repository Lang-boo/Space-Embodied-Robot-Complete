# -*- coding: utf-8 -*-
"""
build_docx.py — 从主文档 md 生成可编辑 DOCX(A4 横版)。
用法: cd SOURCE && python build_docx.py
输入: ../EDITABLE/Space_Embodied_Robot_Onboarding_Book_V1.md
输出: ../EDITABLE/Space_Embodied_Robot_Onboarding_Book_V1.docx
"""
import os
import re
import datetime
from PIL import Image as PILImage

import docx
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
MD = os.path.join(PKG, "EDITABLE", "Space_Embodied_Robot_Onboarding_Book_V1.md")
OUT = os.path.join(PKG, "EDITABLE", "Space_Embodied_Robot_Onboarding_Book_V1.docx")
LOG = os.path.join(HERE, "generation_log.md")

NAVY = RGBColor(0x0B, 0x3D, 0x91)
GRAY = RGBColor(0x66, 0x66, 0x66)
C_PASS = RGBColor(0x2E, 0x7D, 0x32)
C_HOLD = RGBColor(0xB0, 0x7D, 0x00)
C_FAIL = RGBColor(0xC6, 0x28, 0x28)
C_PLAN = RGBColor(0x61, 0x61, 0x61)

CN_FONT = "微软雅黑"

def set_cn(run, size=None, bold=None, color=None):
    run.font.name = "Calibri"
    r = run._element.rPr.rFonts
    r.set(qn("w:eastAsia"), CN_FONT)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color:
        run.font.color.rgb = color

def shade_para(p, hexcolor):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hexcolor)
    pPr.append(shd)

def shade_cell(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)

def add_banner(doc, text):
    if "FAIL" in text or "REVISE" in text or "禁止" in text:
        fill = "C62828"
    elif "HOLD" in text or "PROVISIONAL" in text or "PENDING" in text or "FUTURE" in text:
        fill = "B07D00"
    else:
        fill = "0B3D91"
    p = doc.add_paragraph()
    shade_para(p, fill)
    run = p.add_run(text)
    set_cn(run, size=11, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
    p.paragraph_format.space_after = Pt(8)
    return p

def status_color(t):
    t = t.strip()
    if t == "PASS" or t.startswith("accepted") or t.startswith("frozen") or t == "绿":
        return C_PASS
    if "FAIL" in t or t == "红":
        return C_FAIL
    if "HOLD" in t or "CONTRACT" in t or "PROVISIONAL" in t or t == "橙" or "PENDING" in t:
        return C_HOLD
    if "PLANNED" in t or "未运行" in t:
        return C_PLAN
    return None

def add_table(doc, tbl_lines):
    rows = []
    for tl in tbl_lines:
        if re.match(r"^\|[\s:\-|]+\|$", tl):
            continue
        cells = [c.strip().replace("\\|", "|")
                 for c in re.split(r"(?<!\\)\|", tl.strip("|"))]
        rows.append(cells)
    if not rows:
        return
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    tbl = doc.add_table(rows=len(rows), cols=ncol)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(val)
            if ri == 0:
                set_cn(run, size=9, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
                shade_cell(cell, "0B3D91")
            else:
                col = status_color(val)
                set_cn(run, size=9, bold=(col is not None), color=col)
    doc.add_paragraph()

def add_image(doc, line, cover_images=None):
    m = re.match(r"!\[(.+?)\]\((.+?)\)", line.strip())
    if not m:
        return
    cap, rel = m.group(1), m.group(2)
    path = os.path.normpath(os.path.join(PKG, "EDITABLE", rel))
    if not os.path.exists(path):
        doc.add_paragraph(f"[缺失图片: {rel}]")
        return
    if cover_images is not None:
        cover_images.append(path)
        return
    is_fig = "FIGURES" in path.replace("\\", "/")
    doc.add_picture(path, width=Inches(9.4 if is_fig else 4.6))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(cap)
    set_cn(run, size=8, color=GRAY)
    p.paragraph_format.space_after = Pt(10)

def add_toc_field(doc):
    p = doc.add_paragraph()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), 'TOC \\o "1-2" \\h \\z \\u')
    run = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = "右键 → 更新域 以生成目录"
    run.append(t)
    fld.append(run)
    p._p.append(fld)

def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)
    run = p.add_run("  ·  Space Embodied Robot Onboarding V1.0")
    set_cn(run, size=8, color=GRAY)

def strip_md(t):
    return re.sub(r"\*\*(.+?)\*\*", r"\1", t).replace("`", "")

def main():
    with open(MD, encoding="utf-8") as f:
        lines = f.read().splitlines()

    doc = Document()
    # 正文默认字体
    stn = doc.styles["Normal"]
    stn.font.name = "Calibri"
    stn.font.size = Pt(10)
    stn.element.rPr.rFonts.set(qn("w:eastAsia"), CN_FONT)
    # A4 横版
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = Cm(29.7), Cm(21.0)
    sec.left_margin = sec.right_margin = Cm(1.5)
    sec.top_margin, sec.bottom_margin = Cm(1.6), Cm(1.4)
    add_page_number_footer(sec)

    i = 0
    in_cover = False
    cover_imgs = []
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip() or ln.startswith("% "):
            i += 1
            continue
        if ln.strip() == "<!-- PAGE -->":
            if in_cover:
                # 封面图片横排
                if cover_imgs:
                    tbl = doc.add_table(rows=1, cols=len(cover_imgs))
                    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
                    for ci, path in enumerate(cover_imgs):
                        cell = tbl.cell(0, ci)
                        p = cell.paragraphs[0]
                        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        p.add_run().add_picture(path, width=Inches(3.0))
                doc.add_page_break()
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run("目  录")
                set_cn(run, size=18, bold=True, color=NAVY)
                add_toc_field(doc)
                doc.add_page_break()
                in_cover = False
            else:
                doc.add_page_break()
            i += 1
            continue
        if ln.startswith("# Cover"):
            in_cover = True
            doc.add_paragraph()
            i += 1
            continue
        if ln.startswith("!["):
            add_image(doc, ln, cover_images=cover_imgs if in_cover else None)
            i += 1
            continue
        if ln.startswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            add_table(doc, tbl_lines)
            continue
        if ln.startswith("> "):
            add_banner(doc, strip_md(ln[2:].strip()))
            i += 1
            continue
        if ln.startswith("### "):
            h = doc.add_heading(level=3)
            set_cn(h.add_run(strip_md(ln[4:])), size=11, bold=True,
                   color=NAVY if not in_cover else GRAY)
        elif ln.startswith("## "):
            h = doc.add_heading(level=2)
            set_cn(h.add_run(strip_md(ln[3:])), size=14, bold=True, color=NAVY)
        elif ln.startswith("# "):
            txt = ln[2:]
            if txt == "Space Embodied Robot":
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                set_cn(p.add_run(txt), size=30, bold=True, color=NAVY)
            else:
                h = doc.add_heading(level=1)
                set_cn(h.add_run(strip_md(txt)), size=18, bold=True, color=NAVY)
        elif ln.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            set_cn(p.add_run(strip_md(ln[2:])), size=10)
        elif re.match(r"^\d+\.\s", ln):
            p = doc.add_paragraph(style="List Number")
            set_cn(p.add_run(strip_md(re.sub(r"^\d+\.\s", "", ln))), size=10)
        else:
            p = doc.add_paragraph()
            if in_cover:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_cn(p.add_run(strip_md(ln.strip())), size=10 if not in_cover else 11,
                   color=None if not in_cover else GRAY)
        i += 1

    doc.save(OUT)
    size = os.path.getsize(OUT)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"\n## build_docx {datetime.datetime.now().isoformat(timespec='seconds')}\n")
        f.write(f"- output: {OUT}\n- bytes: {size}\n")
    print("DOCX written:", OUT, size, "bytes")

if __name__ == "__main__":
    main()
