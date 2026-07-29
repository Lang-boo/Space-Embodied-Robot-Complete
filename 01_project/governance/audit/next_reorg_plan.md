# REORG05 后续计划：从目录治理转向科研认知层

> 推荐下一裁决：`REORG05B_DOCS_ONLY_STATE_SYNC`  
> 前提：REORG05-A 审计材料通过人工复核。  
> 总原则：不再搬科学资产；先让所有入口描述同一个当前状态。

## 1. 路线总览

```text
REORG05-A 只读架构审计（本次）
    ↓ 人工确认审计结论
REORG05-B 当前状态与文档同步（docs-only）
    ↓ 状态 SSOT 与 schema 冻结
KNOWLEDGE-01 模块卡与 Agent 可读知识层
    ↓ 每个模块输入/输出/Gate/限制可追溯
DEBT-01 参数与依赖审计（仍不重算）
    ↓ 只有科学合同或硬件输入齐备时
独立的新实验 / HIL / ASM / VLA 任务
```

任何阶段都不能用“整理”权限替代科学执行授权。

## 2. REORG05-B：当前状态同步

### 2.1 目标

修复已经确认的认知漂移，使人、Git、Codex 和 Claude 对下列事实一致：

- 当前 HEAD 与分支；
- 哪些资产已经 tracked/committed；
- REORG04 后的真实模块路径；
- 每个 Gate 的精确 verdict、限制和授权位；
- 当前阅读卡/PDF/第三方仓库统计口径。

### 2.2 允许改动

仅允许修改当前说明文档或新增状态索引：

1. `10_research/00_project_architecture/system_architecture.md`
2. `10_research/00_project_architecture/competition_storyline.md`
3. `10_research/00_project_architecture/simulation_scenario_map.md`
4. `10_research/00_project_architecture/paper_structure_plan.md`
5. `10_research/00_project_architecture/digital_twin_plan.md`
6. `10_research/00_project_architecture/experiment_roadmap.md`
7. `10_research/knowledge_base/project_context/current_state.md`
8. `10_research/knowledge_base/simulation/sim_modules_index.md`
9. `30_simulation/README.md`
10. 当前汇报文档的 provenance 标注，或新增一份替代它的 current report
11. 经批准后新增 `01_project/current_state/` 下的三个状态文件

第 10 项必须先由项目负责人选择“保留为历史快照”还是“发布新 current report”，不得静默篡改旧汇报语境。

### 2.3 禁止改动

- 任一 `results/`、`figures/`、`tables/`、视频或 evidence snapshot；
- 任一 Gate JSON 及其哈希绑定；
- `20_engineering/config/`、CAD、质量惯量、URDF；
- sim_09、e15、e16 或其他模块的科学源码和测试；
- 44 份 PDF、manifest、BibTeX 与既有阅读卡正文；
- 17 个第三方嵌套仓库；
- VLA、ASM 科学实现、硬件命令与仿真运行。

### 2.4 状态系统设计

建议新增：

```text
01_project/current_state/
├── current_state.md
├── module_status.yaml
└── roadmap.md
```

但它不是新的科学裁决源。权威关系必须先写入 `current_state.md`：

```text
Gate JSON / manifest / Git object
        ↓ 原样引用
module_status.yaml
        ↓ 派生展示
current_state.md / knowledge_base / competition report
```

建议 `module_status.yaml` 每个条目只包含：

```yaml
module_id: sim_10
module_path: 30_simulation/sim_10_mission_feasibility
gate_path: 30_simulation/sim_10_mission_feasibility/results/sim_10_gate_check.json
machine_verdict: SIM10_GATES_PASS
evidence_class: VERIFIED
change_control: FROZEN
next_stage_authorized: null
last_verified_head: b75352c1c226c0f3e9a4bc9c469b766e06f41616
```

规则：

- `machine_verdict` 必须逐字复制源 JSON；
- 源 JSON 没有某字段时写 `null`，不得推断；
- `next_stage_authorized=false` 与 `PASS` 可同时存在；
- 负结果保持 `NEGATIVE_RESULT`；
- 任何派生计数必须记录来源路径和生成 HEAD；
- `research_state_v4.md` 与 knowledge base 应转为该状态层的说明/派生入口，而非继续手写另一份状态表。

### 2.5 REORG05-B 验收

| 验收项 | 通过条件 |
| --- | --- |
| Git provenance | 当前文档使用核验时 HEAD；历史快照明确标注 as-of |
| tracking tier | 已被 GIT-0 跟踪的 competition、ASM-00、人工输入、架构文件不再被标成 local-only |
| 路径 | `30_simulation/README.md` 不再声称 sim_09/e15/e16 位于根目录 |
| Gate 语义 | 重组完整性 PASS 与科学 verdict 分栏展示 |
| 状态 SSOT | `module_status.yaml` 只引用、不覆盖 Gate；schema 和 owner 明确 |
| 链接 | 所有首方 Markdown 本地链接可解析，断链为 0 |
| 静态检查 | Python/JSON 不新增错误；已知 YAML 例外数量不增加 |
| 冻结证据 | 15 份 Gate 文件的字节哈希与任务开始前一致 |
| PDF | 44 份 PDF 哈希与 manifest 一致 |
| Git diff | 只有批准的 docs/current_state 文件发生变化 |
| 执行记录 | `scientific_simulations_run=false` |

若任一 Gate、结果或冻结配置发生非授权变化，立即裁决：

`REORG05B_BLOCKED_BY_FROZEN_EVIDENCE_CHANGE`

## 3. KNOWLEDGE-01：模块卡与 Agent 可读化

### 3.1 目标

让一个零背景成员在不打开源码的情况下，对每个核心模块回答：

1. 为什么存在？
2. 输入是什么？
3. 方法和范围是什么？
4. 输出与权威 Gate 在哪里？
5. 当前限制和下一合法动作是什么？

### 3.2 第一批模块卡

建议优先补充没有入口或处于主链关键位置的模块：

1. `30_simulation/common/README.md`
2. `30_simulation/sim_09_grasp_evaluator/README.md`
3. `30_simulation/sim_12_strategy_feasibility/README.md`
4. sim_01–04 的薄 README

第二批为已有历史命名 README 的 sim_05–08、sim_10、sim_11。可新增标准 `README.md` 作为指针，不强制重命名旧文件。

### 3.3 固定模板

```text
# 模块名

## 科学问题
## 当前范围与非目标
## 输入及权威来源
## 方法（只引用既有实现）
## 输出
## 权威 Gate 与精确 verdict
## 证据分类与冻结状态
## 已知限制
## 下一合法动作
## 禁止动作
```

模块卡不得创建新科学数字；所有数字和 verdict 必须链接到机器源。

### 3.4 知识库角色

`10_research/knowledge_base/` 保持“解释层”，不成为 Gate 或配置 SSOT：

- `project_context/`：任务、当前状态的可读解释；
- `aerospace/`：轨道捕获、柔性动力学、具身机器人文献综合；
- `simulation/`：模块索引和 Gate 逻辑；
- `papers/`：manifest/阅读卡的派生索引；
- `decisions/`：架构决定与被拒绝方案。

知识库页面必须标记 `source_paths` 和 `last_verified_head`。

## 4. DEBT-01：参数与依赖审计

该阶段仍是审计，不是科学重构。

### 4.1 参数来源清单

对每个高影响参数登记：

- 参数名、单位、当前值；
- 来源类型：measured / literature / derived / provisional / placeholder / frozen benchmark；
- canonical path；
- 消费者；
- 绑定 Gate；
- 转正所需证据；
- 是否允许当前任务修改。

优先对象：接触时间、面板质量/刚度/阻尼、执行器能力、150 kg 级锚点、e15 阈值。

### 4.2 依赖一致性

以本次 [dependency_inventory.csv](./dependency_inventory.csv) 为种子，验证：

- 源路径存在；
- Gate 中的输入哈希仍匹配；
- 同名参数跨文件是否具有同一来源；
- 共享 `common` 模块的消费者是否明确；
- 工具输出是否被错误当作源 Gate。

### 4.3 不立即集中配置的原因

冻结锚点的重复有时是证据合同的一部分。直接改成“全局唯一配置”可能改变脚本输入、哈希或历史可复现性。因此先建立一致性测试和迁移提案，再决定是否在新的科学版本中集中。

## 5. 科学与工程解锁门槛

这些工作不属于 REORG，需要独立任务和授权：

| 方向 | 当前状态 | 启动门槛 |
| --- | --- | --- |
| Wave 1 后续 | `WAVE1_REPEAT` | PI 完成 CP6，或批准新 Wave 预注册合同 |
| e15 ANCF | `REPEAT_ANCF_CERTIFICATION` | 跨解算器证据合同和理论依据闭合；不得原地重试美化 |
| ASM-00 | `BLOCKED` | HAG-A、RF/SSOT 参数与接口资格审查通过 |
| ASM-01/02 | `BLOCKED` | ASM-00 先通过，并单独批准科学执行 |
| HIL/硬件 | `BLOCKED` | 真实质量惯量、执行器/传感器参数、场地与安全授权 |
| VLA | `PLANNED` | 单独问题定义、数据许可、评测 Gate 与执行授权 |
| 实时数字孪生 | 未实现 | 明确实时源、时钟同步、命令隔离与硬件安全合同 |

## 6. 建议提交拆分

若用户后续批准执行，建议保持小提交、可回滚：

1. `docs(state): sync post-GIT-0 provenance and tracking tiers`
2. `docs(state): add canonical current-state index`
3. `docs(sim): add thin module entry cards`
4. `docs(audit): inventory provisional parameters and consumers`

每个提交单独做 Gate 哈希、链接和冻结边界验证。不要把科学运行、参数改动或第三方升级混入文档提交。

## 7. 立即建议

下一条执行任务应是：

```text
执行 REORG05-B，范围仅限当前状态与文档同步。

先读取执行时实时 HEAD（当前参考为 b75352c1c226c0f3e9a4bc9c469b766e06f41616）作为起始核验基线；
先记录 15 份 Gate JSON 和 44 份 PDF 哈希；
更新 10 份已确认漂移的当前文档；
经确认后建立引用型 01_project/current_state；
不运行仿真，不修改科学代码、配置、Gate、结果、CAD、PDF 或第三方仓库；
任一冻结哈希变化立即停止，不提交。
```

在 REORG05-B 完成前，不建议进入仿真胶囊重构、参数集中化、ASM/VLA 实现或硬件接入。
