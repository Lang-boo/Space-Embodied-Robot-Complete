from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "PROJECT_ONBOARDING_VISUAL_PACKAGE"
ASSETS = PACKAGE / "ASSETS"
FIGURES = PACKAGE / "FIGURES"
INPUT_PACKAGE = ROOT / "PROJECT_ONBOARDING_PACKAGE"

FONT_REGULAR = Path(r"C:\Windows\Fonts\msyh.ttc")
FONT_BOLD = Path(r"C:\Windows\Fonts\msyhbd.ttc")

NAVY = "#0B2545"
BLUE = "#1F4D78"
CYAN = "#2F8FA3"
TEAL = "#0E8A6A"
GREEN = "#238A57"
AMBER = "#D97706"
RED = "#B42318"
GRAY = "#667085"
MID_GRAY = "#98A2B3"
LIGHT = "#F3F6F8"
PALE_BLUE = "#EAF2F8"
PALE_GREEN = "#EAF7F0"
PALE_AMBER = "#FFF4E5"
PALE_RED = "#FDECEC"
WHITE = "#FFFFFF"
INK = "#182230"


ASSET_SOURCES = {
    "spacecraft_v22_native_iso_stowed.png": (
        ROOT / "20_engineering/cad/Space_Embodied_Robot_CAD_V2_2_NATIVE/views/v01_iso_stowed.png",
        "V2.2 NATIVE frozen CAD-derived view; stowed configuration persistence only.",
    ),
    "spacecraft_v22_full_assembly.png": (
        ROOT / "20_engineering/cad/Space_Embodied_Robot_CAD_V2_2/100_Mechanical_Continuation/snapshots/full_assembly_isometric_20260726T125048Z.png",
        "V2.2 engineering assembly snapshot; layout/reference use only.",
    ),
    "b601_vendor_q0.png": (
        ROOT / "20_engineering/cad/Space_Embodied_Robot_CAD_V2_2/130_B601_Vendor_CAD_Direct_Integration_03/views/v02_arm_q0_iso.png",
        "Vendor B601 geometry rendered at q0 reference; q0 is not an approved launch-stow vector.",
    ),
    "b601_vendor_stow.png": (
        ROOT / "20_engineering/cad/Space_Embodied_Robot_CAD_V2_2/130_B601_Vendor_CAD_Direct_Integration_03/views/v01_arm_stow_iso.png",
        "Vendor B601 geometry rendered at STOW reference; candidate/reference only.",
    ),
    "b601_state_deployed.png": (
        ROOT / "20_engineering/cad/Space_Embodied_Robot_CAD_V2_2/130_B601_Vendor_CAD_Direct_Integration_03/views/v06_state_deployed_iso.png",
        "Static deployed context with vendor arm; not continuous-motion evidence.",
    ),
    "b601_integrated_stowed.png": (
        ROOT / "20_engineering/cad/Space_Embodied_Robot_CAD_V2_2/130_B601_Vendor_CAD_Direct_Integration_03/views/v03_state_stowed_iso.png",
        "Static spacecraft-plus-vendor-arm stowed context; interface and stow qualification remain HOLD.",
    ),
    "mount_and_frames_evidence.png": (
        ROOT / "40_evidence/artifacts/visualization/figures/fig_v04_mount_and_frames.png",
        "Existing project frame/mount evidence visualization.",
    ),
    "sim10_feasibility_map.png": (
        ROOT / "30_simulation/sim_10_mission_feasibility/results/sim_10_F1_feasibility_map.png",
        "sim_10 mission-feasibility result image; rigid-body/resource assumptions, FLEX=UNKNOWN.",
    ),
    "sim11_coupled_scene_A1.png": (
        ROOT / "30_simulation/sim_11_coupled_dynamics/results/sim_11_scene_A1.png",
        "sim_11 coupled-dynamics A1 result; provisional flexible/contact parameters apply.",
    ),
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_BOLD if bold else FONT_REGULAR), size=size)


def tokenize(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9_./:+×°%<>=\-]+|\s+|.", text)


def wrap_px(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    lines: list[str] = []
    for raw_line in text.splitlines() or [""]:
        if not raw_line:
            lines.append("")
            continue
        current = ""
        for token in tokenize(raw_line):
            trial = current + token
            width = draw.textbbox((0, 0), trial, font=fnt)[2]
            if current and width > max_width:
                lines.append(current.rstrip())
                current = token.lstrip()
            else:
                current = trial
        if current or not lines:
            lines.append(current.rstrip())
    return lines


def multiline(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    text: str,
    fnt: ImageFont.FreeTypeFont,
    fill: str = INK,
    align: str = "left",
    spacing: int = 8,
    valign: str = "top",
) -> tuple[int, int]:
    x0, y0, x1, y1 = box
    lines = wrap_px(draw, text, fnt, x1 - x0)
    line_height = int(fnt.size * 1.25)
    total_height = len(lines) * line_height + max(0, len(lines) - 1) * spacing
    if valign == "center":
        y = y0 + max(0, (y1 - y0 - total_height) // 2)
    elif valign == "bottom":
        y = y1 - total_height
    else:
        y = y0
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=fnt)
        width = bbox[2] - bbox[0]
        if align == "center":
            x = x0 + (x1 - x0 - width) // 2
        elif align == "right":
            x = x1 - width
        else:
            x = x0
        draw.text((x, y), line, font=fnt, fill=fill)
        y += line_height + spacing
    return len(lines), total_height


def rounded_card(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    fill: str = WHITE,
    outline: str = "#D0D5DD",
    width: int = 3,
    radius: int = 24,
) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def chip(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    label: str,
    fill: str,
    text_fill: str = WHITE,
    pad_x: int = 18,
    pad_y: int = 9,
    fnt: ImageFont.FreeTypeFont | None = None,
) -> tuple[int, int, int, int]:
    fnt = fnt or font(28, True)
    bbox = draw.textbbox((0, 0), label, font=fnt)
    width = bbox[2] - bbox[0] + 2 * pad_x
    height = bbox[3] - bbox[1] + 2 * pad_y
    x, y = xy
    draw.rounded_rectangle((x, y, x + width, y + height), radius=height // 2, fill=fill)
    draw.text((x + pad_x, y + pad_y - bbox[1]), label, font=fnt, fill=text_fill)
    return (x, y, x + width, y + height)


def arrow(
    draw: ImageDraw.ImageDraw,
    start: tuple[int, int],
    end: tuple[int, int],
    fill: str = BLUE,
    width: int = 10,
    head: int = 24,
) -> None:
    draw.line((start, end), fill=fill, width=width)
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    tip = end
    base = (end[0] - ux * head, end[1] - uy * head)
    left = (base[0] + px * head * 0.55, base[1] + py * head * 0.55)
    right = (base[0] - px * head * 0.55, base[1] - py * head * 0.55)
    draw.polygon((tip, left, right), fill=fill)


def paste_contain(canvas: Image.Image, source: Path, box: tuple[int, int, int, int], bg: str = WHITE) -> None:
    x0, y0, x1, y1 = box
    target_w, target_h = x1 - x0, y1 - y0
    image = Image.open(source).convert("RGBA")
    image.thumbnail((target_w, target_h), Image.Resampling.LANCZOS)
    panel = Image.new("RGBA", (target_w, target_h), bg)
    panel.alpha_composite(image, ((target_w - image.width) // 2, (target_h - image.height) // 2))
    canvas.paste(panel.convert("RGB"), (x0, y0))


def header(draw: ImageDraw.ImageDraw, title: str, subtitle: str, figure_no: str | None = None) -> None:
    draw.rectangle((0, 0, 2200, 146), fill=NAVY)
    if figure_no:
        chip(draw, (56, 42), figure_no, CYAN, fnt=font(28, True))
        title_x = 260
    else:
        title_x = 60
    draw.text((title_x, 30), title, font=font(48, True), fill=WHITE)
    draw.text((title_x, 92), subtitle, font=font(25), fill="#C9D8E8")


def footer(draw: ImageDraw.ImageDraw, source: str, note: str = "Engineering evidence only · no manufacturing or flight release") -> None:
    draw.line((58, 1132, 2142, 1132), fill="#D0D5DD", width=2)
    draw.text((60, 1148), f"Source: {source}", font=font(19), fill=GRAY)
    bbox = draw.textbbox((0, 0), note, font=font(19, True))
    draw.text((2140 - (bbox[2] - bbox[0]), 1148), note, font=font(19, True), fill=RED)


def prepare_assets() -> list[dict[str, str | int]]:
    ASSETS.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, str | int]] = []
    for name, (source, usage) in ASSET_SOURCES.items():
        if not source.exists():
            raise FileNotFoundError(source)
        target = ASSETS / name
        shutil.copy2(source, target)
        rows.append(
            {
                "asset_file": name,
                "source_path": str(source.relative_to(ROOT)).replace("\\", "/"),
                "sha256": sha256_file(target),
                "bytes": target.stat().st_size,
                "usage_limit": usage,
            }
        )
    with (ASSETS / "ASSET_MANIFEST.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return rows


def make_cover_hero() -> Path:
    canvas = Image.new("RGB", (2200, 1100), NAVY)
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((38, 38, 2162, 1062), radius=36, fill="#102F52", outline="#4B6B8E", width=3)
    paste_contain(canvas, ASSETS / "spacecraft_v22_full_assembly.png", (70, 80, 1370, 940), bg=WHITE)
    paste_contain(canvas, ASSETS / "b601_vendor_q0.png", (1410, 80, 2130, 940), bg=WHITE)
    draw.rectangle((70, 940, 1370, 1026), fill="#EAF2F8")
    draw.rectangle((1410, 940, 2130, 1026), fill="#EAF2F8")
    draw.text((96, 958), "V2.2 engineering assembly snapshot", font=font(28, True), fill=NAVY)
    draw.text((1436, 958), "B601 vendor geometry · q0 reference", font=font(25, True), fill=NAVY)
    chip(draw, (92, 98), "REAL PROJECT ASSET", TEAL, fnt=font(22, True))
    chip(draw, (1432, 98), "VENDOR GEOMETRY", BLUE, fnt=font(22, True))
    out = FIGURES / "Cover_Hero.png"
    canvas.save(out, quality=95)
    return out


def make_figure_1() -> Path:
    canvas = Image.new("RGB", (2200, 1200), WHITE)
    draw = ImageDraw.Draw(canvas)
    header(draw, "研究主线：在接触前预见“抓住后稳不稳”", "非合作目标 → 物理约束 → 工程与安全裁决 → 预见式抓取", "FIGURE 01")
    nodes = [
        (60, 250, 400, 560, "01", "非合作旋转目标", "无配合接口\n残余角速度\n抓取点与时机未知", PALE_BLUE, BLUE),
        (500, 250, 840, 560, "02", "捕获 ≠ 消旋", "sim_06：3°/s\n捕获后仍为 3.06°/s", PALE_RED, RED),
        (940, 250, 1280, 560, "03", "动力学约束", "角动量账本\n接触带宽\n柔性耦合\n执行器容量", PALE_AMBER, AMBER),
        (1380, 250, 1720, 560, "04", "工程 + SAFE", "机械接口与运动链\nfail-closed Gate\nUNKNOWN 永不 ALLOW", PALE_GREEN, TEAL),
        (1820, 250, 2140, 560, "05", "预见式具身抓取", "先判断任务可行域\n再选择策略与抓取\n不做事后抢救", PALE_BLUE, BLUE),
    ]
    for x0, y0, x1, y1, num, title, body, bg, accent in nodes:
        rounded_card(draw, (x0, y0, x1, y1), fill=bg, outline=accent, width=5)
        chip(draw, (x0 + 24, y0 + 22), num, accent, fnt=font(22, True))
        multiline(draw, (x0 + 28, y0 + 100, x1 - 28, y0 + 170), title, font(34, True), fill=NAVY, align="center")
        multiline(draw, (x0 + 28, y0 + 184, x1 - 28, y1 - 18), body, font(21), fill=INK, align="center", valign="center", spacing=3)
    for left, right in zip(nodes[:-1], nodes[1:]):
        arrow(draw, (left[2] + 18, 405), (right[0] - 18, 405), fill=BLUE, width=9)

    pillars = [
        ("动力学工具", "sim_10 可行域\nsim_12 策略证明集", TEAL),
        ("机械设计", "B601 / 12U 接口\n当前 G2 FAIL", RED),
        ("安全裁决", "SAFE-00 47/47 PASS\nPENDING_REVIEW", AMBER),
        ("具身智能", "Physics-Gated Agent\nFuture Work", GRAY),
    ]
    for idx, (title, body, accent) in enumerate(pillars):
        x0 = 160 + idx * 510
        rounded_card(draw, (x0, 700, x0 + 440, 1030), fill=WHITE, outline=accent, width=4)
        draw.rectangle((x0, 700, x0 + 440, 770), fill=accent)
        multiline(draw, (x0 + 20, 712, x0 + 420, 760), title, font(30, True), fill=WHITE, align="center", valign="center")
        multiline(draw, (x0 + 28, 800, x0 + 412, 992), body, font(26), fill=INK, align="center", valign="center")
    footer(draw, "PROJECT_ONBOARDING_PACKAGE/01_PROJECT_OVERVIEW.md; sim_06/sim_10/sim_12/SAFE-00 Gate evidence")
    out = FIGURES / "Figure_01_System_Overview.png"
    canvas.save(out)
    return out


def make_figure_2() -> Path:
    canvas = Image.new("RGB", (2200, 1200), WHITE)
    draw = ImageDraw.Draw(canvas)
    header(draw, "12U 级服务航天器组成", "基于 V2.2 工程截图的视觉导航；不修改 CAD、不构成部署器合规", "FIGURE 02")
    rounded_card(draw, (56, 190, 1450, 1090), fill=WHITE, outline="#CAD6E2", width=3)
    paste_contain(canvas, ASSETS / "spacecraft_v22_full_assembly.png", (80, 220, 1425, 1030), bg=WHITE)
    markers = [
        ((475, 535), "1", BLUE),
        ((210, 775), "2", TEAL),
        ((1050, 650), "3", AMBER),
        ((620, 330), "4", CYAN),
    ]
    for (x, y), label, color in markers:
        draw.ellipse((x - 28, y - 28, x + 28, y + 28), fill=color, outline=WHITE, width=4)
        bbox = draw.textbbox((0, 0), label, font=font(28, True))
        draw.text((x - (bbox[2] - bbox[0]) / 2, y - 20), label, font=font(28, True), fill=WHITE)
    labels = [
        ("1", "Service bus", "平台主结构与三舱职责语义已建立；真实设备、质量、热接口仍 HOLD。", BLUE),
        ("2", "Solar wing", "双侧下置书页式布局；收拢宽度 238.3 mm > 226.3 mm，负结果保留。", TEAL),
        ("3", "Manipulator interface", "B601 安装区与参考包络存在；孔位、紧固件、材料、预紧与资格仍 HOLD。", AMBER),
        ("4", "Payload area", "任务载荷/视觉区域为工程责任区；设备选型与签署尚未闭合。", CYAN),
    ]
    for idx, (num, title, body, color) in enumerate(labels):
        y0 = 190 + idx * 210
        rounded_card(draw, (1510, y0, 2142, y0 + 180), fill=LIGHT, outline=color, width=4)
        chip(draw, (1532, y0 + 24), num, color, fnt=font(23, True))
        draw.text((1600, y0 + 27), title, font=font(31, True), fill=NAVY)
        multiline(draw, (1534, y0 + 82, 2114, y0 + 160), body, font(22), fill=INK)
    draw.text((92, 1046), "视觉标号仅帮助定位，源几何未被改写。V2.2 图像不是制造、飞行或部署器合规证明。", font=font(22, True), fill=RED)
    footer(draw, "20_engineering/cad/Space_Embodied_Robot_CAD_V2_2/.../full_assembly_isometric_20260726T125048Z.png")
    out = FIGURES / "Figure_02_Spacecraft_Composition.png"
    canvas.save(out)
    return out


def make_figure_3() -> Path:
    canvas = Image.new("RGB", (2200, 1200), WHITE)
    draw = ImageDraw.Draw(canvas)
    header(draw, "B601 机械臂：真实 vendor 几何与工程状态视图", "q0 / STOW / 展开 / 整星安装均为静态证据；不替代完整 6R+2P 原生运动验证", "FIGURE 03")
    panels = [
        (60, 190, 760, 720, "b601_vendor_q0.png", "A · vendor 几何 / q0", "q0 参考；不是获批发射收拢向量", BLUE),
        (800, 190, 1450, 720, "b601_vendor_stow.png", "B · STOW reference", "静态参考；物理约束与释放接口 HOLD", AMBER),
        (1490, 190, 2140, 720, "b601_state_deployed.png", "C · DEPLOYED context", "静态场景；不是连续运动或净空证据", TEAL),
        (60, 760, 1040, 1080, "b601_integrated_stowed.png", "D · 安装到航天器", "候选集成上下文；H10/G3/G4 未闭合", RED),
        (1080, 760, 2140, 1080, "mount_and_frames_evidence.png", "E · 安装与坐标映射", "accepted 输入链；物理接口与 CAD↔URDF 全拓扑仍 HOLD", CYAN),
    ]
    for x0, y0, x1, y1, asset, title, note, accent in panels:
        rounded_card(draw, (x0, y0, x1, y1), fill=WHITE, outline=accent, width=4)
        image_h = (y1 - y0) - 118
        paste_contain(canvas, ASSETS / asset, (x0 + 12, y0 + 12, x1 - 12, y0 + image_h), bg=WHITE)
        draw.rectangle((x0 + 4, y0 + image_h, x1 - 4, y1 - 4), fill=LIGHT)
        draw.text((x0 + 22, y0 + image_h + 15), title, font=font(25, True), fill=NAVY)
        multiline(draw, (x0 + 22, y0 + image_h + 55, x1 - 22, y1 - 14), note, font(18), fill=RED if accent == RED else GRAY)
    footer(draw, "V2.2 vendor-direct-integration views; 40_evidence mount/frame visualization")
    out = FIGURES / "Figure_03_B601_Structure_States.png"
    canvas.save(out)
    return out


def make_figure_4() -> Path:
    canvas = Image.new("RGB", (2200, 1200), WHITE)
    draw = ImageDraw.Draw(canvas)
    header(draw, "数字线程：格式链与真值方向", "CAD → STEP → accepted URDF → MuJoCo → Isaac Sim → Embodied Agent", "FIGURE 04")
    names = [
        ("CAD", "工程候选\nG2/G3/G4 HOLD", AMBER, PALE_AMBER),
        ("STEP", "交换几何\n无状态/质量授权", BLUE, PALE_BLUE),
        ("URDF", "ACCEPTED\n动力学唯一权威", GREEN, PALE_GREEN),
        ("MuJoCo", "MJCF\nPLANNED", GRAY, LIGHT),
        ("Isaac Sim", "USD\nPLANNED", GRAY, LIGHT),
        ("Agent", "Physics-Gated\nPLANNED", GRAY, LIGHT),
    ]
    y0, y1 = 250, 560
    for idx, (title, body, accent, bg) in enumerate(names):
        x0 = 55 + idx * 360
        x1 = x0 + 300
        rounded_card(draw, (x0, y0, x1, y1), fill=bg, outline=accent, width=5)
        draw.text((x0 + 28, y0 + 48), title, font=font(37, True), fill=NAVY)
        multiline(draw, (x0 + 28, y0 + 128, x1 - 28, y1 - 28), body, font(24), fill=accent, align="center", valign="center")
        if idx < len(names) - 1:
            arrow(draw, (x1 + 12, 405), (x1 + 48, 405), fill=BLUE, width=8)
    draw.text((62, 620), "工作流方向（文件与模型投影）", font=font(25, True), fill=BLUE)
    arrow(draw, (80, 680), (2110, 680), fill=BLUE, width=8)
    draw.text((62, 725), "权威方向（不得反向覆盖 accepted URDF）", font=font(25, True), fill=RED)
    arrow(draw, (1120, 785), (300, 785), fill=RED, width=8)
    layers = [
        ("L0 · 动力学真值", "accepted URDF：质量、拓扑、关节与限位", GREEN),
        ("L1 · 工程 CAD", "V2.2 冻结基线 + B5.1R1 隔离候选；视觉质量不得替代动力学质量", AMBER),
        ("L2 · 仿真模型", "MuJoCo / Isaac Sim / 场景与 Agent 只能从受控真值单向派生", BLUE),
    ]
    for idx, (title, body, accent) in enumerate(layers):
        x0 = 80 + idx * 700
        rounded_card(draw, (x0, 865, x0 + 640, 1070), fill=WHITE, outline=accent, width=4)
        draw.text((x0 + 24, 890), title, font=font(28, True), fill=accent)
        multiline(draw, (x0 + 24, 948, x0 + 616, 1045), body, font(21), fill=INK)
    footer(draw, "B51_GATE.json G7; accepted arm_b601_v1.urdf; 05_NEXT_PHASE_PLAN.md Task 4")
    out = FIGURES / "Figure_04_Digital_Thread.png"
    canvas.save(out)
    return out


def make_figure_5(gate: dict) -> Path:
    canvas = Image.new("RGB", (2200, 1200), WHITE)
    draw = ImageDraw.Draw(canvas)
    header(draw, "B5.1 Gate Dashboard", "所有状态逐字来自 B51_GATE.json；G2 为控制性失败", "FIGURE 05")
    rounded_card(draw, (60, 180, 2140, 300), fill=PALE_RED, outline=RED, width=5)
    draw.text((92, 206), "FINAL VERDICT", font=font(25, True), fill=RED)
    draw.text((360, 202), gate["final_verdict"], font=font(39, True), fill=NAVY)
    draw.text((1405, 216), "NOT COMPLETE · NOT FLIGHT READY · NOT MANUFACTURING READY", font=font(17, True), fill=RED)
    statuses = [(key, value["status"]) for key, value in gate["gates"].items()]
    for idx, (key, status) in enumerate(statuses):
        row = idx // 4
        col = idx % 4
        x0 = 60 + col * 520
        y0 = 350 + row * 335
        if status == "PASS":
            accent, bg = GREEN, PALE_GREEN
        elif status.startswith("FAIL"):
            accent, bg = RED, PALE_RED
        else:
            accent, bg = AMBER, PALE_AMBER
        rounded_card(draw, (x0, y0, x0 + 470, y0 + 285), fill=bg, outline=accent, width=5)
        chip(draw, (x0 + 24, y0 + 22), key, accent, fnt=font(24, True))
        display_status = status.replace("_", "_ ")
        status_size = 18 if len(status) < 36 else 15
        multiline(
            draw,
            (x0 + 24, y0 + 78, x0 + 446, y0 + 207),
            display_status,
            font(status_size, True),
            fill=accent,
            align="center",
            valign="center",
            spacing=1,
        )
        detail = {
            "G0": "baseline containment only",
            "G1": "H9 / Mode A-B human decision",
            "G2": "28 open · 8 unacceptable collisions",
            "G3": "no accepted 6R · 2P/limits missing",
            "G4": "physical restraint/release not closed",
            "G5": "continuous clearance not run",
            "G6": "structural analysis not run",
            "G7": "CAD↔URDF/digital thread partial",
        }[key]
        multiline(draw, (x0 + 28, y0 + 218, x0 + 442, y0 + 268), detail, font(18), fill=INK, align="center")
    footer(draw, "20_engineering/cad/B5_1_B601_interface_closure_candidate/07_VERIFICATION/B51_GATE.json")
    out = FIGURES / "Figure_05_Gate_Status.png"
    canvas.save(out)
    return out


def make_figure_6() -> Path:
    canvas = Image.new("RGB", (2200, 1200), WHITE)
    draw = ImageDraw.Draw(canvas)
    header(draw, "B5.2 路线图", "规划标签 B5.2 与 B5.1R1 Phase 1 指向同一批闭环工作", "FIGURE 06")
    rounded_card(draw, (60, 180, 2140, 300), fill=PALE_AMBER, outline=AMBER, width=4)
    draw.text((90, 205), "CURRENT CONTROL STATE", font=font(24, True), fill=AMBER)
    multiline(
        draw,
        (520, 198, 2110, 282),
        "Parent = B51_REVISE_INTERFACE_COLLISION · Phase 0 machine verdict retains measurement HOLD · 2026-07-29 human authorization record is fail-closed",
        font(24, True),
        fill=NAVY,
        valign="center",
    )
    tasks = [
        ("TASK 1", "Interface Closure", "Master Skeleton V2\nAdapter A/B/C\nH10 28/28 closure", RED),
        ("TASK 2", "Articulated B601", "native 6R + 1F + 2P\nzero / sign / limit mates\nT005-A/B/C", AMBER),
        ("TASK 3", "Stow Restraint", "G07 / G08 / HDRM\nDOF allocation\nrelease interlock", AMBER),
        ("TASK 4", "Digital Thread", "CAD → STEP → URDF\nMJCF / USD contracts\ntraceable export", BLUE),
    ]
    for idx, (kicker, title, body, accent) in enumerate(tasks):
        x0 = 75 + idx * 525
        rounded_card(draw, (x0, 410, x0 + 455, 800), fill=WHITE, outline=accent, width=5)
        chip(draw, (x0 + 26, 438), kicker, accent, fnt=font(22, True))
        multiline(draw, (x0 + 24, 515, x0 + 431, 590), title, font(32, True), fill=NAVY, align="center")
        multiline(draw, (x0 + 34, 620, x0 + 421, 755), body, font(24), fill=INK, align="center", valign="center")
        if idx < len(tasks) - 1:
            arrow(draw, (x0 + 470, 605), (x0 + 510, 605), fill=BLUE, width=8)
    gates = [
        "G2: 28/28 closed; unacceptable=0",
        "G3: accepted native motion + limits",
        "G4: restraint/release frozen",
        "Only then: G5 clearance / G6 structures",
    ]
    for idx, text in enumerate(gates):
        x0 = 85 + idx * 525
        rounded_card(draw, (x0, 870, x0 + 435, 1040), fill=LIGHT, outline="#C4CFDA", width=3)
        multiline(draw, (x0 + 22, 892, x0 + 413, 1018), text, font(21, True), fill=RED if idx == 0 else NAVY, align="center", valign="center")
    footer(draw, "PROJECT_ONBOARDING_PACKAGE/05_NEXT_PHASE_PLAN.md; B51R1_PHASE1_AUTHORIZATION.yaml")
    out = FIGURES / "Figure_06_B52_Roadmap.png"
    canvas.save(out)
    return out


def make_figure_7() -> Path:
    canvas = Image.new("RGB", (2200, 1200), WHITE)
    draw = ImageDraw.Draw(canvas)
    header(draw, "新成员角色地图", "四个角色通过冻结接口与证据包协作，不共同改写同一基线", "FIGURE 07")
    roles = [
        ("ROLE A", "Mechanical CAD", "Adapter / Stow / B601 CAD", "第一周：只读核对基线与授权边界", RED),
        ("ROLE B", "Simulation", "URDF / MuJoCo / Isaac Sim", "第一周：复现 sim_05；不得反改 URDF", BLUE),
        ("ROLE C", "Dynamics", "sim_10 / sim_11 / sim_12 / SAFE", "第一周：复现 Gate；保留 PROVISIONAL", TEAL),
        ("ROLE D", "Embodied AI", "Vision / Dataset / Agent", "第一周：读协议；当前无训练任务", GRAY),
    ]
    for idx, (role, title, body, week, accent) in enumerate(roles):
        x0 = 65 + idx * 530
        rounded_card(draw, (x0, 220, x0 + 470, 790), fill=WHITE, outline=accent, width=5)
        chip(draw, (x0 + 28, 250), role, accent, fnt=font(22, True))
        multiline(draw, (x0 + 28, 345, x0 + 442, 430), title, font(34, True), fill=NAVY, align="center")
        multiline(draw, (x0 + 34, 470, x0 + 436, 570), body, font(25), fill=INK, align="center", valign="center")
        draw.line((x0 + 45, 620, x0 + 425, 620), fill="#D0D5DD", width=3)
        multiline(draw, (x0 + 34, 655, x0 + 436, 755), week, font(22), fill=accent, align="center", valign="center")
    draw.text((80, 865), "冻结接口交付链", font=font(30, True), fill=NAVY)
    chain = [
        ("A", "Geometry + frames", RED),
        ("B", "URDF projection", BLUE),
        ("C", "Physics gates", TEAL),
        ("D", "Candidate actions", GRAY),
        ("SAFE", "EXECUTE / MODIFY / ABORT / WAIT", AMBER),
    ]
    x = 80
    for idx, (label, body, accent) in enumerate(chain):
        rounded_card(draw, (x, 930, x + 350, 1060), fill=LIGHT, outline=accent, width=4)
        chip(draw, (x + 18, 948), label, accent, fnt=font(19, True))
        multiline(draw, (x + 95, 945, x + 332, 1045), body, font(18), fill=INK, valign="center")
        if idx < len(chain) - 1:
            arrow(draw, (x + 360, 995), (x + 400, 995), fill=BLUE, width=7)
        x += 420
    footer(draw, "PROJECT_ONBOARDING_PACKAGE/06_TEAM_TASK_ASSIGNMENT.md")
    out = FIGURES / "Figure_07_Team_Roles.png"
    canvas.save(out)
    return out


def make_figure_8() -> Path:
    canvas = Image.new("RGB", (2200, 1200), WHITE)
    draw = ImageDraw.Draw(canvas)
    header(draw, "未来具身智能闭环", "FUTURE WORK · 当前未实现、未训练、未授权执行", "FIGURE 08")
    chip(draw, (60, 185), "FUTURE WORK", GRAY, fnt=font(30, True))
    nodes = [
        ("Vision", "视觉输入\nPLANNED", GRAY),
        ("Pose Estimation", "位姿估计\nPLANNED", GRAY),
        ("Physics Tool", "动力学工具接口\nDRAFT / PLANNED", GRAY),
        ("SAFE", "SAFE-00 exists\nAgent integration PLANNED", AMBER),
        ("Planner", "候选策略\nPLANNED", GRAY),
        ("Manipulator", "执行前须经 Gate\nNo direct torque output", RED),
    ]
    y0, y1 = 370, 690
    for idx, (title, body, accent) in enumerate(nodes):
        x0 = 55 + idx * 360
        rounded_card(draw, (x0, y0, x0 + 300, y1), fill=LIGHT if accent == GRAY else WHITE, outline=accent, width=5)
        multiline(draw, (x0 + 20, y0 + 52, x0 + 280, y0 + 125), title, font(29, True), fill=NAVY, align="center")
        multiline(draw, (x0 + 24, y0 + 155, x0 + 276, y1 - 30), body, font(22), fill=accent, align="center", valign="center")
        if idx < len(nodes) - 1:
            arrow(draw, (x0 + 310, 530), (x0 + 350, 530), fill=BLUE, width=8)
    arrow(draw, (2000, 735), (2000, 900), fill=BLUE, width=8)
    arrow(draw, (2000, 900), (200, 900), fill=BLUE, width=8)
    arrow(draw, (200, 900), (200, 735), fill=BLUE, width=8)
    draw.text((730, 850), "Observation / evidence feedback", font=font(26, True), fill=BLUE)
    rounded_card(draw, (160, 965, 2040, 1080), fill=PALE_RED, outline=RED, width=4)
    multiline(
        draw,
        (195, 985, 2005, 1065),
        "当前允许的最高表述：Physics-Gated Agent 规划冻结；VLA 协议草案；视觉数据集与训练管线未实现。任何“智能已上线”或直接输出力矩/推进器命令的说法均不成立。",
        font(23, True),
        fill=RED,
        align="center",
        valign="center",
    )
    footer(draw, "10_research/space_embodied_robotics/physics_gated_agent_plan.md; PROJECT_ONBOARDING_PACKAGE")
    out = FIGURES / "Figure_08_Future_Embodied_Loop.png"
    canvas.save(out)
    return out


def make_figure_9() -> Path:
    canvas = Image.new("RGB", (2200, 1200), WHITE)
    draw = ImageDraw.Draw(canvas)
    header(draw, "当前最大问题：H10 / G3 / H9", "三类阻塞相互关联，但任何一项的局部修复都不能覆盖其他 Gate", "FIGURE 09")
    cards = [
        (60, 210, 720, 1080, "H10 · 接口碰撞", RED, PALE_RED),
        (770, 210, 1430, 1080, "G3 · 运动链", AMBER, PALE_AMBER),
        (1480, 210, 2140, 1080, "H9 · 包络分支", BLUE, PALE_BLUE),
    ]
    for x0, y0, x1, y1, title, accent, bg in cards:
        rounded_card(draw, (x0, y0, x1, y1), fill=bg, outline=accent, width=5)
        draw.text((x0 + 30, y0 + 30), title, font=font(34, True), fill=accent)

    # H10 conceptual cross-section, explicitly marked as conceptual.
    draw.rectangle((140, 390, 620, 760), fill="#EEF1F5", outline=NAVY, width=4)
    draw.rectangle((210, 450, 330, 700), fill="#A7B5C4", outline=NAVY, width=3)
    draw.rectangle((360, 450, 475, 700), fill="#D9E1E8", outline=GRAY, width=3)
    draw.rectangle((475, 450, 515, 700), fill="#F7CFA8", outline=AMBER, width=3)
    draw.line((270, 400, 270, 735), fill=GREEN, width=8)
    draw.line((420, 400, 420, 735), fill=RED, width=8)
    draw.text((170, 785), "canonical center |101.65| mm", font=font(20, True), fill=GREEN)
    draw.text((170, 825), "legacy center |105.65| mm", font=font(20, True), fill=RED)
    draw.text((170, 865), "Δ = 4.0 mm · panel layer = 3.0 mm", font=font(20, True), fill=AMBER)
    chip(draw, (145, 325), "CONCEPTUAL ONLY", RED, fnt=font(18, True))
    multiline(draw, (105, 915, 680, 1035), "28/28 OPEN · 8 UNACCEPTABLE_COLLISION\n无本地 H10 碰撞截图，故使用数值驱动工程示意图。", font(22, True), fill=RED, align="center")

    multiline(draw, (820, 390, 1380, 560), "无 accepted 全 6R 原生运行", font(30, True), fill=AMBER, align="center", valign="center")
    items = [
        "2P 夹爪：NOT_IMPLEMENTED",
        "native limit mates：missing",
        "T005：首个随机位形后失败",
        "T003：diagnostic only / engineering credit none",
    ]
    y = 600
    for text in items:
        rounded_card(draw, (840, y, 1360, y + 88), fill=WHITE, outline=AMBER, width=3)
        multiline(draw, (860, y + 12, 1340, y + 76), text, font(21), fill=INK, align="center", valign="center")
        y += 105

    multiline(draw, (1530, 380, 2090, 520), "Mode A / Mode B\n需要人工裁决", font(32, True), fill=BLUE, align="center", valign="center")
    rounded_card(draw, (1550, 600, 2070, 740), fill=WHITE, outline=BLUE, width=3)
    multiline(draw, (1570, 620, 2050, 720), "G1 = HOLD_HUMAN_DECISION_REQUIRED", font(22, True), fill=BLUE, align="center", valign="center")
    rounded_card(draw, (1550, 790, 2070, 930), fill=WHITE, outline=BLUE, width=3)
    multiline(draw, (1570, 810, 2050, 910), "25° clocking 仅对 B5.1 工程候选批准", font(22), fill=INK, align="center", valign="center")
    multiline(draw, (1530, 965, 2090, 1035), "不得静默选择分支，不得用 H9 决策覆盖 G2/G3/G4。", font(21, True), fill=RED, align="center")
    footer(draw, "B51_GATE.json; B51_CANONICAL_INTERFACE_BREP_AUDIT.json; B51R1 Phase 0 causality audit")
    out = FIGURES / "Figure_09_Problem_Map.png"
    canvas.save(out)
    return out


def make_figure_10() -> Path:
    canvas = Image.new("RGB", (2200, 1200), WHITE)
    draw = ImageDraw.Draw(canvas)
    header(draw, "研究证据快照", "动力学证据脊柱已建立，但限定条件、REPEAT 与 PROVISIONAL 必须同屏", "FIGURE 10")
    rounded_card(draw, (60, 185, 1450, 690), fill=WHITE, outline=BLUE, width=4)
    paste_contain(canvas, ASSETS / "sim10_feasibility_map.png", (82, 205, 1428, 650), bg=WHITE)
    draw.text((90, 655), "sim_10 · SIM10_GATES_PASS · rigid-body/resource assumptions · FLEX=UNKNOWN", font=font(20, True), fill=BLUE)
    rounded_card(draw, (60, 735, 1000, 1085), fill=WHITE, outline=TEAL, width=4)
    paste_contain(canvas, ASSETS / "sim11_coupled_scene_A1.png", (82, 753, 475, 1060), bg=WHITE)
    multiline(
        draw,
        (510, 780, 970, 1040),
        "sim_11\nSIM11_GATES_PASS_WITH_\nPROVISIONAL_PARAMS\nT_c = 20 ms nominal (PROVISIONAL)\nflexible-panel parameters include placeholders",
        font(21),
        fill=INK,
        valign="center",
    )
    metrics = [
        ("3.06°/s", "捕获后残余角速度", RED),
        ("3.65 N·m·s", "组合体角动量", AMBER),
        ("12×", "相对轮组容量", RED),
        ("19.20°", "臂致基座姿态扰动峰值", TEAL),
        ("≈92×", "点捕获 vs 刚性锁定", AMBER),
        ("WAVE1_REPEAT", "控制集成有效负结果", RED),
    ]
    for idx, (metric, label, accent) in enumerate(metrics):
        col = idx % 2
        row = idx // 2
        x0 = 1510 + col * 325
        y0 = 200 + row * 285
        rounded_card(draw, (x0, y0, x0 + 285, y0 + 235), fill=LIGHT, outline=accent, width=4)
        multiline(draw, (x0 + 14, y0 + 42, x0 + 271, y0 + 105), metric, font(28, True), fill=accent, align="center")
        multiline(draw, (x0 + 18, y0 + 130, x0 + 267, y0 + 210), label, font(19), fill=INK, align="center", valign="center")
    footer(draw, "sim_05/06/07/08/10/11/12; SAFE-00; Wave1 Gate records")
    out = FIGURES / "Figure_10_Research_Evidence_Snapshot.png"
    canvas.save(out)
    return out


def main() -> list[Path]:
    prepare_assets()
    with (ROOT / "20_engineering/cad/B5_1_B601_interface_closure_candidate/07_VERIFICATION/B51_GATE.json").open(
        "r", encoding="utf-8"
    ) as handle:
        gate = json.load(handle)
    outputs = [
        make_cover_hero(),
        make_figure_1(),
        make_figure_2(),
        make_figure_3(),
        make_figure_4(),
        make_figure_5(gate),
        make_figure_6(),
        make_figure_7(),
        make_figure_8(),
        make_figure_9(),
        make_figure_10(),
    ]
    return outputs


if __name__ == "__main__":
    for generated in main():
        print(generated)




