# 面向在轨装配的双臂服务航天器总体设计

**System Design of a Dual-Arm Servicing Spacecraft for In-Orbit Assembly**

[![Baseline](https://img.shields.io/badge/Baseline-S29--R%20(2026--12--29)-0b5fff)](01_project/model_inputs/research_inputs.json)
[![Native CAD](https://img.shields.io/badge/Native%20CAD-SolidWorks%202024-c8102e)](https://github.com/vehiclewaxberry/dual-arm-servicing-spacecraft/releases/tag/s29-r-native-r1)
[![Dynamics](https://img.shields.io/badge/Dynamics-MJCF%20%2F%20URDF%20(Free--Floating)-1f883d)](01_project/model_inputs/README.md)
[![Release](https://img.shields.io/badge/Release-s29--r--native--r1-6f42c1)](https://github.com/vehiclewaxberry/dual-arm-servicing-spacecraft/releases/tag/s29-r-native-r1)
[![License](https://img.shields.io/badge/License-Academic%20%2B%20CERN--OHL--W--2.0-555555)](LICENSE)

---

## 1. 研究定位与核心问题 / Overview

本项目围绕空间机器人学与航天器总体设计的耦合问题展开研究：当两条六自由度机械臂在**自由漂浮（free-floating）航天器**上分别持件、对准、插装并返座时，臂体运动与接触反力会直接激发基座姿态与质心扰动。如何统筹设计**双臂肩根布局、工件存放与锁紧接口、整星质量与惯量分布**，使整星既能完成双臂协同插装任务，又能为后续自由漂浮动力学建模、姿态控制与接触分析提供参数统一、可复核的数字研究平台？

全仓库统一采用 **B2 双臂在轨服务航天器 `S29-R` 数字样机**作为唯一现行研究基线，面向**航天器总体设计、空间机器人学、多体动力学与控制**主线组织工程输入、验证程序、文献索引与原生三维装配。

> **Abstract (EN):** This repository provides the unified **S29-R digital prototype** of the B2 dual-arm on-orbit servicing spacecraft for space robotics, spacecraft system design, free-floating multibody dynamics, and attitude-manipulator control studies. The baseline links symmetric dual 6-DOF manipulator placement, workpiece stowage/insertion interfaces, consistent mass-inertia definitions (`68.413695 kg` predicted / `59.502783 kg` basic), reproducible verification utilities, and full native SolidWorks 2024 assemblies distributed via GitHub Releases.

---

## 2. S29-R 整星基线核心指标 / Platform Specifications

| 维度 | 参数 / 定义 | 依据入口 |
|---|---|---|
| 统一数字样机基线 | `S29-R`（2026-12-29 交付） | [模型输入清单](01_project/model_inputs/research_inputs.json) |
| 整星质量口径 | 含增长名义 `68.413695 kg`；基础对照 `59.502783 kg` | [模型说明](01_project/model_inputs/README.md) |
| 双臂布局与运动学 | 左右对称双 6-DOF 机械臂（对称面 `Y = 200 mm`，臂根间距 `629.168 mm`），每臂配 2 自由度平行夹爪 | [任务与设计依据](01_project/design_basis/README.md) |
| 动力学参考系与模型 | MJCF 自由基座 `CUBE_WORLD`（`T_I_C`）；URDF 根连杆 `CUBE_R2`；21 刚体惯性等价与 20 份显示 STL | [模型与参考工况](20_engineering/dynamics/README.md) |
| 整星原生装配（`B2_MOTION.zip`） | SolidWorks 2024：`B2_S29_MOTION.SLDASM`（1 总装、176 子装配、1,770 零件含 `AX_B2.SLDPRT`） | [装配与配合说明](20_engineering/solidworks/README.md) |
| 工件交接装配（`B2_HANDOFF.zip`） | SolidWorks 2024：`B2_HANDOFF.SLDASM`（1 总装、63 子装配、497 零件，独立解压，560 个同名共享件） | [装配与配合说明](20_engineering/solidworks/README.md) |
| 名义连续双周期任务 | 连续两轮取件 → 插装 → 保持 → 退出 → 返座 → 回停（`4,713,424` 步，回放采样 `11,787` 行） | [参考回放核对](10_research/validation/README.md) |

---

## 3. 仓库结构与阅读导引 / Repository Structure

仓库仅托管经过审阅的公开文档、输入索引、校验与分析工具以及来源说明；本机开发草稿、下载文献原文、厂商资料库与大体积三维二进制文件不直接进入 Git 历史，其中两套完整 SolidWorks 原生装配通过 GitHub Releases 分发。

```text
dual-arm-servicing-spacecraft/
├── 01_project/        # 研究范围、任务与设计依据、S29-R 模型输入清单（35 份 SHA-256）、资料治理规范
├── 10_research/       # 总体设计、自由漂浮动力学、分阶段控制对照、参考回放峰值核对程序
├── 20_engineering/    # SolidWorks 装配与配置指南、动力学工程输入、压缩包只读校验工具
├── 50_literature/     # 空间机器人/总体设计/动力学/控制/验证分类文献导读与 BibTeX 题录
├── 70_tools/          # 分段回放分析、双臂运动学、位姿出图、非支配控制对照及单元测试
├── 80_third_party/    # 21 项第三方开源库与硬件来源索引（上游提交号与许可证线索）
├── CITATION.cff       # 标准学术引用元数据
├── LICENSE            # 本项目原创产出使用许可与第三方互惠条款除外说明
└── NOTICE.md          # 第三方软件、硬件及外形来源与许可说明
```

### 3.1 从总体设计到建模方法

| 顺序 | 核心问题 | 入口 |
|---|---|---|
| 1 | 一次双臂在轨装配任务如何约束整星总体架构与论文结构 | [研究范围与论文结构](01_project/README.md) |
| 2 | 双臂安装、工件取放、返座定位与接口约束如何设计 | [任务与设计依据](01_project/design_basis/README.md) |
| 3 | 如何获取同一构型的质量、质心、惯量、坐标系与单位约定 | [模型输入说明](01_project/model_inputs/README.md) · [35 份输入清单](01_project/model_inputs/research_inputs.json) |
| 4 | 如何分析自由漂浮基座反作用、双臂协同运动与接触阶段 | [自由漂浮动力学方法](01_project/methods/README.md) |

### 3.2 动力学、控制、文献与工具

| 研究目标 | 入口 |
|---|---|
| 了解自由漂浮动力学与姿态控制研究主线 | [研究首页](10_research/README.md) · [总体设计](10_research/spacecraft_design/README.md) · [动力学建模](10_research/dynamics/README.md) · [控制对照](10_research/control/README.md) |
| 查看工程输入、SolidWorks 配置及交付摘要 | [工程目录](20_engineering/README.md) · [SolidWorks 装配](20_engineering/solidworks/README.md) · [动力学输入](20_engineering/dynamics/README.md) · [交付校验](20_engineering/verification/README.md) |
| 检索空间机器人与航天器设计分类文献与 BibTeX | [文献导读首页](50_literature/README.md) · [BibTeX 题录](50_literature/catalog/references.bib) · [阅读指南](50_literature/catalog/reading_guide.csv) |
| 核对回放峰值、运行双臂运动学与控制对比工具 | [参考回放核对](10_research/validation/README.md) · [研究工具箱](70_tools/README.md) |
| 核对第三方对照软件与硬件来源 | [第三方来源说明](80_third_party/README.md) · [来源清单](80_third_party/sources.csv) |

---

## 4. SolidWorks 原生装配发布包 / Native CAD Release (`s29-r-native-r1`)

完整 SolidWorks 2024 原生装配在 **[Release `s29-r-native-r1`](https://github.com/vehiclewaxberry/dual-arm-servicing-spacecraft/releases/tag/s29-r-native-r1)** 的 **Assets** 中以 8 个独立附件提供（GitHub 自动生成的 Source code 压缩包仅包含本仓库文本与代码）：

| 还原装配包 | 顶层装配 | 零件文件 | 子装配 | 原始字节数 | 还原后 SHA-256 |
|---|---|---:|---:|---:|---|
| `B2_MOTION.zip`（由 `.001` + `.002` 拼接） | `B2_S29_MOTION.SLDASM` | 1,770 | 176 | 2,565,317,328 | `45909ea5e3a939c0080cd369bc862c44eb887e7e4c7811049afc0327f138290e` |
| `B2_HANDOFF.zip`（独立交接包） | `B2_HANDOFF.SLDASM` | 497 | 63 | 533,887,335 | `82faa46dfcf2789af7b972270180072fce3a64fc377d7fc0dcac835953c7f8d3` |

- **配置切换**：在 `B2_S29_MOTION.SLDASM` 中，核对全套物理叶件用 `INSPECT`（1,769 件），观察机构活动配合用 `MOVE`（1,493 件），停放态用 `PARK`，基准关系用 `DATUM`。
- **分目录解压**：两包共有 560 个同名同内容文件，请务必保持独立文件夹，不要跨包合并或同时打开两套装配。
- **离线校验与还原**（Python 3.10+ 标准库，将 8 个附件下载到同一空目录后运行；`SHA256SUMS.txt` 的预期 SHA-256 为 `79a70a996c5854246a616f351eafb308bb98183e5194b1822cad33406a218812`）：

```powershell
# 1. 仅离线校验全部 8 项附件及包内 2,508 个原生文件摘要（不占用解压空间）
python -B .\restore_native.py

# 2. 校验、拼接还原完整 ZIP 并分别解压到新建短路径（需预留约 7 GB 空间）
python -B .\restore_native.py --output B2_S29R --extract
```

详细操作与配合尺寸读数说明见 [20_engineering/solidworks/README.md](20_engineering/solidworks/README.md) 与发布页内的 `README_NATIVE_CN.md`。

---

## 5. 快速校验与研究工具 / Reproducibility & Verification

仓库内的核心校验与运动学分析程序仅依赖 **Python 3.10+ 标准库**（仅 `render_pose.py` 出图需可选的 NumPy 与 Matplotlib）：

```bash
# 运行四元数与回放解析合成自测（无需外部交付数据）
python -B 10_research/validation/check_reference.py --self-test

# 运行研究工具单元测试
python -B -m unittest discover -s 70_tools/tests -v

# 持有同版 S29-R 压缩包时，核对原始 ZIP 摘要
python -B 20_engineering/verification/check_archives.py "<B2_MOTION.zip 或交付目录>"

# 持有同版 S29-R 动力学模型与轨迹目录（含 INVENTORY.csv 与 01_model/）时，复核 35 份输入与分段峰值
python -B 10_research/validation/check_reference.py --root "<S29/00_CURRENT>"
python -B 70_tools/replay.py --root "<S29/00_CURRENT>"
```

> **数据获取边界**：[research_inputs.json](01_project/model_inputs/research_inputs.json) 完整记录了 35 份动力学模型、STL 显示网格、惯性参数与两轮轨迹的相对路径、字节数与 SHA-256；复算整星动力学需要另备同版模型与轨迹文件，单独克隆本文档仓库无法运行整星动力学仿真。五个 STEP AP214 交换包的摘要登记于 [archives.csv](20_engineering/verification/archives.csv)。

---

## 6. 当前验证范围与客观边界 / Evidence Scope & Limitations

本项目坚持将**仿真验证、局部几何试装与实物试验**严格分列，引用或复用时请务必注明模型版本（`S29-R`）、质量口径、初始姿态、控制配置与采样步长：

| 核验层面 | 当前已证实内容 | 尚未闭合 / 不得外推的范围 |
|---|---|---|
| 名义连续双周期任务 | 同一主机连续完成两轮取件、插装、保持、退出、返座与回停，原记录 14 项主判据通过（回放姿态峰值见 [reference_peaks.csv](10_research/validation/reference_peaks.csv)） | 两轮名义仿真不构成任务可靠性统计，也不代表任意扰动或非合作目标捕获均可通过 |
| 接触与间隙几何 | 局部刚体试装给出可同时容纳双销与后板的无交体姿态（360 组试装验证）；停放态与作业起始态静检零正体积刚性重叠 | 受力返座原始记录仍有腕部销槽微小弹性接触交体；新轨迹的整星全对连续间隙（`fresh_j16`）尚未重新全量判定 |
| 控制时序与断电 | 原记录完成两轮到位确认与回停上锁 | 到位确认后延时 5 秒断电的接口要求尚未满足 |
| 实物与空间环境 | 已完成数字样机设计与原生装配逐件哈希核验 | 尚未开展制造公差实测、实物总装装调、力学/热真空环境试验或飞行鉴定，无加工图集（`.SLDDRW`） |

历史提交中的早期 12U/B601 算例仅说明其自身工况，不作为 S29-R 的现行结论依据；仓库治理与记录规范见 [01_project/governance/README.md](01_project/governance/README.md)。

---

## 7. 许可协议、第三方归属与引用 / License, Attribution & Citation

- **原创产出许可**：本仓库作者原创设计、文档、程序与校验清单适用 [LICENSE](LICENSE)（学术交流与可复现验证许可；保留其余权利）。
- **第三方来源与互惠开源硬件说明**：本仓库不直接转发第三方代码库，外部软件、参考设计与硬件外形来源统一登记于 [NOTICE.md](NOTICE.md) 与 [80_third_party/sources.csv](80_third_party/sources.csv)。**特别说明**：`s29-r-native-r1` 原生装配包中涉及 `Seeed Studio reBot-DevArm`（B601 臂体/夹爪体系）衍生的相关部件遵循其上游 **`CERN-OHL-W-2.0`** 开源硬件许可并保留上游署名，不受根 `LICENSE` 保留权利条款限制；涉及 `OreSat`（`CERN-OHL-S v2`）等其余第三方引用亦各自遵循其原许可证。
- **学术引用**：引用本仓库设计规范或验证软件时请参见 [CITATION.cff](CITATION.cff)，并注明所用的具体模型修订号（`S29-R`）与仓库提交哈希（commit SHA）。

```bibtex
@software{vehiclewaxberry2026dual_arm_servicing_spacecraft,
  author  = {vehiclewaxberry},
  title   = {System Design of a Dual-Arm Servicing Spacecraft for In-Orbit Assembly (S29-R)},
  year    = {2026},
  url     = {https://github.com/vehiclewaxberry/dual-arm-servicing-spacecraft},
  note    = {Digital prototype baseline S29-R; cite specific commit SHA and release tag s29-r-native-r1}
}
```
