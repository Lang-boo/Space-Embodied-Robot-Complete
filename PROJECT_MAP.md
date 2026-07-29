# 项目导航与目录所有权

> 当前目录裁决：`REORG04_ROOT_COLLAPSE`。本文件只定义路径和资产职责，不替代任何机器 Gate JSON，也不新增科学结论。

## 先读什么

1. [`CLAUDE.md`](./CLAUDE.md)：项目约束、当前研究真值入口与协作约定。
2. [`10_research/research_state_v4.md`](./10_research/research_state_v4.md)：当前研究状态指针。
3. [`10_research/00_project_architecture/system_architecture.md`](./10_research/00_project_architecture/system_architecture.md)：比赛级系统架构冻结。
4. [`10_research/knowledge_base/README.md`](./10_research/knowledge_base/README.md)：Agent 快速导航。
5. [`01_project/competition/项目现状总览_20260720.md`](./01_project/competition/项目现状总览_20260720.md)：面向汇报的项目总览。

## 根目录只保留八个业务域

| 路径 | 唯一职责 | 主要入口 |
|---|---|---|
| [`01_project/`](./01_project/) | 治理、比赛材料、人工输入 | [`README.md`](./01_project/README.md) |
| [`10_research/`](./10_research/) | 研究状态、架构、论文与专题规划 | [`README.md`](./10_research/README.md) |
| [`20_engineering/`](./20_engineering/) | 参数卡、CAD、接口和系统设计 | [`README.md`](./20_engineering/README.md) |
| [`30_simulation/`](./30_simulation/) | 仿真、控制、安全和机器 Gate 胶囊 | [`README.md`](./30_simulation/README.md) |
| [`40_evidence/`](./40_evidence/) | 图、表、视频、离线展示和证据快照 | [`README.md`](./40_evidence/README.md) |
| [`50_literature/`](./50_literature/) | 题录、阅读卡和论文 PDF | [`README.md`](./50_literature/README.md) |
| [`70_tools/`](./70_tools/) | 研究看板与项目可视化工具 | [`README.md`](./70_tools/README.md) |
| [`80_third_party/`](./80_third_party/) | 外部代码和第三方依赖 | [`README.md`](./80_third_party/README.md) |

根目录不得再新增一般业务文件或平行业务目录。根目录的 `CLAUDE.md`、`PROJECT_MAP.md` 以及 Git/Agent 元数据是保留入口，不属于业务资产。

## 关键资产现在在哪里

### 科学与控制模块

- `sim_01` 至 `sim_12`：[`30_simulation/`](./30_simulation/)。
- sim09 已合并为单一胶囊：[`30_simulation/sim_09_grasp_evaluator/`](./30_simulation/sim_09_grasp_evaluator/)。
- e15/e16 冻结胶囊：
  - [`30_simulation/e15_core_coverage/`](./30_simulation/e15_core_coverage/)
  - [`30_simulation/e15_ancf_certification/`](./30_simulation/e15_ancf_certification/)
  - [`30_simulation/e16_sync_capture/`](./30_simulation/e16_sync_capture/)
- ASM-00 仅是授权前接口预检：[`30_simulation/asm_00_interface_preflight/`](./30_simulation/asm_00_interface_preflight/)。它不表示正式装配仿真或装配 SSOT 已完成。

### Gate 与研究裁决

- 仿真和控制 Gate：各胶囊的 `results/*gate*.json`。
- 比赛收敛 Gate：[`10_research/competition_convergence/competition_gate_check.json`](./10_research/competition_convergence/competition_gate_check.json)。
- Wave 1 Gate：[`10_research/partner_requirement_closure/wave1_results/wave1_gate_check.json`](./10_research/partner_requirement_closure/wave1_results/wave1_gate_check.json)。
- E1.5 历史快照：[`40_evidence/artifacts/visualization/e15_gate_evidence_snapshot_20260714/`](./40_evidence/artifacts/visualization/e15_gate_evidence_snapshot_20260714/)。

### 工程、文献与展示

- 参数卡：[`20_engineering/config/`](./20_engineering/config/)。
- CAD：[`20_engineering/cad/`](./20_engineering/cad/)。
- 文献主清单：[`50_literature/references/manifest.yaml`](./50_literature/references/manifest.yaml)。
- PDF：[`50_literature/pdf/`](./50_literature/pdf/)。
- 离线展示：[`40_evidence/artifacts/visualization/`](./40_evidence/artifacts/visualization/)。
- 研究看板程序：[`70_tools/research_dashboard/`](./70_tools/research_dashboard/)。
- 项目可视化程序：[`70_tools/project_visualization/`](./70_tools/project_visualization/)。
- 原始人工输入：[`01_project/inbox/source_documents/`](./01_project/inbox/source_documents/)。

## 路径与证据规则

1. 科学结论只认机器 Gate；展示页、README 和知识库不得升级裁决。
2. `30_simulation/<module>/` 内部可保留 `src/`、`tests/`、`results/`、`docs/` 等模块子目录。
3. 新参数进入 `20_engineering/config/`，新展示工件进入 `40_evidence/`，新工具进入 `70_tools/`。
4. `80_third_party/` 中的独立仓库保持其原始历史与许可证，不并入项目自有科学证据。
5. 路径迁移后的 Gate 允许路径字符串及文件 SHA-256 变化，但数值、布尔值、字段结构和科学裁决文本必须与迁移前基线一致。

## 整理记录

- 命名规则：[`01_project/governance/naming_convention.md`](./01_project/governance/naming_convention.md)
- REORG02 报告：[`01_project/governance/reorg02_report.md`](./01_project/governance/reorg02_report.md)
- REORG03-A 报告：[`01_project/governance/reorg03a_report.md`](./01_project/governance/reorg03a_report.md)
- REORG03-B 报告：[`01_project/governance/reorg03b_report.md`](./01_project/governance/reorg03b_report.md)
- REORG04 目录映射：[`01_project/governance/reorg04_directory_mapping.csv`](./01_project/governance/reorg04_directory_mapping.csv)
- REORG04 最终验收：[`01_project/governance/reorg04_report.md`](./01_project/governance/reorg04_report.md)
