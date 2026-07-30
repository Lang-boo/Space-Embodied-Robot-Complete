"""参考工程本地语料索引：许可证、规模、HEAD、可复用点。

治理要求（沿用项目第三方纪律）：
- 每个仓库必须登记 LICENSE 正文首行与判定，未识别一律 UNKNOWN_LICENSE
- UNKNOWN/受限许可 → 只允许"文字借鉴/结构参考"，禁止几何或代码直接并入交付
- 本目录在项目 Git 之外，不随项目提交
"""
from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r"F:/space_robotics_references")
NOW = datetime.now(timezone.utc).isoformat()

# 用户 2026-07-28 指定的对位关系（该仓库补哪个缺口）
PURPOSE = {
    "SpaceDyn": ("V1 浮动基座动力学 / GJM 交叉验证",
                  "Umetani–Yoshida 方程作者本人实现（MATLAB 工具箱 + C++）；"
                  "GJM 文献缺口的参考实现补偿"),
    "SpaceDyn_python": ("V1 对照阅读",
                         "Tohoku 原版 MATLAB 的 Python 移植（WIP），供 agent 做 Python 侧对照"),
    "MATLAB_space_debri_capturing_sim": ("V2 接触捕获",
                                          "同实验室基于 SpaceDyn 的 2D/3D 碎片捕获仿真；"
                                          "含逆运动学、接触力计算与接触判定；阻抗匹配层结构参考"),
    "SPART": ("V1 GJM 互证 / RNS 控制器参考",
               "移动基座多体建模与控制工具箱，原生吃 URDF；输出运动学、微分运动学"
               "（几何 Jacobian 及其时间导数）、广义惯量与对流惯量矩阵、浮动基座正逆动力学；"
               "含零反作用/期望反作用机动控制器与 URDF 教程"),
    "spaceros_demos": ("工程组织方式参考",
                        "Canadarm2 + MoveIt2 规划演示；价值在'大型空间机械臂 URDF+仿真+规划'"
                        "的规范工程组织，非动力学（其基座固定于 ISS）"),
    "space_robotics_bench": ("V4 VLA 数据生成 / Isaac Sim 脚手架",
                              "基于 Isaac Sim 的空间机器人环境与任务集，支持数千并行实例；"
                              "含完整 peg_in_hole 装配序列、RL 基线与 sim-to-real 案例"),
    "EXUDYN": ("V3 ANCF 交叉求解器 / e15 解锁",
                "Gerstmayr 本人维护的开源 Python 多体库，原生 ANCF 梁单元；"
                "e15 的死结是'交叉求解器验证从未跑过'，本库即第二求解器；"
                "理论文档带 ANCF 完整推导与文献列表"),
    "oresat_structure": ("12U 质量清单构成逻辑",
                          "全开源 CubeSat；取子系统质量清单的构成逻辑与真实数量级，"
                          "**不取几何**（12U 包络以 Cal Poly CDS 为准）"),
}

LICENSE_HINTS = [
    ("MIT", "MIT License"), ("BSD-3", "BSD 3-Clause"), ("BSD-2", "BSD 2-Clause"),
    ("Apache-2.0", "Apache License"),
    ("LGPL-3", "GNU LESSER GENERAL PUBLIC"),      # 必须先于 GPL 判定
    ("GPL-3", "GNU GENERAL PUBLIC LICENSE"),
    ("MPL-2.0", "Mozilla Public License"),
    ("CERN-OHL", "CERN Open Hardware"), ("CC-BY", "Creative Commons"),
    ("EXUDYN-GENERAL-BSD-LIKE", "EXUDYN General License"),
]

# 许可证 → 项目内允许用途（fail-closed：未识别一律最严）
USE_POLICY = {
    "MIT": "CODE_REUSE_WITH_NOTICE",
    "BSD-3": "CODE_REUSE_WITH_NOTICE",
    "BSD-2": "CODE_REUSE_WITH_NOTICE",
    "Apache-2.0": "CODE_REUSE_WITH_NOTICE",
    "EXUDYN-GENERAL-BSD-LIKE": "CODE_REUSE_WITH_NOTICE（BSD 式，须保留版权声明与免责）",
    "LGPL-3": "AS_INDEPENDENT_TOOL_ONLY（可运行并引用其数值结果；"
               "**不得把其源码并入本项目交付**，否则触发 copyleft）",
    "GPL-3": "AS_INDEPENDENT_TOOL_ONLY（同上，且更严）",
    "UNKNOWN_LICENSE": "TEXT_AND_METHOD_REFERENCE_ONLY（无许可=默认保留全部权利；"
                        "只可阅读理解方法，禁止复制代码/数据进入交付）",
    "UNRECOGNISED_TEXT": "TEXT_AND_METHOD_REFERENCE_ONLY（人工复核前从严）",
}


def detect_license(d: Path):
    for pat in ("LICENSE*", "COPYING*", "License*", "licence*"):
        for f in d.glob(pat):
            if f.is_file():
                try:
                    head = f.read_text(encoding="utf-8", errors="ignore")[:4000]
                except OSError:
                    continue
                for tag, marker in LICENSE_HINTS:
                    if marker.lower() in head.lower():
                        return {"file": f.name, "detected": tag,
                                "first_line": head.strip().splitlines()[0][:100]}
                return {"file": f.name, "detected": "UNRECOGNISED_TEXT",
                        "first_line": head.strip().splitlines()[0][:100]}
    return {"file": None, "detected": "UNKNOWN_LICENSE",
            "first_line": None}


def git(d: Path, *args):
    try:
        return subprocess.run(["git", "-C", str(d), *args], capture_output=True,
                              text=True, timeout=60).stdout.strip()
    except Exception:
        return ""


def dir_stats(d: Path):
    n, b = 0, 0
    for p in d.rglob("*"):
        if p.is_file() and ".git" not in p.parts:
            n += 1
            try:
                b += p.stat().st_size
            except OSError:
                pass
    return n, round(b / 1048576, 1)


def main():
    repos = []
    for d in sorted(ROOT.iterdir()):
        if not d.is_dir() or d.name.startswith("_"):
            continue
        n, mb = dir_stats(d)
        lic = detect_license(d)
        gap, note = PURPOSE.get(d.name, ("UNSPECIFIED", ""))
        repos.append({
            "name": d.name, "path": str(d),
            "remote": git(d, "config", "--get", "remote.origin.url"),
            "head_sha": git(d, "rev-parse", "HEAD"),
            "head_date": git(d, "log", "-1", "--format=%cI"),
            "shallow": (d / ".git" / "shallow").exists(),
            "files": n, "size_mb": mb,
            "license": lic,
            "gap_addressed": gap, "reuse_note": note,
            "allowed_use": USE_POLICY.get(lic["detected"],
                                          "TEXT_AND_METHOD_REFERENCE_ONLY"),
            "summary_md": (d / "SUMMARY.md").exists(),
        })
    idx = {"index_id": "SPACE_ROBOTICS_REFERENCE_CORPUS", "generated_utc": NOW,
           "root": str(ROOT),
           "governance": [
               "本目录在项目 Git 之外，不随项目提交",
               "UNKNOWN/未识别许可 → 仅文字与结构借鉴，禁止代码或几何并入交付",
               "任何数值若进入项目参数表，必须带 provenance 标签并注明本仓库 HEAD",
               "第三方几何一律不参与项目质量/惯量权威"],
           "repo_count": len(repos), "repos": repos}
    (ROOT / "REFERENCE_INDEX.json").write_text(
        json.dumps(idx, ensure_ascii=False, indent=2), encoding="utf-8")
    for r in repos:
        print(f"{r['name']:34s} {r['license']['detected']:18s} "
              f"{r['files']:6d} files {r['size_mb']:8.1f} MB  "
              f"{'SUMMARY✓' if r['summary_md'] else 'SUMMARY✗'}")
    print(f"\ntotal repos: {len(repos)}")


if __name__ == "__main__":
    main()
