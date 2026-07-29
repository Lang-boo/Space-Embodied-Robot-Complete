# -*- coding: utf-8 -*-
"""
PROJECT_ONBOARDING_VISUAL_PACKAGE_V1.0 — 自动生成工程图 fig01..fig08
风格: NASA 工程报告 / 设计评审; 状态词严格来自真值文件:
  - B51_GATE.json (G0-G7, B51_REVISE_INTERFACE_COLLISION)
  - arm_b601_v1.urdf (joint1..6 revolute, gripper_joint fixed, gripper_joint1/2 prismatic, 4.6955559493429862 kg)
运行: cd SOURCE && python make_figures.py  (输出到 ../FIGURES/)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle

# ---------- 中文字体 ----------
for cand in [r"C:/Windows/Fonts/msyh.ttc", r"C:/Windows/Fonts/simhei.ttf"]:
    if os.path.exists(cand):
        font_manager.fontManager.addfont(cand)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=cand).get_name()
        break
plt.rcParams["axes.unicode_minus"] = False

# ---------- 风格常量 ----------
NAVY = "#0B3D91"
INK = "#1a1a2e"
C_PASS = "#2E7D32"
C_HOLD = "#F9A825"
C_FAIL = "#C62828"
C_PLAN = "#616161"
BOX_EC = "#43536b"
FIGDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "FIGURES")
os.makedirs(FIGDIR, exist_ok=True)

STATUS_COLOR = {"PASS": C_PASS, "HOLD": C_HOLD, "FAIL": C_FAIL, "PLANNED": C_PLAN,
                "PROVISIONAL": C_HOLD, "CONTRACT_ONLY": C_HOLD, "PENDING_REVIEW": C_HOLD}


def new_canvas(title, subtitle=""):
    fig = plt.figure(figsize=(12, 7), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 120)
    ax.set_ylim(0, 70)
    ax.axis("off")
    # 标题条
    ax.add_patch(FancyBboxPatch((0, 62), 120, 8, boxstyle="square,pad=0", fc=NAVY, ec="none"))
    ax.text(3, 66, title, fontsize=17, fontweight="bold", color="white", va="center")
    if subtitle:
        ax.text(117, 66, subtitle, fontsize=9.5, color="#cfe0ff", va="center", ha="right")
    ax.text(117.5, 0.8, "状态以机器 Gate JSON 为准", fontsize=7.5, color="#888888", ha="right")
    return fig, ax


def box(ax, x, y, w, h, title, lines=None, fc="white", ec=BOX_EC, tag=None, tag_color=None,
        title_fs=10.5, line_fs=8.5, title_color=INK, lw=1.4):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.35,rounding_size=0.9",
                                fc=fc, ec=ec, lw=lw))
    ty = y + h - 2.2 if lines else y + h / 2
    if tag:  # 缎带式状态签: 骑跨框体顶边居中, 标题下移避让
        tc = tag_color or C_PLAN
        ax.add_patch(FancyBboxPatch((x + w / 2 - 7, y + h - 1.2), 14, 2.8,
                                    boxstyle="round,pad=0.2,rounding_size=0.6", fc=tc, ec="none"))
        ax.text(x + w / 2, y + h + 0.2, tag, fontsize=7.2, color="white", ha="center",
                va="center", fontweight="bold")
        ty -= 2.6
    ax.text(x + w / 2, ty, title, fontsize=title_fs, fontweight="bold", color=title_color,
            ha="center", va="center")
    if lines:
        for i, ln in enumerate(lines):
            ax.text(x + w / 2, ty - 2.6 - i * 2.2, ln, fontsize=line_fs, color="#333333",
                    ha="center", va="center")


def arrow(ax, x1, y1, x2, y2, color=NAVY, lw=2.0, style="-|>", ms=14):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=ms,
                                 color=color, lw=lw))


def legend(ax, x=2.5, y=2.2, items=(("PASS/accepted", C_PASS), ("HOLD/PROVISIONAL", C_HOLD),
                                    ("FAIL", C_FAIL), ("PLANNED", C_PLAN))):
    for i, (lab, col) in enumerate(items):
        ax.add_patch(FancyBboxPatch((x + i * 21, y), 2.6, 1.7, boxstyle="square,pad=0.1",
                                    fc=col, ec="none"))
        ax.text(x + i * 21 + 3.4, y + 0.85, lab, fontsize=7.5, color="#444444", va="center")


def save(fig, name):
    path = os.path.join(FIGDIR, name)
    fig.savefig(path, dpi=200, facecolor="white")
    plt.close(fig)
    print("wrote", path)


# ================= fig01 系统总体架构 =================
def fig01():
    fig, ax = new_canvas("Figure 1  系统总体架构", "Space Embodied Robot / 任务链")
    chain = [
        ("非合作旋转目标", ["150 kg 碎片 / 22 kg 目标星", "翻滚 · 无配合接口"], None, None),
        ("视觉系统", ["目标识别 / 位姿估计"], "PLANNED", C_PLAN),
        ("任务规划", ["策略选择 sim_12 证明集"], "PLANNED", C_PLAN),
        ("动力学可行性", ["sim_10 可行域 / sim_12", "GATES_PASS"], "PASS", C_PASS),
        ("B601 机械臂", ["6R+1fixed+2P / 4.6956 kg", "原生 6R 验证未完成"], "HOLD", C_HOLD),
        ("接触捕获", ["sim_11 接触带宽 T_c=20ms", "PROVISIONAL 参数"], "PROVISIONAL", C_HOLD),
        ("组合体稳定", ["SAFE-00 47/47 PASS", "PENDING_REVIEW"], "PENDING", C_HOLD),
    ]
    w, h, y0, x0, gap = 14.6, 12.5, 40, 2.6, 2.0
    for i, (t, lines, tag, tc) in enumerate(chain):
        x = x0 + i * (w + gap)
        box(ax, x, y0, w, h, t, lines, tag=tag, tag_color=tc,
            fc="#f7f9fc" if i else "#fdf3e3")
        if i:
            arrow(ax, x - gap - 0.2, y0 + h / 2, x - 0.35, y0 + h / 2)
    # 底部平台框
    box(ax, 14, 14, 92, 13, "12U 自由漂浮服务航天器平台",
        ["V2.2 NATIVE CAD 冻结基线  |  下置书页式太阳翼 + 顶部 B601 收拢走廊",
         "B5.1 裁决: B51_REVISE_INTERFACE_COLLISION —— 接口返工中 (B5.1R1 Phase 1 已授权)",
         "捕获≠消旋: 碎片@3°/s 捕获后 3.06°/s; 150 kg 消旋 |H|=3.65 N·m·s = 12× 轮组容量"],
        fc="#eef3fb", ec=NAVY, title_fs=11.5)
    for i in (1, 3, 4, 5, 6):
        x = x0 + i * (w + gap) + w / 2
        arrow(ax, x, y0 - 0.4, x, 27.4, color="#8aa1c4", lw=1.3, ms=10)
    legend(ax)
    save(fig, "fig01_system_architecture.png")


# ================= fig02 12U 航天器组成示意 =================
def fig02():
    fig, ax = new_canvas("Figure 2  12U 服务航天器组成", "V2.2 冻结构型 · 示意图")
    # CONCEPTUAL ONLY 水印
    ax.text(116, 60.5, "CONCEPTUAL ONLY — 真实几何见 V2.2 CAD 截图", fontsize=9,
            color=C_PLAN, ha="right", style="italic")
    # 太阳翼(下置书页式)
    ax.add_patch(FancyBboxPatch((30, 8), 46, 5, boxstyle="square,pad=0.2", fc="#274e13", ec="#17320b"))
    ax.text(53, 10.5, "Solar wing · 下置书页式太阳翼 (收拢态)", fontsize=9, color="white",
            ha="center", va="center")
    # 主体三舱
    ax.add_patch(FancyBboxPatch((30, 16), 46, 30, boxstyle="square,pad=0.2", fc="#dfe9f7",
                                ec=NAVY, lw=2))
    for xx in (45.3, 60.6):
        ax.plot([xx, xx], [16, 46], color=NAVY, lw=1.2, ls="--")
    ax.text(37.6, 43.5, "前舱", fontsize=9.5, ha="center", color=INK, fontweight="bold")
    ax.text(37.6, 40.5, "前主承载区域", fontsize=8, ha="center", color="#444444")
    ax.text(53, 43.5, "中舱", fontsize=9.5, ha="center", color=INK, fontweight="bold")
    ax.text(53, 40.5, "Service bus · 平台设备", fontsize=8, ha="center", color="#444444")
    ax.text(68.3, 43.5, "后舱", fontsize=9.5, ha="center", color=INK, fontweight="bold")
    ax.text(68.3, 40.5, "后腕部支撑", fontsize=8, ha="center", color="#444444")
    ax.text(53, 30, "12U CubeSat 三舱布局", fontsize=11, ha="center", color=NAVY,
            fontweight="bold")
    ax.text(53, 25.5, "Payload area · 任务载荷区", fontsize=8.5, ha="center", color="#444444")
    # 顶部 B601 收拢走廊
    ax.add_patch(FancyBboxPatch((30, 49), 46, 7, boxstyle="square,pad=0.2", fc="#f6e3c5",
                                ec="#b47818", lw=1.6))
    ax.text(53, 52.5, "Manipulator · 顶部 B601 收拢走廊 (STOW)", fontsize=9, ha="center",
            va="center", color="#7a4d00", fontweight="bold")
    arrow(ax, 53, 56.2, 53, 59.5, color="#b47818")
    ax.text(53, 60.6, "B601 安装区域 (25° clocking)", fontsize=8, ha="center", color="#7a4d00")
    # 状态侧注
    box(ax, 84, 30, 32, 24, "构型状态机 (全部 HOLD)",
        ["STOWED / DEPLOYED_NOMINAL", "L_FAIL / R_FAIL / PARTIAL / SERVICE",
         "state_policy = DIAGNOSTIC_ONLY 级", "G5 连续间隙 = HOLD_NOT_RUN"],
        fc="#fbf7ec", ec=C_HOLD, title_fs=10)
    box(ax, 4, 30, 22, 24, "质量预算",
        ["MASS_BUDGET 当前裁决:", "UNSOURCED_BLOCKED", "旧数值仅为审计快照"],
        fc="#f5f5f5", ec=C_PLAN, title_fs=10)
    legend(ax, y=2.2, items=(("frozen V2.2", C_PASS), ("HOLD", C_HOLD), ("示意", C_PLAN)))
    save(fig, "fig02_spacecraft_composition.png")


# ================= fig03 B601 运动链 =================
def fig03():
    fig, ax = new_canvas("Figure 3  B601 机械臂运动链", "accepted URDF · 唯一动力学权威")
    y = 40
    # 基座
    box(ax, 3, y - 4, 13, 9, "base_link", ["航天器安装接口"], fc="#eef3fb", ec=NAVY)
    x = 22
    s = 10.5
    for i in range(1, 7):
        ax.add_patch(Circle((x, y), 2.5, fc="white", ec=NAVY, lw=2))
        ax.text(x, y, f"J{i}", fontsize=9.5, ha="center", va="center", fontweight="bold",
                color=NAVY)
        ax.text(x, y + 4.2, "revolute", fontsize=7, ha="center", color="#666666")
        ax.text(x, y - 4.6, f"link{i}", fontsize=7.5, ha="center", color="#444444")
        arrow(ax, (16.3 if i == 1 else x - s + 2.6), y, x - 2.9, y, lw=1.6)
        x += s
    # fixed + gripper
    arrow(ax, x - s + 2.6, y, x - 1, y, lw=1.6)
    box(ax, x, y - 4, 14, 9, "gripper_joint", ["fixed → gripper_link"], fc="#f5f5f5",
        ec=C_PLAN, title_fs=9)
    x += 17
    arrow(ax, x - 3, y, x + 0.6, y, lw=1.6)
    box(ax, x + 1, y + 1, 18.5, 7, "gripper_joint1 (P)", ["prismatic → gripper_left"],
        fc="#fdf6e7", ec=C_HOLD, title_fs=8.6)
    box(ax, x + 1, y - 9, 18.5, 7, "gripper_joint2 (P)", ["prismatic → gripper_right"],
        fc="#fdf6e7", ec=C_HOLD, title_fs=8.6)
    # 信息面板
    box(ax, 8, 12, 62, 16, "accepted URDF: arm_b601_v1.urdf",
        ["拓扑: 6R + 1 fixed + 2P     质量: 4.6955559493429862 kg (唯一动力学权威)",
         "来源: reBot B601 vendor STEP 真实几何 (非方块模型)",
         "20_engineering/cad/spacecraft_layout/arm_b601_v1/"],
        fc="#eef3fb", ec=NAVY, title_fs=10.5)
    box(ax, 74, 12, 42, 16, "验证状态",
        ["原生 6R 运动链: HOLD (T005 0/20 位形持久化)", "2P 夹爪: HOLD   原生限位: HOLD",
         "连续运动验证: 未运行"],
        fc="#fdf6e7", ec=C_HOLD, title_fs=10, tag="HOLD", tag_color=C_HOLD)
    legend(ax)
    save(fig, "fig03_b601_structure.png")


# ================= fig04 数字线程 =================
def fig04():
    fig, ax = new_canvas("Figure 4  数字线程 Digital Thread", "CAD → Agent · 三层模型")
    steps = [("CAD", "V2.2 NATIVE 冻结", C_PASS), ("STEP", "部分 candidate", C_HOLD),
             ("URDF", "accepted 权威", C_PASS), ("MuJoCo", "MJCF 未闭合", C_HOLD),
             ("Isaac Sim", "PLANNED", C_PLAN), ("Embodied Agent", "规划冻结", C_PLAN)]
    w, h, y0 = 17, 10, 46
    for i, (t, sub, col) in enumerate(steps):
        x = 2.5 + i * (w + 2.2)
        box(ax, x, y0, w, h, t, [sub], title_fs=10.5)
        ax.add_patch(FancyBboxPatch((x, y0 + h - 1.6), w, 1.6, boxstyle="square,pad=0",
                                    fc=col, ec="none"))
        if i:
            arrow(ax, x - 2.1, y0 + h / 2, x - 0.35, y0 + h / 2)
    lanes = [("L0  动力学真值", "accepted URDF: 4.6955559493429862 kg · 6R+1fixed+2P · 禁改", C_PASS),
             ("L1  工程 CAD", "V2.2 NATIVE 冻结 (Level 0) · B5.1 接口件 = candidate (禁止当作完成)", C_HOLD),
             ("L2  仿真模型", "sim_05/10/12 PASS · sim_11 PROVISIONAL · MJCF/USD = G7 HOLD_PARTIAL_DIGITAL_THREAD", C_HOLD)]
    for i, (t, s, col) in enumerate(lanes):
        yy = 32 - i * 9.5
        box(ax, 6, yy, 108, 7.2, None)
        ax.add_patch(FancyBboxPatch((6, yy), 2.2, 7.2, boxstyle="square,pad=0", fc=col, ec="none"))
        ax.text(10.5, yy + 4.6, t, fontsize=10, fontweight="bold", color=INK, va="center")
        ax.text(10.5, yy + 2.0, s, fontsize=8.3, color="#444444", va="center")
    ax.text(6, 6.5, "规则: 质量只信 L0 URDF; 几何只信 L1 冻结 CAD; L2 结果不得回写 L0/L1。",
            fontsize=9, color=NAVY, fontweight="bold")
    legend(ax, y=2.2)
    save(fig, "fig04_digital_thread.png")


# ================= fig05 B5.1 Gate Dashboard =================
def fig05():
    fig, ax = new_canvas("Figure 5  B5.1 Gate Dashboard", "数据源: B51_GATE.json (2026-07-28)")
    # 总裁决横幅
    ax.add_patch(FancyBboxPatch((20, 54.5), 80, 6, boxstyle="round,pad=0.3,rounding_size=0.8",
                                fc=C_FAIL, ec="none"))
    ax.text(60, 57.5, "总裁决:  B51_REVISE_INTERFACE_COLLISION", fontsize=14,
            fontweight="bold", color="white", ha="center", va="center")
    gates = [
        ("G0", "PASS", "基线保护", C_PASS),
        ("G1", "HOLD_HUMAN_DECISION_REQUIRED", "接口决策需人工", C_HOLD),
        ("G2", "FAIL_GEOMETRY_REDESIGN_REQUIRED", "28 项 H10 全开 / 8 项不可接受碰撞", C_FAIL),
        ("G3", "HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LIMIT_MATES_MISSING", "运动链未闭合", C_HOLD),
        ("G4", "HOLD_PHYSICAL_RESTRAINT_AND_RELEASE_INTERFACE", "HDRM/收拢接口未闭合", C_HOLD),
        ("G5", "HOLD_NOT_RUN", "连续间隙未运行", C_HOLD),
        ("G6", "HOLD_NOT_RUN", "结构分析未运行", C_HOLD),
        ("G7", "HOLD_PARTIAL_DIGITAL_THREAD", "数字线程部分", C_HOLD),
    ]
    w, h = 27, 16.5
    for i, (g, st, desc, col) in enumerate(gates):
        x = 4 + (i % 4) * (w + 1.7)
        y = 33.5 if i < 4 else 14.5
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.35,rounding_size=0.9",
                                    fc="white", ec=col, lw=2.2))
        ax.add_patch(FancyBboxPatch((x, y + h - 1.8), w, 1.8, boxstyle="square,pad=0",
                                    fc=col, ec="none"))
        ax.text(x + w / 2, y + h - 4.6, g, fontsize=13, ha="center", va="center",
                color=INK, fontweight="bold")
        # 按下划线断词换行, 保持裁决字符串逐字完整
        words = st.split("_")
        st_lines, cur = [], ""
        for wd in words:
            trial = (cur + "_" + wd) if cur else wd
            if len(trial) <= 27:
                cur = trial
            else:
                st_lines.append(cur + "_")
                cur = wd
        st_lines.append(cur)
        for k, sl in enumerate(st_lines[:3]):
            ax.text(x + w / 2, y + h - 7.4 - k * 2.0, sl, fontsize=7.4, ha="center",
                    va="center", color=col, fontweight="bold")
        ax.text(x + w / 2, y + 2.2, desc, fontsize=7.8, ha="center", va="center",
                color="#444444")
    ax.text(60, 11.5, "未授权任何 COMPLETE / FLIGHT_READY / MANUFACTURING_READY 声明",
            fontsize=11, ha="center", color=C_FAIL, fontweight="bold")
    ax.text(60, 8.2, "下一 Gate: COMP-PROT-03-A4-B5.1R1-PHASE1-MASTER-SKELETON-V2-AND-NATIVE-REWORK-AUTHORIZATION",
            fontsize=8, ha="center", color="#555555")
    legend(ax, y=2.2)
    save(fig, "fig05_gate_dashboard.png")


# ================= fig06 B5.2 路线图 =================
def fig06():
    fig, ax = new_canvas("Figure 6  下一阶段 B5.2 路线图",
                         "B601 Structural Integration & Articulation Closure")
    box(ax, 2, 46, 24, 11, "当前位置", ["B5.1R1 Phase 1 已授权", "(2026-07-29 启动包)"],
        fc="#fdf6e7", ec=C_HOLD, tag="ACTIVE", tag_color=C_HOLD)
    tasks = [
        ("Task 1  主结构接口重构", ["Master Skeleton V2", "adapter A/B/C 权衡 (39 行空白)", "load path 重建"], "PLANNED", C_PLAN),
        ("Task 2  B601 运动化", ["B601_ARTICULATED_ARM", "6R + 2P + Limit Mate", "q0 / STOW / DEPLOY"], "CONTRACT", C_HOLD),
        ("Task 3  收拢机构", ["elbow / gripper cradle", "HDRM 重设计", "G4 几何冻结前置"], "HOLD", C_HOLD),
        ("Task 4  数字线程", ["CAD→STEP→URDF→MJCF", "→USD", "G7 HOLD_PARTIAL", "_DIGITAL_THREAD"], "PLANNED", C_PLAN),
    ]
    w, h, y0 = 21.0, 15, 42
    for i, (t, lines, tag, tc) in enumerate(tasks):
        x = 29.5 + i * (w + 1.6)
        box(ax, x, y0, w, h, t, lines, fc="#f7f9fc", tag=tag, tag_color=tc, title_fs=9.5)
        arrow(ax, x - (3.3 if i == 0 else 1.45), y0 + h / 2, x - 0.35, y0 + h / 2)
    # DoD
    box(ax, 14, 14, 92, 17, "完成定义 (Definition of Done) — 顺序受 B5.1R1 合同约束",
        ["① Master Skeleton V2 源绑定  ② adapter A/B/C 同证据级权衡  ③ 原生 6R+1fixed+2P 完整运动",
         "④ H10 逐行闭合 (28/28)  ⑤ T005-A/B/C 通过  ⑥ G4 几何与接触/释放架构冻结",
         "⑦ 之后才允许: 连续间隙 (G5) 与结构分析 (G6)"],
        fc="#eef3fb", ec=NAVY, title_fs=10.5)
    arrow(ax, 60, 41.6, 60, 31.4, color="#8aa1c4", lw=1.4)
    ax.text(60, 8.5, "命名说明: 仓库授权线 = B5.1R1; B5.2 为本规划对同一批工作的称呼 — B5.1 并未完成",
            fontsize=8.5, ha="center", color=C_FAIL)
    legend(ax, y=2.2, items=(("ACTIVE", C_HOLD), ("CONTRACT_ONLY", C_HOLD), ("PLANNED", C_PLAN)))
    save(fig, "fig06_b52_roadmap.png")


# ================= fig07 团队分工 =================
def fig07():
    fig, ax = new_canvas("Figure 7  新成员角色地图", "四角色 · 第一周即可上手")
    roles = [
        ("Role A  机械结构设计", "SolidWorks / 结构设计",
         ["负责: Adapter 重构 · Stow restraint · B601 CAD", "入口: 20_engineering/cad/B5_1R1_..._candidate/",
          "第一周: 读 Master Skeleton V2 简报 +", "adapter A/B/C 39 行权衡矩阵"], C_HOLD),
        ("Role B  机器人仿真", "ROS2 / Python",
         ["负责: URDF · Isaac Sim · MuJoCo", "入口: spacecraft_layout/arm_b601_v1/ · 30_simulation/",
          "第一周: 跑通 URDF 只读加载 +", "规划 URDF→MJCF 转换 (禁改 URDF)"], C_PASS),
        ("Role C  动力学研究", "MATLAB / Python",
         ["负责: sim_10 · sim_12 · SAFE-00", "入口: 30_simulation/ 对应胶囊",
          "第一周: 复跑 sim_10 扫描 +", "跟进帆板质量/T_c 占位参数待办"], C_PASS),
        ("Role D  具身智能", "Isaac / RL / VLA",
         ["负责: Vision · Dataset · Agent (全部 PLANNED)", "入口: 10_research/vla/ · space_embodied_robotics/",
          "第一周: 读 Physics-Gated Agent 规划冻结 +", "asm_00 接口预检合同"], C_PLAN),
    ]
    w, h = 55, 21
    for i, (t, skill, lines, col) in enumerate(roles):
        x = 4 + (i % 2) * (w + 3)
        y = 36 if i < 2 else 12
        box(ax, x, y, w, h, t, fc="white", ec=col, lw=2)
        ax.add_patch(FancyBboxPatch((x, y + h - 2.0), w, 2.0, boxstyle="square,pad=0",
                                    fc=col, ec="none"))
        ax.text(x + w / 2, y + h - 4.4, "技能: " + skill, fontsize=8.6, ha="center",
                color="#555555")
        for j, ln in enumerate(lines):
            ax.text(x + 2.5, y + h - 7.4 - j * 2.6, ln, fontsize=8.2, color="#333333",
                    va="center")
    ax.text(60, 7.0, "跨角色接口: 质量以 URDF 为准 · 几何以 V2.2 冻结为准 · 任何人不得单方面修改 Gate 输入",
            fontsize=9.5, ha="center", color=NAVY, fontweight="bold")
    legend(ax, y=2.2, items=(("可立即上手", C_PASS), ("授权线内", C_HOLD), ("PLANNED", C_PLAN)))
    save(fig, "fig07_team_map.png")


# ================= fig08 未来具身智能闭环 =================
def fig08():
    fig, ax = new_canvas("Figure 8  具身智能未来闭环", "FUTURE WORK · 未实现/未授权")
    import numpy as np
    nodes = ["Vision", "Pose\nEstimation", "Physics\nTool", "SAFE", "Planner", "Manipulator"]
    cx, cy, r = 60, 34, 17
    angles = np.linspace(90, 90 - 360, len(nodes), endpoint=False)
    pos = []
    for nd, a in zip(nodes, angles):
        x = cx + r * 1.55 * np.cos(np.radians(a))
        y = cy + r * np.sin(np.radians(a))
        pos.append((x, y))
        box(ax, x - 8.5, y - 3.5, 17, 7, nd, fc="#f5f5f5", ec=C_PLAN, title_fs=9.5,
            title_color=C_PLAN)
    for i in range(len(pos)):
        x1, y1 = pos[i]
        x2, y2 = pos[(i + 1) % len(pos)]
        arrow(ax, x1 + (x2 - x1) * 0.28, y1 + (y2 - y1) * 0.28,
              x1 + (x2 - x1) * 0.72, y1 + (y2 - y1) * 0.72, color="#9e9e9e", lw=1.6)
    ax.text(cx, cy, "FUTURE WORK", fontsize=30, fontweight="bold", color=C_PLAN,
            alpha=0.28, ha="center", va="center", rotation=22)
    ax.text(cx, cy - 7, "闭环全部环节: PLANNED / 未授权", fontsize=10, ha="center",
            color=C_PLAN)
    box(ax, 86, 8, 31, 13, "现状诚实标注",
        ["Physics-Gated Agent: 仅规划冻结", "Vision / Dataset / VLA: 未实现", "禁止写成已实现"],
        fc="#f5f5f5", ec=C_PLAN, title_fs=9.5)
    legend(ax, y=2.2, items=(("PLANNED", C_PLAN),))
    save(fig, "fig08_embodied_loop.png")


if __name__ == "__main__":
    fig01(); fig02(); fig03(); fig04(); fig05(); fig06(); fig07(); fig08()
    print("ALL FIGURES DONE")
