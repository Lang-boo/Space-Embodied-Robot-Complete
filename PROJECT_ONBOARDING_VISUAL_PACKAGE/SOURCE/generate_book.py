from __future__ import annotations

import hashlib
import html
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image as PILImage
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.fonts import addMapping
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    Image,
    KeepTogether,
    LongTable,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents


ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "PROJECT_ONBOARDING_VISUAL_PACKAGE"
PDF_DIR = PACKAGE / "PDF"
EDITABLE = PACKAGE / "EDITABLE"
ASSETS = PACKAGE / "ASSETS"
FIGURES = PACKAGE / "FIGURES"
SOURCE = PACKAGE / "SOURCE"

PDF_PATH = PDF_DIR / "Space_Embodied_Robot_Onboarding_Book_V1.pdf"
DOCX_PATH = EDITABLE / "Space_Embodied_Robot_Onboarding_Book_V1.docx"
MD_PATH = EDITABLE / "Space_Embodied_Robot_Onboarding_Book_V1.md"
LOG_PATH = PACKAGE / "GENERATION_LOG.md"
INPUTS_PATH = SOURCE / "SOURCE_REGISTER.md"

TITLE = "Space Embodied Robot"
CN_TITLE = "自由漂浮空间服务航天器具身智能机械臂系统"
SUBTITLE = "Technical Onboarding Package · 项目研究思路与现状盘点"
VERSION = "V1.0 · 2026-07-29"

NAVY_HEX = "0D2A4A"
BLUE_HEX = "245783"
TEAL_HEX = "168F75"
RED_HEX = "C1271A"
AMBER_HEX = "DE7C00"
SLATE_HEX = "5E6C84"
LIGHT_HEX = "F4F7FA"
PALE_BLUE_HEX = "EAF2F8"
PALE_RED_HEX = "FDECEC"
PALE_AMBER_HEX = "FFF4E5"
PALE_GREEN_HEX = "E9F6F0"

NAVY = colors.HexColor("#" + NAVY_HEX)
BLUE = colors.HexColor("#" + BLUE_HEX)
TEAL = colors.HexColor("#" + TEAL_HEX)
RED = colors.HexColor("#" + RED_HEX)
AMBER = colors.HexColor("#" + AMBER_HEX)
SLATE = colors.HexColor("#" + SLATE_HEX)
LIGHT = colors.HexColor("#" + LIGHT_HEX)
PALE_BLUE = colors.HexColor("#" + PALE_BLUE_HEX)
PALE_RED = colors.HexColor("#" + PALE_RED_HEX)
PALE_AMBER = colors.HexColor("#" + PALE_AMBER_HEX)
PALE_GREEN = colors.HexColor("#" + PALE_GREEN_HEX)

FONT_REGULAR = "C:/Windows/Fonts/msyh.ttc"
FONT_BOLD = "C:/Windows/Fonts/msyhbd.ttc"

ONBOARDING = ROOT / "PROJECT_ONBOARDING_PACKAGE"
B51_GATE_PATH = (
    ROOT
    / "20_engineering"
    / "cad"
    / "B5_1_B601_interface_closure_candidate"
    / "07_VERIFICATION"
    / "B51_GATE.json"
)
B51R1_GATE_PATH = (
    ROOT
    / "20_engineering"
    / "cad"
    / "B5_1R1_B601_interface_collision_and_articulation_rework_candidate"
    / "07_VERIFICATION"
    / "B51R1_GATE.json"
)
PHASE1_ROOT = (
    ROOT
    / "20_engineering"
    / "cad"
    / "B5_1R1_B601_interface_native_rework_candidate"
)
PHASE1_AUTH_PATH = ROOT / "B51R1_PHASE1_START_PACKAGE" / "B51R1_PHASE1_AUTHORIZATION.yaml"
PHASE1_BASELINE_LOCK_PATH = PHASE1_ROOT / "07_VERIFICATION" / "B51R1_PHASE1_BASELINE_LOCK.json"
PHASE1_RECHECK_PATH = PHASE1_ROOT / "07_VERIFICATION" / "B51R1_PHASE1_POST_MEASUREMENT_BASELINE_RECHECK.json"
PHASE1_TRADE_PATH = PHASE1_ROOT / "03_CAD" / "30_INTERFACE_ADAPTER" / "B51R1_INTERFACE_TRADE_DECISION.json"
PHASE1_H10_PATH = PHASE1_ROOT / "05_H10" / "B51R1_H10_PHASE1_STATUS.json"
PHASE1_T005_PATH = PHASE1_ROOT / "06_T005" / "B51R1_T005_EXECUTION_READINESS.json"
TRUTH_INDEX_PATH = ONBOARDING / "PROJECT_TRUTH_INDEX.json"


FIGURE_CAPTIONS = {
    "Figure_01_System_Overview.png": "图 1 · 项目研究主线：从非合作目标的捕获后残余运动，推导到受物理 Gate 约束的预见式具身抓取。",
    "Figure_02_Spacecraft_Composition.png": "图 2 · 12U-class 服务星组成与当前机械边界。工程装配图来自项目真实资产，不代表 CDS/deployer 或飞行鉴定。",
    "Figure_03_B601_Structure_States.png": "图 3 · B601 的 vendor q0、STOW、展开与安装参考状态。静态视图不构成原生连续运动证据。",
    "Figure_04_Digital_Thread.png": "图 4 · CAD→STEP→URDF→MuJoCo→Isaac→Agent 数字线程及 L0/L1/L2 权威分层。",
    "Figure_05_Gate_Status.png": "图 5 · B5.1 G0–G7 机器 Gate 状态。G2 是当前控制性失败，其他 HOLD 不覆盖该 FAIL。",
    "Figure_06_B52_Roadmap.png": "图 6 · B5.2 / B5.1R1 Phase 1 闭环路线：接口、原生运动、收拢约束与数字线程。",
    "Figure_07_Team_Roles.png": "图 7 · 角色 A–D 的责任边界、冻结接口与第一周复现任务。",
    "Figure_08_Future_Embodied_Loop.png": "图 8 · Future Work：感知—候选生成—Physics Tool—SAFE—执行—证据回写闭环。",
    "Figure_09_Problem_Map.png": "图 9 · 当前问题图谱：H10（接口几何）、G3（原生运动）与 H9（人工架构决策）共同阻塞。",
    "Figure_10_Research_Evidence_Snapshot.png": "图 10 · 研究证据快照：动力学证据脊柱已建立，但 PROVISIONAL、LIMITED 与 REPEAT 必须同屏保留。",
}


GATE_INTERPRETATION = {
    "G0": "基线封存与源哈希保持；仅排除基线污染。",
    "G1": "H9 / Mode A–B 仍需人工决策；未绑定 launcher/deployer ICD。",
    "G2": "28/28 H10 open；8 项 UNACCEPTABLE_COLLISION；必须重做接口几何。",
    "G3": "无 accepted 完整 6R+1F+2P 原生运动；2P、零位与限位 mate 缺失。",
    "G4": "收拢支承、释放与载荷路径仅合同级；物理鉴定未闭合。",
    "G5": "受 G2/G3/G4 阻塞，连续间隙尚未运行。",
    "G6": "单元载荷、模态、屈曲与连接刚度证据尚未运行。",
    "G7": "accepted URDF 质量保持，但 CAD↔URDF 全拓扑与交付线程未闭合。",
}


RESEARCH_ROWS = [
    ["sim_05", "FROZEN / VERIFIED", "19.20°；动量守恒 7.3e-17", "自由漂浮臂—基座耦合数值锚点"],
    ["sim_06", "FROZEN / VERIFIED", "3°/s → 捕获后 3.06°/s", "捕获 ≠ 消旋"],
    ["sim_07", "FROZEN / LIMITED", "点捕获 vs 刚性锁定 ≈92×", "组件级；模态参数含占位"],
    ["sim_08", "FROZEN / LIMITED", "|Hc|=3.65 N·m·s = 12×轮组容量", "150 kg 碎片消旋需推力器"],
    ["sim_10", "SIM10_GATES_PASS", "9000 点 fail-closed 可行域", "刚体/资源假设；FLEX=UNKNOWN"],
    ["sim_11 v1.1", "SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS", "Tc=20 ms nominal", "帆板与接触参数含 PROVISIONAL"],
    ["sim_12 Phase 1", "SIM12_PHASE1_GATES_PASS", "16 例策略证明集", "仅 Phase 1；FLEX 未入判据"],
    ["SAFE-00", "47/47 PASS · PENDING_REVIEW", "next_stage_authorized=false", "PASS 不等于执行授权"],
    ["CTRL-02", "PASS_WITH_PROVISIONAL_SCOPE", "7/16 仅 R5 provisional 稳定", "执行器动力学未评估"],
    ["Wave1", "WAVE1_REPEAT", "有效负结果", "不得写成控制闭环 PASS"],
]


SPACECRAFT_ROWS = [
    ["构型", "12U-class 内部工程样机", "HOLD / UNSOURCED_BLOCKED", "未绑定外部 CDS/deployer 规范"],
    ["V2.2 原生 CAD", "冻结工程基线与对照证据", "FROZEN / LIMITED", "装配打开/渲染不等于接口闭合"],
    ["太阳翼收拢", "238.3 mm > 226.3 mm；root 下界 302.3 mm > 226.3 mm", "FAIL / HOLD", "必须保留超宽负结果"],
    ["质量/惯量", "B601 accepted URDF 质量 4.6955559493429862 kg", "PASS authority", "整星物理 BOM、载荷与材料仍 PLACEHOLDER/TBD"],
    ["机械臂集成", "B5.1 G2 几何冲突 + G3/G4 HOLD", "BLOCKED", "当前最大工程阻塞面"],
    ["飞行/制造声明", "无", "NOT AUTHORIZED", "NOT_COMPLETE / NOT_FLIGHT_READY / NOT_MANUFACTURING_READY"],
]


PROBLEM_ROWS = [
    ["H10 · 接口证据账本", "H10_OPEN_0_OF_28", "28 unresolved；8 unacceptable collision", "逐行 exact-BREP before/after 闭包"],
    ["G3 · 原生运动", "HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LIMIT_MATES_MISSING", "无原生 6R+1F+2P accepted 装配；T005 未运行", "建成可复位原生关节并完成 T005-A/B/C"],
    ["H9 · 架构决策", "HUMAN_DECISION_REQUIRED", "Mode A / Mode B 均须保留", "独立签署决策或显式双分支继续"],
    ["G4 · 收拢约束", "HOLD_PHYSICAL_RESTRAINT_AND_RELEASE_INTERFACE", "G07/G08/HDRM、载荷与释放互锁未鉴定", "冻结唯一 DOF 分配与物理接口"],
]


ROLE_ROWS = [
    ["A · 机械结构", "B5.1R1 isolated candidate", "接口、原生关节、收拢/释放、H10", "不得改 V2.2、accepted URDF、vendor STEP"],
    ["B · 机器人仿真", "accepted URDF → 仿真投影", "复现 sim_05，维护坐标/拓扑一致性", "不得用视觉 CAD 质量覆盖动力学"],
    ["C · 动力学/安全", "sim_10/11/12 + SAFE", "可行域、接触带宽、策略与安全门", "保留 PROVISIONAL / REPEAT / UNKNOWN"],
    ["D · 具身智能", "Future Work / PLANNED", "状态信封、候选接口、Physics Tool 合同", "HAG-A 前不得训练、采数或宣称已实现"],
]


RULE_ROWS = [
    ["1", "禁止修改 accepted URDF", "4.6955559493429862 kg、6R+1F+2P 是动力学权威；改动会使下游证据失效。"],
    ["2", "禁止修改冻结 V2.2 CAD 基线", "它是 B5.1 28 行 H10 与 B5.1R1 before/after 的对照源。"],
    ["3", "禁止把 candidate 称为完成设计", "路径含 _candidate 的资产在自身 Gate 通过前都是 provisional geometry。"],
    ["4", "禁止把仿真称为飞行验证", "PASS 只在模型/参数卡下成立；SAFE-00 仍 PENDING_REVIEW。"],
    ["5", "禁止用视觉 CAD 质量替代动力学质量", "vendor STEP/CAD 仅几何参考；质量、质心、惯量来自 accepted URDF。"],
    ["6", "禁止删除或淡化 FAIL / HOLD", "负结果、UNKNOWN/TBD、REPEAT 与 claim limit 必须和图表同屏保留。"],
]


TRUTH_ROWS = [
    ["L0", "机器 Gate JSON / accepted URDF", "科学裁决与动力学最高权威"],
    ["L1", "冻结接口合同、B51/B51R1 Gate", "接口、坐标系、授权与裁决"],
    ["L2", "冻结 V2.2/V2.2_NATIVE CAD 证据", "布局/安装/载荷路径设计意图及负结果"],
    ["L3", "vendor STEP 与厂商资料", "视觉几何参考，不给质量/运动/鉴定信用"],
    ["L4", "图示、摘要、导航包", "只做沟通，不得升级 Gate"],
]


def ensure_dirs() -> None:
    for path in (PDF_DIR, EDITABLE, ASSETS, FIGURES, SOURCE):
        path.mkdir(parents=True, exist_ok=True)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest().upper()


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def verify_truth_index() -> tuple[int, int, list[str]]:
    index = load_json(TRUTH_INDEX_PATH)
    rows = index.get("files", [])
    checked = 0
    mismatches: list[str] = []
    for row in rows:
        rel = row.get("file") or row.get("path") or row.get("relative_path")
        expected = (row.get("sha256") or "").upper()
        if not rel:
            continue
        path = ROOT / rel
        checked += 1
        if not path.exists():
            mismatches.append(f"MISSING:{rel}")
        elif expected and sha256(path) != expected:
            mismatches.append(f"HASH:{rel}")
    return checked, len(rows), mismatches


def escape(text: object) -> str:
    return html.escape(str(text), quote=False).replace("\n", "<br/>")


def register_pdf_fonts() -> None:
    pdfmetrics.registerFont(TTFont("MSYH", FONT_REGULAR))
    pdfmetrics.registerFont(TTFont("MSYH-Bold", FONT_BOLD))
    addMapping("MSYH", 0, 0, "MSYH")
    addMapping("MSYH", 1, 0, "MSYH-Bold")


class EngineeringBookDocTemplate(BaseDocTemplate):
    def afterFlowable(self, flowable: Flowable) -> None:
        if isinstance(flowable, Paragraph) and flowable.style.name == "H1":
            text = flowable.getPlainText()
            key = "h1-" + hashlib.md5(text.encode("utf-8")).hexdigest()[:10]
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, level=0, closed=False)
            self.notify("TOCEntry", (0, text, self.page, key))


def pdf_styles() -> dict[str, ParagraphStyle]:
    sample = getSampleStyleSheet()
    styles = {
        "CoverKicker": ParagraphStyle(
            "CoverKicker",
            parent=sample["Normal"],
            fontName="MSYH-Bold",
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#BFEAF0"),
            spaceAfter=4,
        ),
        "CoverTitle": ParagraphStyle(
            "CoverTitle",
            parent=sample["Title"],
            fontName="MSYH-Bold",
            fontSize=29,
            leading=34,
            textColor=colors.white,
            spaceAfter=4,
        ),
        "CoverCN": ParagraphStyle(
            "CoverCN",
            parent=sample["Normal"],
            fontName="MSYH-Bold",
            fontSize=16,
            leading=22,
            textColor=colors.white,
            spaceAfter=4,
        ),
        "CoverSub": ParagraphStyle(
            "CoverSub",
            parent=sample["Normal"],
            fontName="MSYH",
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#C9D8E8"),
        ),
        "TOCTitle": ParagraphStyle(
            "TOCTitle",
            parent=sample["Heading1"],
            fontName="MSYH-Bold",
            fontSize=24,
            leading=30,
            textColor=NAVY,
            spaceAfter=12,
        ),
        "H1": ParagraphStyle(
            "H1",
            parent=sample["Heading1"],
            fontName="MSYH-Bold",
            fontSize=22,
            leading=27,
            textColor=NAVY,
            spaceAfter=8,
            keepWithNext=True,
        ),
        "Deck": ParagraphStyle(
            "Deck",
            parent=sample["Normal"],
            fontName="MSYH",
            fontSize=10,
            leading=15,
            textColor=BLUE,
            borderColor=TEAL,
            borderWidth=0,
            leftIndent=0,
            spaceAfter=9,
        ),
        "H2": ParagraphStyle(
            "H2",
            parent=sample["Heading2"],
            fontName="MSYH-Bold",
            fontSize=14,
            leading=19,
            textColor=BLUE,
            spaceBefore=7,
            spaceAfter=5,
            keepWithNext=True,
        ),
        "Body": ParagraphStyle(
            "Body",
            parent=sample["BodyText"],
            fontName="MSYH",
            fontSize=8.7,
            leading=13.2,
            textColor=colors.HexColor("#1F2937"),
            spaceAfter=5,
            wordWrap="CJK",
        ),
        "Small": ParagraphStyle(
            "Small",
            parent=sample["BodyText"],
            fontName="MSYH",
            fontSize=7.3,
            leading=10.5,
            textColor=SLATE,
            wordWrap="CJK",
        ),
        "Caption": ParagraphStyle(
            "Caption",
            parent=sample["BodyText"],
            fontName="MSYH",
            fontSize=7.2,
            leading=10,
            textColor=SLATE,
            alignment=TA_CENTER,
            spaceBefore=3,
            spaceAfter=6,
            wordWrap="CJK",
        ),
        "Callout": ParagraphStyle(
            "Callout",
            parent=sample["BodyText"],
            fontName="MSYH-Bold",
            fontSize=9.2,
            leading=14,
            textColor=NAVY,
            leftIndent=8,
            rightIndent=8,
            spaceAfter=6,
            wordWrap="CJK",
        ),
        "Table": ParagraphStyle(
            "Table",
            parent=sample["BodyText"],
            fontName="MSYH",
            fontSize=7,
            leading=9.5,
            textColor=colors.HexColor("#1F2937"),
            wordWrap="CJK",
        ),
        "TableHead": ParagraphStyle(
            "TableHead",
            parent=sample["BodyText"],
            fontName="MSYH-Bold",
            fontSize=7.1,
            leading=9.5,
            textColor=colors.white,
            alignment=TA_CENTER,
            wordWrap="CJK",
        ),
        "Mono": ParagraphStyle(
            "Mono",
            parent=sample["BodyText"],
            fontName="MSYH",
            fontSize=6.3,
            leading=8.5,
            textColor=colors.HexColor("#344054"),
            wordWrap="CJK",
        ),
    }
    return styles


def status_color(text: str) -> colors.Color:
    upper = text.upper()
    if "FAIL" in upper or "REPEAT" in upper or "BLOCK" in upper:
        return RED
    if "HOLD" in upper or "PENDING" in upper or "PROVISIONAL" in upper or "NOT_READY" in upper:
        return AMBER
    if "PASS" in upper or "VERIFIED" in upper or "AUTHORIZED" in upper:
        return TEAL
    return BLUE


def p(text: object, style: ParagraphStyle) -> Paragraph:
    return Paragraph(escape(text), style)


def rich_p(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text, style)


def rl_image(path: Path, max_w: float = 760, max_h: float = 360) -> Image:
    with PILImage.open(path) as source:
        width, height = source.size
    scale = min(max_w / width, max_h / height)
    return Image(str(path), width=width * scale, height=height * scale)


def make_pdf_table(
    rows: Sequence[Sequence[object]],
    styles: dict[str, ParagraphStyle],
    widths: Sequence[float] | None = None,
    header: bool = True,
    font_size: float | None = None,
) -> LongTable:
    body_style = styles["Table"]
    if font_size is not None:
        body_style = ParagraphStyle(
            f"Table-{font_size}",
            parent=body_style,
            fontSize=font_size,
            leading=font_size * 1.35,
        )
    data: list[list[Paragraph]] = []
    for r_idx, row in enumerate(rows):
        row_style = styles["TableHead"] if header and r_idx == 0 else body_style
        data.append([p(cell, row_style) for cell in row])
    table = LongTable(data, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY if header else colors.white),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white if header else colors.HexColor("#1F2937")),
        ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("ROWBACKGROUNDS", (0, 1 if header else 0), (-1, -1), [colors.white, LIGHT]),
    ]
    table.setStyle(TableStyle(commands))
    return table


def status_banner(
    text: str,
    detail: str,
    styles: dict[str, ParagraphStyle],
    width: float = 760,
) -> Table:
    accent = status_color(text)
    data = [
        [
            rich_p(f"<b>{escape(text)}</b>", styles["Callout"]),
            p(detail, styles["Body"]),
        ]
    ]
    table = Table(data, colWidths=[width * 0.34, width * 0.66], hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, 0), accent),
                ("BACKGROUND", (1, 0), (1, 0), LIGHT),
                ("TEXTCOLOR", (0, 0), (0, 0), colors.white),
                ("BOX", (0, 0), (-1, -1), 1.2, accent),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table


def figure_page(
    story: list[Flowable],
    styles: dict[str, ParagraphStyle],
    chapter: str,
    deck: str,
    figure_name: str,
    status: str | None = None,
    status_detail: str | None = None,
) -> None:
    story.append(p(chapter, styles["H1"]))
    story.append(p(deck, styles["Deck"]))
    if status and status_detail:
        story.append(status_banner(status, status_detail, styles))
        story.append(Spacer(1, 6))
    story.append(rl_image(FIGURES / figure_name, max_w=760, max_h=355))
    story.append(p(FIGURE_CAPTIONS[figure_name], styles["Caption"]))


def add_pdf_bullets(
    story: list[Flowable],
    items: Iterable[str],
    styles: dict[str, ParagraphStyle],
) -> Flowable:
    del story
    return KeepTogether([rich_p("• " + escape(item), styles["Body"]) for item in items])


def draw_cover_page(canvas, doc) -> None:
    width, height = landscape(A4)
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, width, height, fill=1, stroke=0)
    canvas.setFillColor(TEAL)
    canvas.rect(0, height - 8 * mm, width, 8 * mm, fill=1, stroke=0)
    canvas.restoreState()


def draw_body_page(canvas, doc) -> None:
    width, height = landscape(A4)
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, height - 14 * mm, width, 14 * mm, fill=1, stroke=0)
    canvas.setFont("MSYH-Bold", 8)
    canvas.setFillColor(colors.white)
    canvas.drawString(14 * mm, height - 9 * mm, "SPACE EMBODIED ROBOT · TECHNICAL ONBOARDING PACKAGE")
    canvas.setFont("MSYH", 7)
    canvas.setFillColor(colors.HexColor("#D9E6F2"))
    canvas.drawRightString(width - 14 * mm, height - 9 * mm, "V1.0 · 2026-07-29")
    canvas.setStrokeColor(colors.HexColor("#D0D5DD"))
    canvas.line(14 * mm, 13 * mm, width - 14 * mm, 13 * mm)
    canvas.setFont("MSYH", 7)
    canvas.setFillColor(SLATE)
    canvas.drawString(14 * mm, 8 * mm, "Navigation layer only · machine Gate JSON remains controlling authority")
    canvas.drawRightString(width - 14 * mm, 8 * mm, f"{doc.page}")
    canvas.restoreState()


def build_pdf(b51: dict, phase0: dict, phase1: dict, truth_summary: str) -> int:
    register_pdf_fonts()
    styles = pdf_styles()
    page_w, page_h = landscape(A4)
    doc = EngineeringBookDocTemplate(
        str(PDF_PATH),
        pagesize=(page_w, page_h),
        leftMargin=14 * mm,
        rightMargin=14 * mm,
        topMargin=19 * mm,
        bottomMargin=16 * mm,
        title=f"{TITLE} · {CN_TITLE}",
        author="Space Embodied Robot Project",
        subject="Project research rationale and status inventory",
    )
    cover_frame = Frame(14 * mm, 14 * mm, page_w - 28 * mm, page_h - 28 * mm, id="cover")
    body_frame = Frame(14 * mm, 16 * mm, page_w - 28 * mm, page_h - 35 * mm, id="body")
    doc.addPageTemplates(
        [
            PageTemplate(id="Cover", frames=[cover_frame], onPage=draw_cover_page),
            PageTemplate(id="Body", frames=[body_frame], onPage=draw_body_page),
        ]
    )

    story: list[Flowable] = []
    story.extend(
        [
            Spacer(1, 5 * mm),
            p("PROJECT ONBOARDING VISUAL PACKAGE", styles["CoverKicker"]),
            p(TITLE, styles["CoverTitle"]),
            p(CN_TITLE, styles["CoverCN"]),
            p(SUBTITLE + " · " + VERSION, styles["CoverSub"]),
            Spacer(1, 5 * mm),
            rl_image(FIGURES / "Cover_Hero.png", max_w=760, max_h=300),
            Spacer(1, 4 * mm),
            status_banner(
                "B51_REVISE_INTERFACE_COLLISION",
                "当前研究证据脊柱已建立；机械接口与原生运动仍是控制性阻塞。具身智能闭环属于 Future Work。",
                styles,
            ),
            Spacer(1, 3 * mm),
            p(
                "任务追踪标签：B5.1_REVISE_INTERFACE_COLLISION（仅任务标签）；"
                "机器裁决原文：B51_REVISE_INTERFACE_COLLISION。"
                "本书是导航层，不产生新的 Gate 裁决。",
                styles["CoverSub"],
            ),
            NextPageTemplate("Body"),
            PageBreak(),
        ]
    )

    story.extend(
        [
            p("阅读地图 / Contents", styles["TOCTitle"]),
            p(
                "建议先看“执行摘要”和第 5 章 Gate Dashboard，再按角色阅读。"
                "所有 PASS / HOLD / FAIL / REPEAT / PLANNED 保留原始语义；"
                "图示、摘要与演示资产不得覆盖机器 Gate。",
                styles["Deck"],
            ),
        ]
    )
    toc = TableOfContents()
    toc.levelStyles = [
        ParagraphStyle(
            "TOCLevel1",
            fontName="MSYH",
            fontSize=9.5,
            leading=16,
            textColor=NAVY,
            leftIndent=4,
            firstLineIndent=0,
            spaceBefore=2,
        )
    ]
    story.append(toc)
    story.append(PageBreak())
    story.append(p("阅读纪律与真值层级", styles["TOCTitle"]))
    story.append(
        p(
            "本包采用 fail-closed 叙事：局部 PASS 不覆盖系统级 HOLD/FAIL，"
            "导航页、图稿和静态视图均不升级机器裁决。",
            styles["Deck"],
        )
    )
    story.append(
        make_pdf_table(
            [
                ["阅读规则", "控制源", "使用方法"],
                ["裁决", "机器 Gate JSON", "任何摘要冲突时回到原 JSON"],
                ["动力学", "accepted B601 URDF", "质量/拓扑/惯量不得由视觉 CAD 反推"],
                ["机械", "冻结 V2.2 + isolated B5.1R1 candidate", "基线只读、返工隔离、逐 Gate 闭环"],
                ["未来智能", "PLANNED / NOT AUTHORIZED", "只做接口与架构设计，不宣称已实现"],
            ],
            styles,
            widths=[90, 210, 460],
        )
    )
    story.append(Spacer(1, 8))
    story.append(
        status_banner(
            "真值规则",
            "测试 PASS ≠ Gate PASS；文件存在 ≠ 系统闭环；静态图片 ≠ 原生连续运动证据。",
            styles,
        )
    )
    story.append(PageBreak())

    story.extend(
        [
            p("执行摘要 · 一页看懂项目", styles["H1"]),
            p(
                "项目不是“做一条会动的机械臂”，而是研究自由漂浮服务星抓取翻滚非合作目标后，"
                "系统是否仍能稳定、是否超出执行器资源、是否激发柔性结构，并把这些结果前置为抓取策略约束。",
                styles["Deck"],
            ),
            status_banner(
                "研究判断",
                "在接触前预见“抓住之后稳不稳”；最优抓取策略不是固定动作，而是当前 binding gate 的函数。",
                styles,
            ),
            Spacer(1, 7),
        ]
    )
    pulse = [
        [
            rich_p("<b>动力学证据脊柱</b>", styles["Callout"]),
            rich_p("<b>机械控制性阻塞</b>", styles["Callout"]),
            rich_p("<b>具身智能定位</b>", styles["Callout"]),
        ],
        [
            p("sim_05/10/11/12 建立了可复现的模型内证据；但 sim_11 含 PROVISIONAL 参数，e15 与 Wave1 仍有 REPEAT。", styles["Body"]),
            p("B5.1 G2 FAIL；H10 0/28；G3/G4 HOLD；T005-A/B/C NOT_RUN。B5.1R1 Phase 1 仅 fail-closed 执行中。", styles["Body"]),
            p("视觉、VLA、Physics-Gated Agent 与执行闭环均为 Future Work / PLANNED_NOT_AUTHORIZED。", styles["Body"]),
        ],
    ]
    pulse_table = Table(pulse, colWidths=[253, 253, 253], hAlign="LEFT")
    pulse_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, 0), PALE_GREEN),
                ("BACKGROUND", (1, 0), (1, 0), PALE_RED),
                ("BACKGROUND", (2, 0), (2, 0), PALE_BLUE),
                ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#CBD5E1")),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    story.append(pulse_table)
    story.append(Spacer(1, 7))
    story.append(
        make_pdf_table(
            [
                ["指标", "当前值", "含义"],
                ["捕获后残余角速度", "3.06°/s", "捕获不等于消旋"],
                ["组合体角动量", "3.65 N·m·s = 12× 轮组容量", "150 kg 碎片需推力器"],
                ["臂致基座姿态扰动", "19.20°", "自由漂浮耦合不可忽略"],
                ["柔性激振放大", "≈92×", "组件级 LIMITED，参数含占位"],
                ["接口闭合", "H10 0/28；8 unacceptable", "机械几何仍未闭环"],
            ],
            styles,
            widths=[170, 260, 330],
        )
    )
    story.append(Spacer(1, 7))
    story.append(p(f"真值索引复核：{truth_summary}。", styles["Small"]))
    story.append(PageBreak())

    figure_page(
        story,
        styles,
        "01 · 研究思路：从捕获到稳定",
        "核心问题：在抓取之前，把目标角动量、接触带宽、柔性激振、执行器容量与安全约束统一为可行域。",
        "Figure_01_System_Overview.png",
        "研究主线",
        "非合作旋转目标 → 捕获不等于消旋 → 动力学约束 → 物理 Gate → 预见式具身抓取。",
    )
    story.append(PageBreak())
    story.extend(
        [
            p("01.1 · 为什么“先抓住再说”不可行", styles["H2"]),
            p(
                "sim_06 的 3°/s 碎片捕获后仍有 3.06°/s 残余角速度；sim_08 的组合体角动量"
                " |Hc|=3.65 N·m·s，相当于轮组容量的 12 倍。"
                "因此任务规划必须把抓取点、抓取时机、消旋资源和后续稳定性同时考虑。",
                styles["Body"],
            ),
            p("01.2 · 研究问题的三层拆解", styles["H2"]),
            make_pdf_table(
                [
                    ["层", "问题", "现有证据", "下一步"],
                    ["物理层", "抓住后组合体的角动量与柔性响应", "sim_05/06/07/08/10/11/12", "用真实硬件参数替换占位并重跑"],
                    ["工程层", "12U/B601 接口、运动、收拢与释放能否成立", "B51 G0–G7；B51R1 Phase 1", "先闭 G2/G3/G4，再准入 G5/G6"],
                    ["智能层", "如何生成并筛选可执行动作", "冻结架构与合同草案", "Future Work；必须经 Physics Tool 与 SAFE"],
                ],
                styles,
                widths=[80, 230, 220, 230],
            ),
            Spacer(1, 8),
            status_banner(
                "论文主张上限",
                "Paper 1 可定位为“柔性耦合捕获任务可行域”；不得把模型内 PASS 写成硬件或飞行验证。",
                styles,
            ),
        ]
    )
    story.append(PageBreak())

    figure_page(
        story,
        styles,
        "02 · 12U 航天器系统构成",
        "服务星为 12U-class 内部工程样机：主结构、设备舱、B601 安装/传力路径、收拢支承与太阳翼根部共同构成机械系统。",
        "Figure_02_Spacecraft_Composition.png",
        "机械总状态 · BLOCKED",
        "V2.2 是冻结对照基线；外部 CDS/deployer 合规、整星物理质量/惯量、载荷与鉴定仍未闭合。",
    )
    story.append(PageBreak())
    story.extend(
        [
            p("02.1 · 构型状态与边界", styles["H2"]),
            make_pdf_table(
                [["对象", "事实", "状态", "边界"]] + SPACECRAFT_ROWS,
                styles,
                widths=[105, 290, 135, 230],
            ),
            Spacer(1, 8),
            p(
                "这里最容易出现的误判，是把“原生装配能打开、能渲染、能导出 STEP”当成"
                "“接口/收拢/运动已闭合”。本项目明确禁止这种升级：文件存在和局部 smoke test 只提供局部证据。",
                styles["Body"],
            ),
            p("02.2 · 12U 三舱逻辑", styles["H2"]),
            add_pdf_bullets(
                story,
                [
                    "前舱：任务/接口与部分设备布局；具体外部界面仍需 ICD。",
                    "中舱：主承力路径、设备层与 B601 安装载荷传递是核心。",
                    "后舱：电源/推进/控制等工程布局为内部样机级，不能反推飞行 BOM。",
                    "太阳翼与机械臂收拢包络互相耦合；238.3 mm > 226.3 mm 与 302.3 mm > 226.3 mm 必须保留。",
                ],
                styles,
            ),
        ]
    )
    story.append(PageBreak())

    figure_page(
        story,
        styles,
        "03 · B601 机械臂：几何、状态与权威",
        "B601 vendor CAD 负责几何外观；accepted URDF 负责质量、拓扑、关节、质心与惯量；两者不可互相替代。",
        "Figure_03_B601_Structure_States.png",
        "accepted dynamics authority",
        "质量 4.6955559493429862 kg；拓扑 6R + 1 fixed + 2P；cad_mass_override_authorized=false。",
    )
    story.append(PageBreak())
    story.extend(
        [
            p("03.1 · 四类“状态图”的证据含义", styles["H2"]),
            make_pdf_table(
                [
                    ["视图", "可以证明", "不能证明"],
                    ["vendor q0", "厂商几何与 q0 外观参考", "不能证明项目原生关节、质量或限位"],
                    ["vendor STOW", "厂商提供的静态收拢构型参考", "不能证明项目 12U 内安全收拢与释放"],
                    ["deployed", "视觉展开状态与布局参考", "不能证明连续 6R/2P 运动"],
                    ["integrated stowed", "项目安装意图与局部装配关系", "不能证明 G2/G3/G4、结构与飞行闭环"],
                ],
                styles,
                widths=[130, 310, 320],
            ),
            Spacer(1, 8),
            p("03.2 · 当前机械臂接口结论", styles["H2"]),
            add_pdf_bullets(
                story,
                [
                    "accepted URDF 是唯一动力学权威；vendor STEP 只读且只给几何参考。",
                    "父级 B5.1 的 G2=FAIL；任何后续运动证据都不能覆盖该几何失败。",
                    "完整原生 6R+1F+2P、零位、符号、限位与可复位序列尚未获得 accepted 运行。",
                    "静态图片不得作为运动证据；document reopen 不得替代同文档可复位序列。",
                ],
                styles,
            ),
            status_banner(
                "Claim limit",
                "不存在 released movable spacecraft assembly；不存在 manufacturing / launch / flight qualification。",
                styles,
            ),
        ]
    )
    story.append(PageBreak())

    figure_page(
        story,
        styles,
        "04 · 数字线程：CAD → STEP → URDF → MuJoCo → Isaac → Agent",
        "数字线程既是文件转换链，也是权威传播链；工作流可以向下游投影，但低权威资产不得反向覆盖高权威真值。",
        "Figure_04_Digital_Thread.png",
        "G7 · HOLD_PARTIAL_DIGITAL_THREAD",
        "accepted URDF 质量已保持；CAD↔URDF 全拓扑、视觉碰撞与下游交付仍未闭合。",
    )
    story.append(PageBreak())
    story.extend(
        [
            p("04.1 · 权威分层", styles["H2"]),
            make_pdf_table([["层级", "控制源", "使用规则"]] + TRUTH_ROWS, styles, widths=[70, 300, 390]),
            Spacer(1, 8),
            p("04.2 · 数字线程的通过条件", styles["H2"]),
            make_pdf_table(
                [
                    ["接口", "通过条件", "当前"],
                    ["CAD → STEP", "命名实体、坐标、版本、哈希与导出可追溯", "部分具备；候选仍 fail-closed"],
                    ["STEP → URDF", "拓扑/轴/符号/零位/限位与质量权威一致", "G3/G7 HOLD"],
                    ["URDF → MuJoCo", "动力学投影可回归、参数卡与 Gate 可复现", "已有主链证据"],
                    ["MuJoCo → Isaac", "场景/接触/传感/控制语义一致", "PLANNED / 未授权"],
                    ["Isaac → Agent", "状态信封、候选动作、Physics Tool、SAFE 合同闭合", "Future Work"],
                ],
                styles,
                widths=[135, 395, 230],
            ),
            Spacer(1, 8),
            status_banner(
                "单向真值原则",
                "accepted URDF → 下游动力学投影；禁止用 SolidWorks 默认密度、体积拟合实体或视觉外观反推并覆盖质量。",
                styles,
            ),
        ]
    )
    story.append(PageBreak())

    figure_page(
        story,
        styles,
        "05 · B5.1 Gate Dashboard",
        "机器裁决是当前机械主线的控制源。任务标签与机器原文必须分开记录。",
        "Figure_05_Gate_Status.png",
        b51["final_verdict"],
        "G0 仅证明基线未污染；G2 的几何失败控制全局；G1/G3/G4/G5/G6/G7 的 HOLD 不覆盖 G2。",
    )
    story.append(PageBreak())
    gate_rows = [["Gate", "机器状态原文", "工程解释"]]
    for key, value in b51["gates"].items():
        gate_rows.append([key, value["status"], GATE_INTERPRETATION[key]])
    story.extend(
        [
            p("05.1 · G0–G7 原文清单", styles["H2"]),
            make_pdf_table(gate_rows, styles, widths=[55, 335, 370], font_size=6.5),
            Spacer(1, 6),
            p(
                "任务追踪标签 <b>B5.1_REVISE_INTERFACE_COLLISION</b> 仅用于本视觉包任务核对；"
                "机器裁决原文是 <b>B51_REVISE_INTERFACE_COLLISION</b>。"
                "二者不得互换为新的 Gate 名称。",
                styles["Body"],
            ),
            status_banner(
                "Claim limits",
                "NOT_COMPLETE · NOT_FLIGHT_READY · NOT_MANUFACTURING_READY · NO_LAUNCH_QUALIFICATION",
                styles,
            ),
        ]
    )
    story.append(PageBreak())

    figure_page(
        story,
        styles,
        "06 · 问题图谱：H10 / G3 / H9",
        "机械失败不是一个单点：接口 exact-BREP、原生关节运动、收拢释放与人工架构决策相互制约。",
        "Figure_09_Problem_Map.png",
        "控制性问题",
        "H10 0/28 + G3 HOLD + H9 HUMAN_DECISION_REQUIRED；在这些条件关闭前，不能进入“已完成机械系统”的叙述。",
    )
    story.append(PageBreak())
    story.extend(
        [
            p("06.1 · 阻塞项与关闭标准", styles["H2"]),
            make_pdf_table(
                [["问题", "当前状态", "证据", "关闭标准"]] + PROBLEM_ROWS,
                styles,
                widths=[130, 235, 195, 200],
                font_size=6.5,
            ),
            Spacer(1, 8),
            p("06.2 · 两个典型因果误区", styles["H2"]),
            add_pdf_bullets(
                story,
                [
                    "4 mm 是陈旧基准与截面/板层定义变化的诊断量，不是“全体几何平移 4 mm”的修复指令。",
                    "3 mm 是可拆卸面板层与主结构的关系诊断，不是垫片指令，也不给任何 attachment credit。",
                    "共同根因不能一次性关闭 28 行 H10；每一行都需要独立 before/after exact-BREP 证据。",
                ],
                styles,
            ),
        ]
    )
    story.append(PageBreak())

    figure_page(
        story,
        styles,
        "07 · B5.2 / B5.1R1 Phase 1 路线图",
        "B5.2 是计划层标签；仓库当前执行域是 B5.1R1 Phase 1 isolated native rework candidate。",
        "Figure_06_B52_Roadmap.png",
        phase1["claim_ceiling"],
        "2026-07-29 人工授权允许在隔离候选域内返工；授权不升级父级 B51 Gate，也不等于机器验收。",
    )
    story.append(PageBreak())
    phase1_rows = [
        ["对象", "当前状态", "严格解释"],
        ["人工授权", phase1["authorization"], "仅允许 fail-closed 范围内执行；禁止改冻结源"],
        ["父级裁决", b51["final_verdict"], "unchanged；G2/G3/G4 未撤销"],
        ["Phase 0 Gate", phase0["final_verdict"], "合同/因果链完成，但保留 measurement HOLD"],
        ["Baseline lock", phase1["baseline_lock"], "哈希/隔离复制锁定；不是几何验收"],
        ["Post-measurement recheck", phase1["recheck"], "仅证明无 protected baseline drift"],
        ["接口方案权衡", phase1["trade"], "weighted score disabled；NO_DOWNSELECT"],
        ["H10", phase1["h10"], "0/28 closed；无一行获得关闭信用"],
        ["T005", phase1["t005"], "A/B/C 均 NOT_RUN；目标原生装配不存在"],
    ]
    story.extend(
        [
            p("07.1 · 当前执行快照", styles["H2"]),
            make_pdf_table(phase1_rows, styles, widths=[145, 305, 310], font_size=6.3),
            Spacer(1, 7),
            p("07.2 · Gate 顺序", styles["H2"]),
            p(
                "Master Skeleton V2 → Adapter A/B/C 可比几何或有依据的 downselect → "
                "完整原生 6R+1F+2P → H10 28/28 → T005-A/B/C → 冻结 G4 → "
                "重新裁决 G2/G3/G4 → 才能准入 G5 连续间隙与 G6 结构趋势。",
                styles["Body"],
            ),
            status_banner(
                "当前机器上限",
                "PHASE1_IN_PROGRESS_FAIL_CLOSED；0 个新 CAD/STEP 获得机械验收；无制造、发射或飞行授权。",
                styles,
            ),
        ]
    )
    story.append(PageBreak())

    figure_page(
        story,
        styles,
        "08 · Future Work：Physics-Gated Embodied Loop",
        "具身智能不应绕开物理模型，而应把候选动作提交给 Physics Tool 与 SAFE，以 Gate 结果驱动执行或拒绝。",
        "Figure_08_Future_Embodied_Loop.png",
        "PLANNED_NOT_AUTHORIZED",
        "视觉数据集、VLA、Physics Tool、Isaac 闭环、训练与硬件执行均未实现；本图为 CONCEPTUAL ONLY。",
    )
    story.append(PageBreak())
    story.extend(
        [
            p("08.1 · 未来闭环的最低可用合同", styles["H2"]),
            make_pdf_table(
                [
                    ["环节", "输入", "输出", "fail-closed 条件"],
                    ["Perception", "目标位姿、角速度、协方差", "状态信封", "不确定度越界 → UNKNOWN"],
                    ["Candidate Generator", "任务目标与约束", "抓取点/时机/策略候选", "不得直接执行"],
                    ["Physics Tool", "候选 + 资源/接触/柔性参数", "可行域、binding gate、证据", "缺参或越界 → REJECT/UNKNOWN"],
                    ["SAFE", "Gate 结果 + 状态机", "ALLOW / HOLD / ABORT", "UNKNOWN 永不 ALLOW"],
                    ["Execution", "经授权策略", "命令与遥测", "硬件权限和互锁缺失 → HOLD"],
                    ["Evidence Return", "结果、异常、哈希", "可追溯回写", "不得静默覆盖旧裁决"],
                ],
                styles,
                widths=[115, 180, 230, 235],
                font_size=6.5,
            ),
            Spacer(1, 8),
            p(
                "建议的最小研究增量不是立即训练大模型，而是先冻结状态信封、候选动作 schema、Physics Tool 输入输出和 SAFE 语义，"
                "用现有 sim_10/sim_12 复现 binding-gate 选择，再扩展柔性与接触参数。",
                styles["Body"],
            ),
        ]
    )
    story.append(PageBreak())

    figure_page(
        story,
        styles,
        "09 · 团队角色与接口",
        "协作以冻结接口和证据包为边界，不通过多人同时修改同一基线完成。",
        "Figure_07_Team_Roles.png",
        "A–D 角色",
        "A 机械 · B 机器人仿真 · C 动力学/安全 · D 具身智能；所有角色都受同一真值等级与 Gate 纪律约束。",
    )
    story.append(PageBreak())
    story.extend(
        [
            p("09.1 · 责任矩阵", styles["H2"]),
            make_pdf_table(
                [["角色", "主入口", "交付", "红线"]] + ROLE_ROWS,
                styles,
                widths=[105, 190, 255, 210],
                font_size=6.5,
            ),
            Spacer(1, 7),
            p("09.2 · 新成员第一周", styles["H2"]),
            add_pdf_bullets(
                story,
                [
                    "先读工程规则与 B5.1 Gate；确认自己的工作是否会触碰 accepted URDF 或冻结 V2.2。",
                    "A 角色只在 isolated candidate 内工作，并为每个 H10 行准备可审计的 before/after 证据。",
                    "B/C 角色先复现一条已有机器 Gate，保留参数卡、哈希、限定语与负结果。",
                    "D 角色只冻结接口与状态语义；在 HAG-A 前没有训练、采数或上线任务。",
                ],
                styles,
            ),
        ]
    )
    story.append(PageBreak())

    story.extend(
        [
            p("10 · 六条工程规则与真值纪律", styles["H1"]),
            p(
                "这些规则的目的不是限制探索，而是防止局部成功覆盖系统级失败、候选资产污染冻结基线、"
                "以及视觉质量或文档摘要冒充科学证据。",
                styles["Deck"],
            ),
            make_pdf_table(
                [["#", "绝对禁止", "为什么"]] + RULE_ROWS,
                styles,
                widths=[40, 240, 480],
                font_size=6.7,
            ),
            Spacer(1, 8),
            p("10.1 · 真值冲突处理", styles["H2"]),
            make_pdf_table([["层级", "来源", "权威"]] + TRUTH_ROWS, styles, widths=[70, 310, 380]),
            Spacer(1, 8),
            status_banner(
                "铁律",
                "测试 PASS ≠ Gate PASS；文件存在 ≠ 系统闭环；静态渲染 ≠ 原生运动；仿真 PASS ≠ 飞行验证。",
                styles,
            ),
        ]
    )
    story.append(PageBreak())

    figure_page(
        story,
        styles,
        "附录 A · 研究证据与限定语",
        "表中数值与机器裁决用于建立项目全貌；每一项都必须携带其适用域、参数卡和 claim limit。",
        "Figure_10_Research_Evidence_Snapshot.png",
        "Evidence spine established",
        "动力学与策略模型已形成可复现证据；硬件参数、柔性参数、控制集成与机械接口仍含 PROVISIONAL / REPEAT / HOLD。",
    )
    story.append(PageBreak())
    story.extend(
        [
            p("附录 A.1 · 证据清单", styles["H2"]),
            make_pdf_table(
                [["模块", "裁决/状态", "关键数值", "限定语"]] + RESEARCH_ROWS,
                styles,
                widths=[100, 245, 215, 200],
                font_size=6.2,
            ),
            Spacer(1, 6),
            p(
                "特别提醒：sim_11 的 T_c=20 ms 是名义 PROVISIONAL；帆板质量/模态参数含占位，"
                "真实参数可能翻转“A1 柔性反馈可忽略”结论。e15 仍为 REPEAT_ANCF_CERTIFICATION，"
                "任何全耦合新模型需重过认证。",
                styles["Body"],
            ),
        ]
    )
    story.append(PageBreak())

    source_rows = [
        ["类别", "主要控制源"],
        ["入驻导航", "PROJECT_ONBOARDING_PACKAGE/README_NEW_MEMBER.md；01–07；PROJECT_TIMELINE.md"],
        ["B5.1", str(B51_GATE_PATH.relative_to(ROOT)).replace("\\", "/")],
        ["B5.1R1 Phase 0", str(B51R1_GATE_PATH.relative_to(ROOT)).replace("\\", "/")],
        ["Phase 1 授权", str(PHASE1_AUTH_PATH.relative_to(ROOT)).replace("\\", "/")],
        ["Phase 1 状态", "B51R1_PHASE1_BASELINE_LOCK / RECHECK / TRADE / H10 / T005 JSON"],
        ["真值索引", "PROJECT_ONBOARDING_PACKAGE/PROJECT_TRUTH_INDEX.json"],
        ["图像", "项目真实 CAD/仿真资产 + 本包工程示意图（Future Work 标注 CONCEPTUAL ONLY）"],
    ]
    story.extend(
        [
            p("附录 B · 溯源、范围与声明", styles["H1"]),
            p(
                "本书根据本地仓库当前证据整理，不产生新的仿真、机械或飞行结论。"
                "任务说明中提到的 40_research/ 在当前 REORG04 八域结构中不存在；研究事实源映射到 10_research/，"
                "工程证据映射到 20_engineering/ 与 30_simulation/。",
                styles["Deck"],
            ),
            make_pdf_table(source_rows, styles, widths=[150, 610], font_size=6.5),
            Spacer(1, 8),
            p("声明", styles["H2"]),
            add_pdf_bullets(
                story,
                [
                    "全部机械图像来自项目真实资产；未使用生成式 AI 伪造机械结构照片或 CAD。",
                    "Figure 08 的未来具身闭环为工程概念示意，已明确标注 CONCEPTUAL ONLY / Future Work。",
                    "本书中的 B5.2 是计划标签；当前仓库执行域是 B5.1R1 Phase 1 isolated candidate。",
                    "若本书与 Gate JSON 冲突，以机器 Gate JSON 为准，并应修订本书。",
                ],
                styles,
            ),
            Spacer(1, 10),
            status_banner(
                "Final status",
                "Research evidence: established with limits · Mechanical integration: fail-closed rework · Embodied AI: future work",
                styles,
            ),
        ]
    )

    doc.multiBuild(story)
    from pypdf import PdfReader

    return len(PdfReader(str(PDF_PATH)).pages)


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=100, bottom=80, end=100) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_width(cell, width_cm: float) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(int(Cm(width_cm).twips)))
    tc_w.set(qn("w:type"), "dxa")


def set_run_font(run, name="Microsoft YaHei", size: float | None = None, bold: bool | None = None, color: str | None = None) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def add_page_field(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = "PAGE"
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_char1, instr_text, fld_char2])
    set_run_font(run, size=8, color=SLATE_HEX)


def set_docx_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Microsoft YaHei"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.font.size = Pt(9.5)
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    normal.paragraph_format.line_spacing = 1.18
    normal.paragraph_format.space_after = Pt(4)

    for name, size, color, before, after in (
        ("Title", 26, NAVY_HEX, 0, 8),
        ("Subtitle", 12, BLUE_HEX, 0, 8),
        ("Heading 1", 20, NAVY_HEX, 10, 7),
        ("Heading 2", 14, BLUE_HEX, 8, 5),
        ("Heading 3", 11, TEAL_HEX, 6, 3),
    ):
        style = doc.styles[name]
        style.font.name = "Microsoft YaHei"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        style.font.size = Pt(size)
        style.font.bold = name != "Subtitle"
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    if "Caption Compact" not in doc.styles:
        cap = doc.styles.add_style("Caption Compact", WD_STYLE_TYPE.PARAGRAPH)
    else:
        cap = doc.styles["Caption Compact"]
    cap.font.name = "Microsoft YaHei"
    cap._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    cap.font.size = Pt(8)
    cap.font.color.rgb = RGBColor.from_string(SLATE_HEX)
    cap.paragraph_format.space_before = Pt(2)
    cap.paragraph_format.space_after = Pt(5)


def add_docx_paragraph(doc: Document, text: str, style: str | None = None, bold_prefix: str | None = None):
    para = doc.add_paragraph(style=style)
    if bold_prefix and text.startswith(bold_prefix):
        run = para.add_run(bold_prefix)
        set_run_font(run, bold=True)
        rest = para.add_run(text[len(bold_prefix) :])
        set_run_font(rest)
    else:
        run = para.add_run(text)
        set_run_font(run)
    return para


def add_docx_status(doc: Document, status: str, detail: str) -> None:
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    widths = [6.3, 19.5]
    accent = (
        RED_HEX
        if any(x in status.upper() for x in ("FAIL", "REPEAT", "BLOCK"))
        else AMBER_HEX
        if any(x in status.upper() for x in ("HOLD", "PENDING", "PROVISIONAL", "NOT_READY"))
        else TEAL_HEX
    )
    for idx, (cell, width) in enumerate(zip(table.rows[0].cells, widths)):
        set_cell_width(cell, width)
        set_cell_margins(cell, top=100, bottom=100, start=130, end=130)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_shading(cell, accent if idx == 0 else LIGHT_HEX)
    para0 = table.cell(0, 0).paragraphs[0]
    para0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run0 = para0.add_run(status)
    set_run_font(run0, size=8 if len(status) > 28 else 9, bold=True, color="FFFFFF")
    para1 = table.cell(0, 1).paragraphs[0]
    run1 = para1.add_run(detail)
    set_run_font(run1, size=8.5, color=NAVY_HEX)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def add_docx_table(doc: Document, rows: Sequence[Sequence[object]], widths_cm: Sequence[float]) -> None:
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for r_idx, row in enumerate(rows):
        for c_idx, value in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            set_cell_width(cell, widths_cm[c_idx])
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            para = cell.paragraphs[0]
            para.paragraph_format.space_after = Pt(0)
            para.paragraph_format.line_spacing = 1.08
            run = para.add_run(str(value))
            set_run_font(
                run,
                size=7.2 if r_idx else 7.5,
                bold=r_idx == 0,
                color="FFFFFF" if r_idx == 0 else "1F2937",
            )
            if r_idx == 0:
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                set_cell_shading(cell, NAVY_HEX)
            elif r_idx % 2 == 0:
                set_cell_shading(cell, LIGHT_HEX)
        if r_idx == 0:
            set_repeat_table_header(table.rows[0])
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def add_docx_figure(doc: Document, figure_name: str, width_inches: float = 9.25) -> None:
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run()
    run.add_picture(str(FIGURES / figure_name), width=Inches(width_inches))
    if figure_name in FIGURE_CAPTIONS:
        cap = doc.add_paragraph(FIGURE_CAPTIONS[figure_name], style="Caption Compact")
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_docx_bullets(doc: Document, items: Iterable[str]) -> None:
    for item in items:
        para = doc.add_paragraph(style="List Bullet")
        para.paragraph_format.space_after = Pt(2)
        run = para.add_run(item)
        set_run_font(run, size=9)


def docx_page_break(doc: Document) -> None:
    para = doc.add_paragraph()
    para.add_run().add_break(WD_BREAK.PAGE)


def add_docx_chapter(
    doc: Document,
    title: str,
    deck: str,
    figure_name: str | None = None,
    status: str | None = None,
    status_detail: str | None = None,
) -> None:
    doc.add_heading(title, level=1)
    para = add_docx_paragraph(doc, deck)
    para.paragraph_format.space_after = Pt(6)
    for run in para.runs:
        run.font.color.rgb = RGBColor.from_string(BLUE_HEX)
    if status and status_detail:
        add_docx_status(doc, status, status_detail)
    if figure_name:
        add_docx_figure(doc, figure_name)


def add_docx_toc_field(doc: Document) -> None:
    para = doc.add_paragraph()
    run = para.add_run()
    fld_char = OxmlElement("w:fldChar")
    fld_char.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-2" \\h \\z \\u'
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    placeholder = OxmlElement("w:t")
    placeholder.text = "目录将在 Word 打开或打印时更新。"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_char, instr, fld_sep, placeholder, fld_end])
    set_run_font(run)


def build_docx(b51: dict, phase0: dict, phase1: dict, truth_summary: str) -> None:
    doc = Document()
    section = doc.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width = Cm(29.7)
    section.page_height = Cm(21)
    section.top_margin = Cm(1.35)
    section.bottom_margin = Cm(1.25)
    section.left_margin = Cm(1.45)
    section.right_margin = Cm(1.45)
    section.header_distance = Cm(0.55)
    section.footer_distance = Cm(0.55)
    set_docx_styles(doc)

    header = section.header.paragraphs[0]
    header.text = "SPACE EMBODIED ROBOT · TECHNICAL ONBOARDING PACKAGE"
    header.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for run in header.runs:
        set_run_font(run, size=8, bold=True, color=NAVY_HEX)
    footer = section.footer.paragraphs[0]
    footer.add_run("Navigation layer only · machine Gate JSON remains controlling authority     ")
    for run in footer.runs:
        set_run_font(run, size=7.5, color=SLATE_HEX)
    add_page_field(footer)

    kicker = doc.add_paragraph()
    kicker_run = kicker.add_run("PROJECT ONBOARDING VISUAL PACKAGE")
    set_run_font(kicker_run, size=10, bold=True, color=TEAL_HEX)
    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title_run = title.add_run(TITLE)
    set_run_font(title_run, size=28, bold=True, color=NAVY_HEX)
    cn = doc.add_paragraph()
    cn_run = cn.add_run(CN_TITLE)
    set_run_font(cn_run, size=16, bold=True, color=NAVY_HEX)
    sub = doc.add_paragraph(style="Subtitle")
    sub_run = sub.add_run(SUBTITLE + " · " + VERSION)
    set_run_font(sub_run, size=11, color=BLUE_HEX)
    add_docx_figure(doc, "Cover_Hero.png", width_inches=8.65)
    add_docx_status(
        doc,
        "B51_REVISE_INTERFACE_COLLISION",
        "动力学证据脊柱已建立；机械接口与原生运动仍是控制性阻塞；具身智能属于 Future Work。",
    )

    docx_page_break(doc)

    doc.add_heading("阅读地图 / Contents", level=1)
    add_docx_paragraph(
        doc,
        "建议先看执行摘要与第 5 章 Gate Dashboard；任何摘要冲突时回到机器 Gate JSON。"
    )
    add_docx_toc_field(doc)
    read_heading = doc.add_heading("阅读纪律与真值层级", level=2)
    read_heading.paragraph_format.page_break_before = True
    add_docx_paragraph(
        doc,
        "本包采用 fail-closed 叙事：局部 PASS 不覆盖系统级 HOLD/FAIL，"
        "导航页、图稿和静态视图均不升级机器裁决。",
    )
    add_docx_table(
        doc,
        [
            ["阅读规则", "控制源", "使用方法"],
            ["裁决", "机器 Gate JSON", "冲突时原 JSON 优先"],
            ["动力学", "accepted B601 URDF", "质量/拓扑/惯量不得由视觉 CAD 反推"],
            ["机械", "冻结 V2.2 + isolated B5.1R1 candidate", "基线只读、返工隔离、逐 Gate 闭环"],
            ["未来智能", "PLANNED / NOT AUTHORIZED", "只做接口与架构设计"],
        ],
        [4.2, 7.4, 14.2],
    )
    docx_page_break(doc)

    doc.add_heading("执行摘要 · 一页看懂项目", level=1)
    add_docx_paragraph(
        doc,
        "项目研究自由漂浮服务星抓取翻滚非合作目标后，系统是否仍能稳定、是否超出执行器资源、"
        "是否激发柔性结构，并把这些结果前置为抓取策略约束。"
    )
    add_docx_status(
        doc,
        "研究判断",
        "在接触前预见“抓住之后稳不稳”；最优策略是当前 binding gate 的函数。",
    )
    add_docx_table(
        doc,
        [
            ["指标", "当前值", "含义"],
            ["捕获后残余角速度", "3.06°/s", "捕获不等于消旋"],
            ["组合体角动量", "3.65 N·m·s = 12×轮组容量", "150 kg 碎片需推力器"],
            ["臂致基座姿态扰动", "19.20°", "自由漂浮耦合不可忽略"],
            ["柔性激振放大", "≈92×", "LIMITED；参数含占位"],
            ["接口闭合", "H10 0/28；8 unacceptable", "机械几何未闭环"],
        ],
        [6.5, 8.0, 11.3],
    )
    add_docx_paragraph(doc, f"真值索引复核：{truth_summary}。")
    docx_page_break(doc)

    chapters = [
        (
            "01 · 研究思路：从捕获到稳定",
            "把目标角动量、接触带宽、柔性激振、执行器容量与安全约束统一为可行域。",
            "Figure_01_System_Overview.png",
            "研究主线",
            "非合作旋转目标 → 捕获不等于消旋 → 动力学约束 → 物理 Gate → 预见式具身抓取。",
        ),
        (
            "02 · 12U 航天器系统构成",
            "12U-class 内部工程样机：主结构、设备舱、B601 安装/传力路径、收拢支承与太阳翼根部。",
            "Figure_02_Spacecraft_Composition.png",
            "机械总状态 · BLOCKED",
            "V2.2 是冻结对照基线；外部 CDS/deployer 合规、整星物理质量/惯量、载荷与鉴定未闭合。",
        ),
        (
            "03 · B601 机械臂：几何、状态与权威",
            "vendor CAD 负责几何外观；accepted URDF 负责质量、拓扑、关节、质心与惯量。",
            "Figure_03_B601_Structure_States.png",
            "accepted dynamics authority",
            "质量 4.6955559493429862 kg；拓扑 6R + 1 fixed + 2P。",
        ),
        (
            "04 · 数字线程",
            "CAD→STEP→URDF→MuJoCo→Isaac→Agent；低权威资产不得反向覆盖高权威真值。",
            "Figure_04_Digital_Thread.png",
            "G7 · HOLD_PARTIAL_DIGITAL_THREAD",
            "accepted URDF 质量已保持；全拓扑与交付线程未闭合。",
        ),
        (
            "05 · B5.1 Gate Dashboard",
            "机器裁决是当前机械主线控制源；任务标签与机器原文分开记录。",
            "Figure_05_Gate_Status.png",
            b51["final_verdict"],
            "G2 几何失败控制全局；其他 HOLD 不覆盖该 FAIL。",
        ),
        (
            "06 · 问题图谱：H10 / G3 / H9",
            "接口 exact-BREP、原生关节运动、收拢释放与人工架构决策相互制约。",
            "Figure_09_Problem_Map.png",
            "控制性问题",
            "H10 0/28 + G3 HOLD + H9 HUMAN_DECISION_REQUIRED。",
        ),
        (
            "07 · B5.2 / B5.1R1 Phase 1 路线图",
            "B5.2 是计划标签；仓库当前执行域是 B5.1R1 isolated native rework candidate。",
            "Figure_06_B52_Roadmap.png",
            phase1["claim_ceiling"],
            "人工授权允许隔离返工；不升级父级 B51 Gate，也不等于机器验收。",
        ),
        (
            "08 · Future Work：Physics-Gated Embodied Loop",
            "候选动作必须提交给 Physics Tool 与 SAFE，以 Gate 结果驱动执行或拒绝。",
            "Figure_08_Future_Embodied_Loop.png",
            "PLANNED_NOT_AUTHORIZED",
            "视觉、VLA、Physics Tool、Isaac 闭环、训练与硬件执行均未实现。",
        ),
        (
            "09 · 团队角色与接口",
            "协作以冻结接口和证据包为边界，不通过多人同时修改同一基线完成。",
            "Figure_07_Team_Roles.png",
            "A–D 角色",
            "A 机械 · B 机器人仿真 · C 动力学/安全 · D 具身智能。",
        ),
    ]

    for idx, (title_text, deck, figure, status, detail) in enumerate(chapters, start=1):
        add_docx_chapter(doc, title_text, deck, figure, status, detail)
        if idx == 1:
            doc.add_heading("为什么“先抓住再说”不可行", level=2)
            add_docx_paragraph(
                doc,
                "sim_06 表明 3°/s 碎片捕获后仍有 3.06°/s；sim_08 表明 |Hc|=3.65 N·m·s，"
                "相当于轮组容量 12×。策略必须同时考虑抓取点、时机、消旋资源与后续稳定。"
            )
        elif idx == 2:
            doc.add_heading("构型状态与边界", level=2)
            add_docx_table(doc, [["对象", "事实", "状态", "边界"]] + SPACECRAFT_ROWS, [4.2, 9.0, 4.2, 8.4])
        elif idx == 3:
            add_docx_table(
                doc,
                [
                    ["视图", "可以证明", "不能证明"],
                    ["vendor q0", "几何与 q0 外观参考", "项目原生关节、质量或限位"],
                    ["vendor STOW", "静态收拢构型参考", "12U 内安全收拢与释放"],
                    ["deployed", "视觉展开状态", "连续 6R/2P 运动"],
                    ["integrated stowed", "安装意图与局部装配", "G2/G3/G4、结构与飞行闭环"],
                ],
                [5.3, 9.8, 10.7],
            )
        elif idx == 4:
            add_docx_table(doc, [["层级", "控制源", "使用规则"]] + TRUTH_ROWS, [3.0, 9.8, 13.0])
        elif idx == 5:
            gate_rows_docx = [["Gate", "机器状态原文", "工程解释"]]
            for key, value in b51["gates"].items():
                gate_rows_docx.append([key, value["status"], GATE_INTERPRETATION[key]])
            add_docx_table(doc, gate_rows_docx, [2.0, 11.0, 12.8])
            add_docx_paragraph(
                doc,
                "任务追踪标签 B5.1_REVISE_INTERFACE_COLLISION 仅用于任务核对；机器裁决原文为 "
                "B51_REVISE_INTERFACE_COLLISION。"
            )
        elif idx == 6:
            add_docx_table(doc, [["问题", "当前状态", "证据", "关闭标准"]] + PROBLEM_ROWS, [4.3, 8.0, 6.3, 7.2])
        elif idx == 7:
            add_docx_table(
                doc,
                [
                    ["对象", "当前状态", "严格解释"],
                    ["人工授权", phase1["authorization"], "fail-closed 范围执行；禁止改冻结源"],
                    ["父级裁决", b51["final_verdict"], "unchanged；G2/G3/G4 未撤销"],
                    ["Phase 0 Gate", phase0["final_verdict"], "合同/因果链完成，保留 measurement HOLD"],
                    ["Baseline lock", phase1["baseline_lock"], "哈希/隔离锁定，不是几何验收"],
                    ["Recheck", phase1["recheck"], "仅证明无 protected baseline drift"],
                    ["接口权衡", phase1["trade"], "weighted score disabled；NO_DOWNSELECT"],
                    ["H10", phase1["h10"], "0/28 closed"],
                    ["T005", phase1["t005"], "A/B/C 均 NOT_RUN"],
                ],
                [4.4, 10.4, 11.0],
            )
        elif idx == 8:
            add_docx_table(
                doc,
                [
                    ["环节", "输入", "输出", "fail-closed 条件"],
                    ["Perception", "位姿、角速度、协方差", "状态信封", "越界 → UNKNOWN"],
                    ["Candidate", "任务目标与约束", "抓取候选", "不得直接执行"],
                    ["Physics Tool", "候选 + 参数", "binding gate + 证据", "缺参 → REJECT/UNKNOWN"],
                    ["SAFE", "Gate + 状态机", "ALLOW/HOLD/ABORT", "UNKNOWN 永不 ALLOW"],
                    ["Execution", "经授权策略", "命令与遥测", "权限/互锁缺失 → HOLD"],
                    ["Evidence Return", "结果、异常、哈希", "可追溯回写", "不得覆盖旧裁决"],
                ],
                [4.0, 6.5, 7.3, 8.0],
            )
        elif idx == 9:
            add_docx_table(doc, [["角色", "主入口", "交付", "红线"]] + ROLE_ROWS, [4.2, 6.0, 8.5, 7.1])
        docx_page_break(doc)

    doc.add_heading("10 · 六条工程规则与真值纪律", level=1)
    add_docx_paragraph(
        doc,
        "规则用于防止局部成功覆盖系统级失败、候选资产污染冻结基线，以及视觉质量或摘要冒充科学证据。"
    )
    add_docx_table(doc, [["#", "绝对禁止", "为什么"]] + RULE_ROWS, [1.3, 7.7, 16.8])
    doc.add_heading("真值冲突处理", level=2)
    add_docx_table(doc, [["层级", "来源", "权威"]] + TRUTH_ROWS, [3.0, 9.5, 13.3])
    add_docx_status(
        doc,
        "铁律",
        "测试 PASS ≠ Gate PASS；文件存在 ≠ 系统闭环；静态渲染 ≠ 原生运动；仿真 PASS ≠ 飞行验证。",
    )
    docx_page_break(doc)

    add_docx_chapter(
        doc,
        "附录 A · 研究证据与限定语",
        "每项数值与裁决都必须携带适用域、参数卡和 claim limit。",
        "Figure_10_Research_Evidence_Snapshot.png",
        "Evidence spine established",
        "硬件参数、柔性参数、控制集成与机械接口仍含 PROVISIONAL / REPEAT / HOLD。",
    )
    add_docx_table(doc, [["模块", "裁决/状态", "关键数值", "限定语"]] + RESEARCH_ROWS, [3.4, 8.6, 7.0, 6.8])
    docx_page_break(doc)

    doc.add_heading("附录 B · 溯源、范围与声明", level=1)
    add_docx_paragraph(
        doc,
        "本书根据本地仓库当前证据整理，不产生新的仿真、机械或飞行结论。任务说明中的 40_research/ "
        "在当前 REORG04 八域结构中不存在；研究事实源映射到 10_research/。"
    )
    add_docx_table(
        doc,
        [
            ["类别", "主要控制源"],
            ["入驻导航", "PROJECT_ONBOARDING_PACKAGE/README_NEW_MEMBER.md；01–07；PROJECT_TIMELINE.md"],
            ["B5.1", str(B51_GATE_PATH.relative_to(ROOT)).replace("\\", "/")],
            ["B5.1R1 Phase 0", str(B51R1_GATE_PATH.relative_to(ROOT)).replace("\\", "/")],
            ["Phase 1", "AUTHORIZATION + BASELINE_LOCK + RECHECK + TRADE + H10 + T005"],
            ["真值索引", "PROJECT_ONBOARDING_PACKAGE/PROJECT_TRUTH_INDEX.json"],
        ],
        [5.2, 20.6],
    )
    add_docx_bullets(
        doc,
        [
            "全部机械图像来自项目真实资产；未使用生成式 AI 伪造机械结构照片或 CAD。",
            "Figure 08 为工程概念示意，已标注 CONCEPTUAL ONLY / Future Work。",
            "若本书与机器 Gate JSON 冲突，以机器 Gate JSON 为准。",
        ],
    )
    doc.core_properties.title = f"{TITLE} · {CN_TITLE}"
    doc.core_properties.subject = "Project research rationale and status inventory"
    doc.core_properties.author = "Space Embodied Robot Project"
    doc.core_properties.comments = (
        "Design preset: compact_reference_guide; cover pattern: customer_pack; "
        "A4 landscape override requested by user."
    )
    doc.save(str(DOCX_PATH))


def md_table(rows: Sequence[Sequence[object]]) -> str:
    safe_rows = [[str(cell).replace("|", "\\|").replace("\n", "<br>") for cell in row] for row in rows]
    lines = [
        "| " + " | ".join(safe_rows[0]) + " |",
        "| " + " | ".join(["---"] * len(safe_rows[0])) + " |",
    ]
    lines.extend("| " + " | ".join(row) + " |" for row in safe_rows[1:])
    return "\n".join(lines)


def build_markdown(b51: dict, phase0: dict, phase1: dict, truth_summary: str) -> None:
    gate_rows = [["Gate", "机器状态原文", "工程解释"]]
    for key, value in b51["gates"].items():
        gate_rows.append([key, value["status"], GATE_INTERPRETATION[key]])
    phase_rows = [
        ["对象", "当前状态", "严格解释"],
        ["人工授权", phase1["authorization"], "仅允许 fail-closed 范围内执行"],
        ["父级裁决", b51["final_verdict"], "unchanged；G2/G3/G4 未撤销"],
        ["Phase 0", phase0["final_verdict"], "保留 measurement HOLD"],
        ["Baseline lock", phase1["baseline_lock"], "哈希/隔离锁定，不是几何验收"],
        ["Recheck", phase1["recheck"], "仅证明无 protected baseline drift"],
        ["接口权衡", phase1["trade"], "NO_DOWNSELECT"],
        ["H10", phase1["h10"], "0/28 closed"],
        ["T005", phase1["t005"], "A/B/C 均 NOT_RUN"],
    ]
    parts = [
        f"# {TITLE}\n\n## {CN_TITLE}\n\n{SUBTITLE} · {VERSION}",
        "![项目封面](../FIGURES/Cover_Hero.png)",
        (
            "> **当前机器裁决：`B51_REVISE_INTERFACE_COLLISION`。** "
            "任务追踪标签 `B5.1_REVISE_INTERFACE_COLLISION` 仅用于本任务核对。"
            "本书是导航层，不产生新的 Gate 裁决。"
        ),
        "## 阅读地图",
        "\n".join(
            f"{idx}. {title}"
            for idx, title in enumerate(
                [
                    "研究思路：从捕获到稳定",
                    "12U 航天器系统构成",
                    "B601 机械臂：几何、状态与权威",
                    "数字线程",
                    "B5.1 Gate Dashboard",
                    "问题图谱：H10 / G3 / H9",
                    "B5.2 / B5.1R1 Phase 1 路线图",
                    "Future Work：Physics-Gated Embodied Loop",
                    "团队角色与接口",
                    "六条工程规则与真值纪律",
                ],
                start=1,
            )
        ),
        "## 执行摘要",
        (
            "项目研究自由漂浮服务星抓取翻滚非合作目标后，系统是否仍能稳定、是否超出执行器资源、"
            "是否激发柔性结构，并把这些结果前置为抓取策略约束。动力学证据脊柱已建立；"
            "机械接口与原生运动是控制性阻塞；具身智能属于 Future Work。"
        ),
        md_table(
            [
                ["指标", "当前值", "含义"],
                ["捕获后残余角速度", "3.06°/s", "捕获不等于消旋"],
                ["组合体角动量", "3.65 N·m·s = 12×轮组容量", "150 kg 碎片需推力器"],
                ["臂致基座姿态扰动", "19.20°", "自由漂浮耦合不可忽略"],
                ["柔性激振放大", "≈92×", "LIMITED；参数含占位"],
                ["接口闭合", "H10 0/28；8 unacceptable", "机械几何未闭环"],
            ]
        ),
        f"真值索引复核：{truth_summary}。",
        "## 01 · 研究思路：从捕获到稳定",
        "![图 1](../FIGURES/Figure_01_System_Overview.png)",
        FIGURE_CAPTIONS["Figure_01_System_Overview.png"],
        (
            "sim_06 表明 3°/s 碎片捕获后仍有 3.06°/s；sim_08 表明 |Hc|=3.65 N·m·s，"
            "相当于轮组容量的 12×。因此策略必须同时考虑抓取点、时机、消旋资源与后续稳定。"
        ),
        "## 02 · 12U 航天器系统构成",
        "![图 2](../FIGURES/Figure_02_Spacecraft_Composition.png)",
        FIGURE_CAPTIONS["Figure_02_Spacecraft_Composition.png"],
        md_table([["对象", "事实", "状态", "边界"]] + SPACECRAFT_ROWS),
        "## 03 · B601 机械臂：几何、状态与权威",
        "![图 3](../FIGURES/Figure_03_B601_Structure_States.png)",
        FIGURE_CAPTIONS["Figure_03_B601_Structure_States.png"],
        (
            "accepted URDF 是唯一动力学权威：质量 `4.6955559493429862 kg`，拓扑 "
            "`6R + 1 fixed + 2P`。vendor STEP 只提供几何参考；静态视图不构成原生运动证据。"
        ),
        "## 04 · 数字线程",
        "![图 4](../FIGURES/Figure_04_Digital_Thread.png)",
        FIGURE_CAPTIONS["Figure_04_Digital_Thread.png"],
        md_table([["层级", "控制源", "使用规则"]] + TRUTH_ROWS),
        "## 05 · B5.1 Gate Dashboard",
        "![图 5](../FIGURES/Figure_05_Gate_Status.png)",
        FIGURE_CAPTIONS["Figure_05_Gate_Status.png"],
        md_table(gate_rows),
        (
            "**Claim limits:** `NOT_COMPLETE` · `NOT_FLIGHT_READY` · "
            "`NOT_MANUFACTURING_READY` · `NO_LAUNCH_QUALIFICATION`。"
        ),
        "## 06 · 问题图谱：H10 / G3 / H9",
        "![图 9](../FIGURES/Figure_09_Problem_Map.png)",
        FIGURE_CAPTIONS["Figure_09_Problem_Map.png"],
        md_table([["问题", "当前状态", "证据", "关闭标准"]] + PROBLEM_ROWS),
        "## 07 · B5.2 / B5.1R1 Phase 1 路线图",
        "![图 6](../FIGURES/Figure_06_B52_Roadmap.png)",
        FIGURE_CAPTIONS["Figure_06_B52_Roadmap.png"],
        (
            "当前执行上限：`PHASE1_IN_PROGRESS_FAIL_CLOSED`。人工授权只允许隔离返工，"
            "不升级父级 B51 Gate，也不等于机器验收。"
        ),
        md_table(phase_rows),
        (
            "Gate 顺序：Master Skeleton V2 → Adapter A/B/C → 完整原生 6R+1F+2P → "
            "H10 28/28 → T005-A/B/C → 冻结 G4 → 重裁 G2/G3/G4 → 准入 G5/G6。"
        ),
        "## 08 · Future Work：Physics-Gated Embodied Loop",
        "![图 8](../FIGURES/Figure_08_Future_Embodied_Loop.png)",
        FIGURE_CAPTIONS["Figure_08_Future_Embodied_Loop.png"],
        (
            "状态：`PLANNED_NOT_AUTHORIZED`。视觉数据集、VLA、Physics Tool、Isaac 闭环、"
            "训练与硬件执行均未实现。本图为 `CONCEPTUAL ONLY`。"
        ),
        "## 09 · 团队角色与接口",
        "![图 7](../FIGURES/Figure_07_Team_Roles.png)",
        FIGURE_CAPTIONS["Figure_07_Team_Roles.png"],
        md_table([["角色", "主入口", "交付", "红线"]] + ROLE_ROWS),
        "## 10 · 六条工程规则与真值纪律",
        md_table([["#", "绝对禁止", "为什么"]] + RULE_ROWS),
        "## 附录 A · 研究证据与限定语",
        "![图 10](../FIGURES/Figure_10_Research_Evidence_Snapshot.png)",
        FIGURE_CAPTIONS["Figure_10_Research_Evidence_Snapshot.png"],
        md_table([["模块", "裁决/状态", "关键数值", "限定语"]] + RESEARCH_ROWS),
        "## 附录 B · 溯源、范围与声明",
        (
            "任务说明中的 `40_research/` 在当前 REORG04 八域结构中不存在；研究事实源映射到 "
            "`10_research/`。全部机械图像来自项目真实资产，未使用生成式 AI 伪造机械结构照片或 CAD。"
        ),
        (
            "若本书与机器 Gate JSON 冲突，以机器 Gate JSON 为准。B5.2 是计划标签；"
            "当前仓库执行域是 B5.1R1 Phase 1 isolated candidate。"
        ),
    ]
    MD_PATH.write_text("\n\n".join(parts) + "\n", encoding="utf-8")


def build_source_register(source_paths: Sequence[Path], truth_summary: str) -> None:
    rows = [["文件", "SHA-256"]]
    for path in source_paths:
        rows.append([str(path.relative_to(ROOT)).replace("\\", "/"), sha256(path)])
    content = [
        "# Source Register",
        "",
        "本登记表记录成书直接使用的控制源。导航包只做重组，不覆盖这些文件。",
        "",
        f"- PROJECT_TRUTH_INDEX 核验：{truth_summary}",
        "- 任务说明中的 `40_research/` 映射为当前 REORG04 的 `10_research/`。",
        "- 机械图像来自本地真实项目资产；Future Work 图为明确标注的工程概念示意。",
        "",
        md_table(rows),
        "",
    ]
    INPUTS_PATH.write_text("\n".join(content), encoding="utf-8")


def build_generation_log(page_count: int, truth_summary: str) -> None:
    outputs = [PDF_PATH, DOCX_PATH, MD_PATH]
    lines = [
        "# Generation Log",
        "",
        f"- generated_utc: `{datetime.now(timezone.utc).isoformat()}`",
        "- task: `PROJECT_ONBOARDING_VISUAL_PACKAGE_V1.0`",
        "- document_design_preset: `compact_reference_guide`",
        "- cover_pattern: `customer_pack`",
        "- page_override: `A4 landscape`（用户任务指定）",
        "- PDF engine: `ReportLab Platypus / BaseDocTemplate / PageTemplate / TableOfContents`",
        "- DOCX engine: `python-docx`",
        "- PDF fonts: `Microsoft YaHei / Microsoft YaHei Bold`",
        f"- PDF page_count: `{page_count}`",
        f"- truth_index_verification: `{truth_summary}`",
        "- real_mechanical_images_only: `true`",
        "- conceptual_future_work_labeled: `true`",
        "- current_claim_ceiling: `PHASE1_IN_PROGRESS_FAIL_CLOSED`",
        "",
        "## Outputs",
        "",
    ]
    for path in outputs:
        lines.append(
            f"- `{path.relative_to(ROOT).as_posix()}` · bytes `{path.stat().st_size}` · sha256 `{sha256(path)}`"
        )
    lines.extend(
        [
            "",
            "## Truth note",
            "",
            "- Task tracking alias: `B5.1_REVISE_INTERFACE_COLLISION`.",
            "- Canonical machine verdict: `B51_REVISE_INTERFACE_COLLISION`.",
            "- Human Phase 1 authorization does not supersede the parent machine verdict.",
            "",
        ]
    )
    LOG_PATH.write_text("\n".join(lines), encoding="utf-8")


def collect_phase1_state() -> dict[str, str]:
    auth_text = PHASE1_AUTH_PATH.read_text(encoding="utf-8")
    authorization = "UNKNOWN"
    for line in auth_text.splitlines():
        if line.startswith("authorization_status:"):
            authorization = line.split(":", 1)[1].strip()
            break
    baseline = load_json(PHASE1_BASELINE_LOCK_PATH)
    recheck = load_json(PHASE1_RECHECK_PATH)
    trade = load_json(PHASE1_TRADE_PATH)
    h10 = load_json(PHASE1_H10_PATH)
    t005 = load_json(PHASE1_T005_PATH)
    return {
        "authorization": authorization,
        "claim_ceiling": "PHASE1_IN_PROGRESS_FAIL_CLOSED",
        "baseline_lock": baseline["status"],
        "recheck": recheck["status"],
        "trade": trade["status"],
        "h10": h10["status"],
        "t005": t005["status"],
    }


def main() -> None:
    ensure_dirs()
    b51 = load_json(B51_GATE_PATH)
    phase0 = load_json(B51R1_GATE_PATH)
    phase1 = collect_phase1_state()
    checked, declared, mismatches = verify_truth_index()
    truth_summary = (
        f"{checked}/{declared} MATCH"
        if not mismatches
        else f"{checked}/{declared} checked; mismatches={len(mismatches)}"
    )
    if mismatches:
        raise RuntimeError("Truth index mismatch: " + "; ".join(mismatches[:10]))

    source_paths = [
        ONBOARDING / "README_NEW_MEMBER.md",
        ONBOARDING / "NEW_MEMBER_BRIEFING.md",
        ONBOARDING / "01_PROJECT_OVERVIEW.md",
        ONBOARDING / "02_SPACECRAFT_ARCHITECTURE.md",
        ONBOARDING / "03_B601_MANIPULATOR.md",
        ONBOARDING / "04_B51_STATUS.md",
        ONBOARDING / "05_NEXT_PHASE_PLAN.md",
        ONBOARDING / "06_TEAM_TASK_ASSIGNMENT.md",
        ONBOARDING / "07_ENGINEERING_RULES.md",
        ONBOARDING / "PROJECT_TIMELINE.md",
        TRUTH_INDEX_PATH,
        B51_GATE_PATH,
        B51R1_GATE_PATH,
        PHASE1_AUTH_PATH,
        PHASE1_BASELINE_LOCK_PATH,
        PHASE1_RECHECK_PATH,
        PHASE1_TRADE_PATH,
        PHASE1_H10_PATH,
        PHASE1_T005_PATH,
    ]
    build_source_register(source_paths, truth_summary)
    build_markdown(b51, phase0, phase1, truth_summary)
    build_docx(b51, phase0, phase1, truth_summary)
    page_count = build_pdf(b51, phase0, phase1, truth_summary)
    build_generation_log(page_count, truth_summary)
    print(
        json.dumps(
            {
                "pdf": str(PDF_PATH),
                "docx": str(DOCX_PATH),
                "markdown": str(MD_PATH),
                "pages": page_count,
                "truth_index": truth_summary,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()





