# -*- coding: utf-8 -*-
"""
build_pdf.py — 用 reportlab platypus 从主文档 md 生成 A4 横版技术手册 PDF。
用法: cd SOURCE && python build_pdf.py
输入: ../EDITABLE/Space_Embodied_Robot_Onboarding_Book_V1.md
输出: ../PDF/Space_Embodied_Robot_Onboarding_Book_V1.pdf
"""
import os
import re
import html
import datetime
from PIL import Image as PILImage

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
                                Image, PageBreak, Table, TableStyle, NextPageTemplate)
from reportlab.platypus.tableofcontents import TableOfContents

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
MD = os.path.join(PKG, "EDITABLE", "Space_Embodied_Robot_Onboarding_Book_V1.md")
OUT = os.path.join(PKG, "PDF", "Space_Embodied_Robot_Onboarding_Book_V1.pdf")
LOG = os.path.join(HERE, "generation_log.md")

NAVY = colors.HexColor("#0B3D91")
INK = colors.HexColor("#1a1a2e")
GRAY = colors.HexColor("#666666")
C_PASS = colors.HexColor("#2E7D32")
C_HOLD = colors.HexColor("#B07d00")
C_FAIL = colors.HexColor("#C62828")
C_PLAN = colors.HexColor("#616161")

PAGE_W, PAGE_H = landscape(A4)          # 842 x 595
MARGIN = 40
CONTENT_W = PAGE_W - 2 * MARGIN

# ---------------- 字体 ----------------
def register_fonts():
    normal = r"C:/Windows/Fonts/msyh.ttc"
    bold = r"C:/Windows/Fonts/msyhbd.ttc"
    if not os.path.exists(normal):
        normal = r"C:/Windows/Fonts/simhei.ttf"
        bold = normal
    pdfmetrics.registerFont(TTFont("CN", normal, subfontIndex=0))
    try:
        pdfmetrics.registerFont(TTFont("CNB", bold, subfontIndex=0))
    except Exception:
        pdfmetrics.registerFont(TTFont("CNB", normal, subfontIndex=0))
    registerFontFamily("CN", normal="CN", bold="CNB", italic="CN", boldItalic="CNB")

register_fonts()

# ---------------- 样式 ----------------
def st(name, **kw):
    base = dict(fontName="CN", fontSize=9.5, leading=14, textColor=INK)
    base.update(kw)
    return ParagraphStyle(name, **base)

S = {
    "cover_title": st("cover_title", fontName="CNB", fontSize=34, leading=42,
                      textColor=NAVY, alignment=TA_CENTER),
    "cover_sub": st("cover_sub", fontName="CNB", fontSize=17, leading=24,
                    textColor=INK, alignment=TA_CENTER),
    "cover_sub2": st("cover_sub2", fontSize=11.5, leading=17, textColor=GRAY,
                     alignment=TA_CENTER),
    "h1": st("h1", fontName="CNB", fontSize=19, leading=25, textColor=NAVY,
             spaceBefore=2, spaceAfter=8),
    "h2": st("h2", fontName="CNB", fontSize=12.5, leading=17, textColor=NAVY,
             spaceBefore=8, spaceAfter=4),
    "h3": st("h3", fontName="CNB", fontSize=10.5, leading=15, textColor=INK,
             spaceBefore=6, spaceAfter=3),
    "body": st("body", spaceAfter=3),
    "bullet": st("bullet", leftIndent=14, spaceAfter=2.5),
    "caption": st("caption", fontSize=8, leading=11, textColor=GRAY, alignment=TA_CENTER,
                  spaceBefore=2, spaceAfter=8),
    "toc1": st("toc1", fontName="CNB", fontSize=11, leading=18, textColor=INK),
    "toc2": st("toc2", fontSize=9.5, leading=15, textColor=GRAY, leftIndent=16),
    "cell": st("cell", fontSize=8.3, leading=11.5),
    "cellhd": st("cellhd", fontName="CNB", fontSize=8.6, leading=11.5,
                 textColor=colors.white),
    "banner": st("banner", fontName="CNB", fontSize=10.5, leading=15,
                 textColor=colors.white),
}

def esc(t):
    return html.escape(t, quote=False)

def inline(t):
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"`(.+?)`", r'<font face="Courier" size="8.5">\1</font>', t)
    return t

def banner_color(text):
    if "FAIL" in text or "REVISE" in text or "禁止" in text:
        return C_FAIL
    if "HOLD" in text or "PROVISIONAL" in text or "PENDING" in text or "FUTURE" in text:
        return C_HOLD
    return NAVY

def cell_para(text, header=False):
    style = S["cellhd"] if header else S["cell"]
    col = None
    if not header:
        t = text.strip()
        if t == "PASS" or t.startswith("accepted") or t.startswith("frozen") or t == "绿":
            col = C_PASS
        elif "FAIL" in t or t == "红":
            col = C_FAIL
        elif "HOLD" in t or "CONTRACT" in t or "PROVISIONAL" in t or t == "橙" or "PENDING" in t:
            col = C_HOLD
        elif "PLANNED" in t or "未运行" in t:
            col = C_PLAN
    if col is not None:
        style = ParagraphStyle("tmp", parent=style, textColor=col, fontName="CNB")
    return Paragraph(inline(text), style)

def md_image(line):
    m = re.match(r"!\[(.+?)\]\((.+?)\)", line.strip())
    if not m:
        return None
    cap, rel = m.group(1), m.group(2)
    path = os.path.normpath(os.path.join(PKG, "EDITABLE", rel))
    if not os.path.exists(path):
        return [Paragraph(f"[缺失图片: {rel}]", S["caption"])]
    with PILImage.open(path) as im:
        w0, h0 = im.size
    target_w = 620 if "FIGURES" in path.replace("\\", "/") else 330
    w = min(target_w, CONTENT_W)
    h = w * h0 / w0
    return [Image(path, width=w, height=h), Paragraph(inline(cap), S["caption"])]

# ---------------- 文档模板 ----------------
class BookDoc(BaseDocTemplate):
    def afterFlowable(self, fl):
        if isinstance(fl, Paragraph):
            stn = fl.style.name
            if stn == "h1":
                self.notify("TOCEntry", (0, fl.getPlainText(), self.page))
            elif stn == "h2":
                self.notify("TOCEntry", (1, fl.getPlainText(), self.page))

def on_cover(canv, doc):
    canv.saveState()
    canv.setFillColor(NAVY)
    canv.rect(0, PAGE_H - 14, PAGE_W, 14, stroke=0, fill=1)
    canv.rect(0, 0, PAGE_W, 14, stroke=0, fill=1)
    canv.restoreState()

def on_page(canv, doc):
    canv.saveState()
    canv.setFont("CN", 8)
    canv.setFillColor(GRAY)
    canv.drawString(MARGIN, PAGE_H - 26,
                    "Space Embodied Robot — Technical Onboarding Package V1.0")
    canv.drawRightString(PAGE_W - MARGIN, PAGE_H - 26, "状态以机器 Gate JSON 为准")
    canv.setStrokeColor(NAVY)
    canv.setLineWidth(0.8)
    canv.line(MARGIN, PAGE_H - 30, PAGE_W - MARGIN, PAGE_H - 30)
    canv.line(MARGIN, 28, PAGE_W - MARGIN, 28)
    canv.drawCentredString(PAGE_W / 2, 16, f"第 {doc.page} 页")
    canv.restoreState()

# ---------------- 解析主文档 ----------------
def build_story(md_path):
    story = []
    with open(md_path, encoding="utf-8") as f:
        lines = f.read().splitlines()

    i = 0
    cover_images = []
    in_cover = False
    cover_done = False
    toc = TableOfContents()
    toc.levelStyles = [S["toc1"], S["toc2"]]

    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip() or ln.startswith("% "):
            i += 1
            continue
        if ln.strip() == "<!-- PAGE -->":
            if in_cover:
                # 封面收尾: 三图横排, 切模板, 目录页
                if cover_images:
                    story.append(Spacer(1, 14))
                    row = Table([cover_images],
                                colWidths=[CONTENT_W / len(cover_images)] * len(cover_images))
                    row.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                             ("ALIGN", (0, 0), (-1, -1), "CENTER")]))
                    story.append(row)
                story.append(NextPageTemplate("Norm"))
                story.append(PageBreak())
                story.append(Paragraph("目  录", ParagraphStyle(
                    "toctitle", parent=S["h1"], alignment=TA_CENTER, spaceAfter=14)))
                story.append(toc)
                story.append(PageBreak())
                in_cover = False
                cover_done = True
            else:
                story.append(PageBreak())
            i += 1
            continue
        if ln.startswith("# Cover"):
            in_cover = True
            story.append(Spacer(1, 36))
            i += 1
            continue
        if ln.startswith("!["):
            if in_cover:
                flows = md_image(ln)
                if flows and isinstance(flows[0], Image):
                    cover_images.append(flows[0])
            else:
                story.extend(md_image(ln))
            i += 1
            continue
        if ln.startswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            rows = []
            for tl in tbl_lines:
                if re.match(r"^\|[\s:\-|]+\|$", tl):
                    continue
                cells = [c.strip().replace("\\|", "|")
                         for c in re.split(r"(?<!\\)\|", tl.strip("|"))]
                rows.append([cell_para(c, header=(len(rows) == 0)) for c in cells])
            if rows:
                ncol = max(len(r) for r in rows)
                rows = [r + [cell_para("")] * (ncol - len(r)) for r in rows]
                tbl = Table(rows, colWidths=[CONTENT_W / ncol] * ncol, repeatRows=1)
                tbl.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#9fb0cc")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white,
                                                         colors.HexColor("#f2f6fc")]),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ]))
                story.append(tbl)
                story.append(Spacer(1, 6))
            continue
        if ln.startswith("> "):
            text = ln[2:].strip()
            col = banner_color(text)
            p = Paragraph(inline(text), S["banner"])
            t = Table([[p]], colWidths=[CONTENT_W])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), col),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ]))
            story.append(t)
            story.append(Spacer(1, 8))
            i += 1
            continue
        if ln.startswith("### "):
            txt = ln[4:]
            story.append(Paragraph(inline(txt), S["cover_sub2"] if in_cover else S["h3"]))
        elif ln.startswith("## "):
            txt = ln[3:]
            story.append(Paragraph(inline(txt), S["cover_sub"] if in_cover else S["h2"]))
        elif ln.startswith("# "):
            txt = ln[2:]
            if txt == "Space Embodied Robot":
                story.append(Paragraph(inline(txt), S["cover_title"]))
            else:
                story.append(Paragraph(inline(txt), S["h1"]))
                story.append(Table([[""]], colWidths=[CONTENT_W], rowHeights=[1.6],
                                   style=TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY)])))
                story.append(Spacer(1, 6))
        elif re.match(r"^\d+\.\s", ln):
            story.append(Paragraph(inline(ln), S["bullet"]))
        elif ln.startswith("- "):
            story.append(Paragraph("• " + inline(ln[2:]), S["bullet"]))
        else:
            story.append(Paragraph(inline(ln.strip()),
                                   S["cover_sub2"] if in_cover else S["body"]))
        i += 1

    return story, cover_done

def main():
    story, cover_done = build_story(MD)
    if not cover_done:
        raise RuntimeError("封面块未正确闭合(缺少 <!-- PAGE -->)")
    doc = BookDoc(OUT, pagesize=landscape(A4),
                  leftMargin=MARGIN, rightMargin=MARGIN, topMargin=44, bottomMargin=38,
                  title="Space Embodied Robot Technical Onboarding Book V1.0",
                  author="Project Technical Lead")
    frame_cover = Frame(MARGIN, 20, CONTENT_W, PAGE_H - 40, id="cover")
    frame_norm = Frame(MARGIN, 38, CONTENT_W, PAGE_H - 82, id="norm")
    doc.addPageTemplates([PageTemplate(id="Cover", frames=[frame_cover], onPage=on_cover),
                          PageTemplate(id="Norm", frames=[frame_norm], onPage=on_page)])
    doc.multiBuild(story)
    size = os.path.getsize(OUT)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"\n## build_pdf {datetime.datetime.now().isoformat(timespec='seconds')}\n")
        f.write(f"- output: {OUT}\n- bytes: {size}\n")
    print("PDF written:", OUT, size, "bytes")

if __name__ == "__main__":
    main()
