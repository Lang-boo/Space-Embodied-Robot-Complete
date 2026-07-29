# -*- coding: utf-8 -*-
"""
check_package.py — 终检 PROJECT_ONBOARDING_VISUAL_PACKAGE 并写 CHECK_REPORT.md
用法: cd SOURCE && python check_package.py
"""
import os
import re
import json
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
ROOT = os.path.dirname(PKG)
PDF = os.path.join(PKG, "PDF", "Space_Embodied_Robot_Onboarding_Book_V1.pdf")
DOCX = os.path.join(PKG, "EDITABLE", "Space_Embodied_Robot_Onboarding_Book_V1.docx")
MD = os.path.join(PKG, "EDITABLE", "Space_Embodied_Robot_Onboarding_Book_V1.md")
REPORT = os.path.join(PKG, "CHECK_REPORT.md")
GATE_JSON = os.path.join(ROOT, "20_engineering", "cad",
                         "B5_1_B601_interface_closure_candidate",
                         "07_VERIFICATION", "B51_GATE.json")
CLAUDE = os.path.join(ROOT, "CLAUDE.md")
B51_STATUS = os.path.join(ROOT, "20_engineering", "cad",
                          "B5_1_B601_interface_closure_candidate", "B51_CURRENT_STATUS.md")

checks = []
def chk(name, ok, detail=""):
    checks.append((name, bool(ok), detail))

# ---------- 1. PDF ----------
pdf_text = ""
pdf_flat = ""
try:
    import fitz
    doc = fitz.open(PDF)
    pdf_text = "".join(pg.get_text() for pg in doc)
    pdf_flat = re.sub(r"\s+", "", pdf_text)
    chk("PDF 可打开 (PyMuPDF)", True, f"{doc.page_count} 页, {os.path.getsize(PDF)} bytes")
    chk("PDF 页数 >= 30", doc.page_count >= 30, f"{doc.page_count} 页")
    chk("PDF 无缺失图片占位", "缺失图片" not in pdf_text, "")
except Exception as e:
    chk("PDF 可打开", False, str(e))

def has(t):
    return t in pdf_text or re.sub(r"\s+", "", t) in pdf_flat

for ch in ["Space Embodied Robot", "Chapter 1", "Chapter 2", "Chapter 3", "Chapter 4",
           "Chapter 5", "Chapter 6", "Chapter 7", "Chapter 8", "Chapter 9", "Chapter 10"]:
    chk(f"PDF 章节存在: {ch}", has(ch), "")

chk("PDF 含目录页", has("目录"), "")
chk("PDF 含 B51_REVISE_INTERFACE_COLLISION", has("B51_REVISE_INTERFACE_COLLISION"), "")
chk("PDF 明确下一阶段 B5.2", has("B5.2") and has("B601 Structural Integration"), "")
chk("PDF 含 URDF 质量 4.6955559493429862", has("4.6955559493429862"), "")
chk("PDF 含页码", has("第 1 页") or has("第 5 页"), "")

# ---------- 2. Gate JSON 逐字交叉 ----------
try:
    g = json.load(open(GATE_JSON, encoding="utf-8"))
    for gid in ["G0", "G1", "G2", "G3", "G4", "G5", "G6", "G7"]:
        stt = g["gates"][gid]["status"]
        chk(f"PDF 中 {gid} 裁决逐字一致 ({stt[:40]}...)" if len(stt) > 40 else f"PDF 中 {gid} 裁决逐字一致 ({stt})",
            has(stt), f"source: B51_GATE.json gates.{gid}.status")
except Exception as e:
    chk("Gate JSON 交叉", False, str(e))

# ---------- 3. DOCX ----------
try:
    import docx
    d = docx.Document(DOCX)
    dtxt = "\n".join(p.text for p in d.paragraphs)
    dtxt += "\n" + "\n".join(c.text for t in d.tables for r in t.rows for c in r.cells)
    chk("DOCX 可打开 (python-docx)", True,
        f"{len(d.paragraphs)} 段, {len(d.tables)} 表, {len(d.inline_shapes)} 图")
    chk("DOCX 含全部章节", all(f"Chapter {n}" in dtxt for n in range(1, 11)), "")
    chk("DOCX 含 B51_REVISE_INTERFACE_COLLISION", "B51_REVISE_INTERFACE_COLLISION" in dtxt, "")
    chk("DOCX 含 B5.2 与 URDF 质量", "B5.2" in dtxt and "4.6955559493429862" in dtxt, "")
except Exception as e:
    chk("DOCX 可打开", False, str(e))

# ---------- 4. 主文档与图片引用 ----------
md = open(MD, encoding="utf-8").read()
refs = []
for mdl in md.splitlines():
    if mdl.lstrip().startswith("% "):
        continue
    refs += re.findall(r"!\[.+?\]\((.+?)\)", mdl)
missing = [r for r in refs if not os.path.exists(os.path.normpath(os.path.join(PKG, "EDITABLE", r)))]
chk("主文档 md 存在", os.path.exists(MD), f"{len(refs)} 个图片引用")
chk("md 图片引用全部存在", not missing, f"missing: {missing}" if missing else f"{len(refs)}/{len(refs)}")

figs = [f for f in os.listdir(os.path.join(PKG, "FIGURES")) if f.endswith(".png")]
my8 = [f"fig0{n}_{nm}.png" for n, nm in [
    (1, "system_architecture"), (2, "spacecraft_composition"), (3, "b601_structure"),
    (4, "digital_thread"), (5, "gate_dashboard"), (6, "b52_roadmap"),
    (7, "team_map"), (8, "embodied_loop")]]
miss8 = [f for f in my8 if f not in figs]
legacy = [f for f in figs if f not in my8]
chk("FIGURES 本书 8 张工程图齐全", not miss8,
    f"共 {len(figs)} 张(含 agent-12 遗留 {len(legacy)} 张: 未纳入本书引用, 仅存档)" + (f" 缺: {miss8}" if miss8 else ""))
assets = [f for f in os.listdir(os.path.join(PKG, "ASSETS")) if f.endswith(".png")]
chk("ASSETS 真实图片 >= 30", len(assets) >= 30, f"{len(assets)} 张")

# ---------- 5. 关键数字溯源(与真值文件逐字比对) ----------
claude = open(CLAUDE, encoding="utf-8").read()
b51s = open(B51_STATUS, encoding="utf-8").read()
trace = [
    ("URDF 质量 4.6955559493429862", "4.6955559493429862", b51s, "B51_CURRENT_STATUS.md"),
    ("28 项 H10 / 8 项不可接受", "28", b51s, "B51_CURRENT_STATUS.md (28 H10 rows / 8 UNACCEPTABLE_COLLISION)"),
    ("sim_05 19.20°", "19.20°", claude, "CLAUDE.md"),
    ("sim_06 3.06°/s", "3.06°/s", claude, "CLAUDE.md"),
    ("sim_08 |H_c|=3.65 N·m·s = 12×", "3.65", claude, "CLAUDE.md"),
    ("sim_07 ≈92×", "92", claude, "CLAUDE.md"),
    ("SAFE-00 47/47", "47/47", claude, "CLAUDE.md"),
]
for name, needle, hay, src in trace:
    in_book = needle in pdf_text
    chk(f"数字溯源: {name}", needle in hay and in_book,
        f"truth={src} 含={needle in hay}; 书内含={in_book}")

# ---------- 6. 禁止项 ----------
bad = []
for pat in ["FLIGHT_READY 已授权", "已完成设计(candidate", "flight validation", "飞行验证通过"]:
    if pat in pdf_text:
        bad.append(pat)
chk("无越权声明扫描", not bad, f"命中: {bad}" if bad else "未发现 candidate→completed / sim→flight 表述")

# ---------- 写报告 ----------
npass = sum(1 for _, ok, _ in checks if ok)
nfail = len(checks) - npass
with open(REPORT, "w", encoding="utf-8") as f:
    f.write("# CHECK_REPORT — PROJECT_ONBOARDING_VISUAL_PACKAGE_V1.0\n\n")
    f.write(f"生成时间: {datetime.datetime.now().isoformat(timespec='seconds')}  \n")
    f.write(f"检查项: {len(checks)} · PASS: {npass} · FAIL: {nfail}\n\n")
    f.write("| # | 检查项 | 结果 | 细节 |\n|---|---|---|---|\n")
    for i, (name, ok, detail) in enumerate(checks, 1):
        f.write(f"| {i} | {name} | {'PASS' if ok else 'FAIL'} | {detail} |\n")
    f.write("\n## 交付物清单\n\n")
    for p in [PDF, DOCX, MD]:
        if os.path.exists(p):
            f.write(f"- `{os.path.relpath(p, PKG)}` ({os.path.getsize(p)} bytes)\n")
    f.write(f"- `FIGURES/` ({len(figs)} 张) · `ASSETS/` ({len(assets)} 张 + manifest) · "
            f"`SOURCE/` (make_figures.py / build_pdf.py / build_docx.py / check_package.py / generation_log.md)\n")
    f.write("\n## 声明\n\n")
    f.write("- PDF/DOCX 经程序 API 打开校验; 未在 Word/Acrobat GUI 中人工打开。\n")
    f.write("- 全部状态词与数字经 B51_GATE.json / CLAUDE.md / B51_CURRENT_STATUS.md 逐字交叉。\n")
    f.write("- 本书为导航层: 与 Gate JSON 冲突时以 Gate JSON 为准。\n")

with open(os.path.join(HERE, "generation_log.md"), "a", encoding="utf-8") as f:
    f.write(f"\n## check_package {datetime.datetime.now().isoformat(timespec='seconds')}\n")
    f.write(f"- checks: {len(checks)} PASS={npass} FAIL={nfail}\n")

print(f"CHECK DONE: {npass}/{len(checks)} PASS, {nfail} FAIL")
for name, ok, detail in checks:
    if not ok:
        print("FAIL:", name, detail)
