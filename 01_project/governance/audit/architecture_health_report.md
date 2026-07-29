# REORG05-A 科研工程架构健康审计

> 审计裁决：`REORG05A_AUDIT_COMPLETE_WITH_COGNITIVE_LAYER_DRIFT`  
> 审计日期：2026-07-22（Asia/Shanghai）  
> 审计起始基线：`1c9183dc113860d3dabf76f9ebad3c7b638c5cf9`  
> 最终核验基线：`b75352c1c226c0f3e9a4bc9c469b766e06f41616`  
> 分支：`codex/reorg-04-root-collapse`  
> 工作树起始状态：clean  
> 执行边界：只读检查既有资产；仅新增本目录四份审计材料；未运行科学仿真，未修改 Gate、配置、CAD、结果或第三方仓库。
> 并行提交说明：审计期间外部任务提交 `b75352c`，只新增 6 张阅读卡并更新 `INDEX.md`；最终工作树除本目录外 clean，Gate 与仿真资产未受影响。

## 1. 一页结论

项目的**物理目录治理已经完成**，当前主要风险不是文件仍然散乱，而是部分“项目认知文档”仍停留在 GIT-0 之前的状态。也就是说：磁盘上的结构是新的，若干说明文件讲的仍是旧的。

| 审核面 | 结论 | 证据 |
| --- | --- | --- |
| 根目录与职责域 | `GREEN` | 17 个根级入口项；8 个业务根目录准确存在；旧根级业务目录已撤除 |
| Git 与第三方边界 | `GREEN` | 主仓库审计开始时 clean；17 个嵌套第三方仓库全部 clean |
| Gate 迁移完整性 | `GREEN` | 15 份 Gate JSON 路径迁移完整，非路径字段差异为 0 |
| 科学裁决成熟度 | `MIXED` | 同时存在 PASS、LIMITED、NEGATIVE_RESULT 与 BLOCKED；不能写成“15 个科学 Gate 全 PASS” |
| PDF 与题录 | `GREEN` | 45 条题录、44 个 `local_pdf`、44 份 PDF，文件存在且 SHA-256 一致 |
| 人类入口 | `GREEN` | `PROJECT_MAP.md` 可回答目标、结构与入口；44 个入口链接均可解析 |
| Agent 入口 | `GREEN/AMBER` | `CLAUDE.md` 的红线与目录规则有效，但若干下游状态文档已过期 |
| 认知层新鲜度 | `AMBER` | 10 份当前可见文档仍包含旧 HEAD、旧路径或已失效的 `LOCAL_ONLY_UNTRACKED` 分类 |
| 模块自说明能力 | `AMBER` | 20 个仿真子目录中仅 7 个使用标准 `README.md`；6 个使用历史命名；7 个没有模块 README |
| 静态完整性 | `AMBER` | 168 个 Python 与 108 个 JSON 可解析；38 个 YAML 中有 1 个已知迁移前语法例外 |
| Markdown 链接 | `GREEN` | 最终验收快照含 263 份首方 Markdown、423 个本地链接，断链 0 |

因此，REORG05 的正确动作是**同步状态与建立可机器读取的认知层**，而不是继续移动科学目录。

## 2. 三个核心问题

### 2.1 这个项目现在是什么？

这是一个面向竞赛交付的航天科研工程系统，主线是自由漂浮/柔性空间机械臂的目标接近、抓取、消旋、基座姿态影响、资源约束与安全决策。项目同时保存两条任务叙事：空间碎片清除与在轨搭建。

当前边界必须明确：

- 抓取、耦合动力学、策略可行性、控制和安全决策已经形成机器 Gate 与证据链；各模块成熟度不同。
- 在轨搭建目前是接口治理、文献综合和规划资产，不是已经实施的装配仿真。
- 空间具身智能/VLA 当前是规划方向；没有实现，也没有执行授权。
- 比赛演示是离线解释与回放系统，不是实时数字孪生、飞行软件或硬件闭环。

项目的八个业务域如下：

| 业务域 | 当前职责 | 文件数 | 递归目录数 | 审计判断 |
| --- | --- | ---: | ---: | --- |
| `01_project/` | 竞赛、治理、人工输入 | 47 | 6 | 入口清晰；一份当前汇报的 Git provenance 已过期 |
| `10_research/` | 架构、研究综合、路线与知识库 | 121 | 28 | 内容完整；架构快照与当前 HEAD 不同步 |
| `20_engineering/` | CAD、配置、质量惯量与工程接口 | 130 | 30 | 边界明确；含 provisional 参数与一个已知 YAML 例外 |
| `30_simulation/` | 仿真、控制、Gate 与模块结果 | 361 | 83 | 物理归并完成；域 README 与模块入口规范不一致 |
| `40_evidence/` | 图、表、视频、快照与交付证据 | 91 | 10 | 证据集中；快照不得替代当前 Gate |
| `50_literature/` | PDF、manifest、BibTeX 与阅读卡 | 79 | 13 | 44/44 本地 PDF 完整；仍缺 1 篇全文 |
| `70_tools/` | 仪表板与可视化工具 | 45 | 9 | 工具职责清晰；工具摘要不具有覆盖 Gate 的权力 |
| `80_third_party/` | 第三方仓库与外部参考 | 19,876 | 3,316 | 17 个嵌套仓库 clean；需区分“全部仓库”与“文献登记仓库”口径 |

权威入口：

- 人类入口：[PROJECT_MAP.md](../../../PROJECT_MAP.md)
- Agent 入口：[CLAUDE.md](../../../CLAUDE.md)
- 科学状态入口：[research_state_v4.md](../../../10_research/research_state_v4.md)
- 架构快照：[system_architecture.md](../../../10_research/00_project_architecture/system_architecture.md)
- 机器裁决索引：[simulation_scenario_map.md](../../../10_research/00_project_architecture/simulation_scenario_map.md)
- 本次依赖盘点：[dependency_inventory.csv](./dependency_inventory.csv)

### 2.2 哪些结果可信？

“可信”不等于“结果为正”。满足冻结输入、机器裁决、证据绑定与明确边界的负结果，同样是可信结果。

| 资产 | 当前机器裁决/事实 | 审计分类 | 允许表达 | 禁止升级 |
| --- | --- | --- | --- | --- |
| sim_05–06 数值锚点 | 被后续退化/交叉检查引用 | `FROZEN + VERIFIED` | 数值锚点已复核 | 不等于整任务验证 |
| sim_09 E1 | 72 例；69 IK feasible；24 admissible；Pareto 16 | `FROZEN + LIMITED` | 已完成该网格的评估与筛选 | 无全局最终 verdict |
| sim_09 E1.5 历史证据 | `REPEAT_E1_5`；SAFE=0 | `FROZEN + NEGATIVE_RESULT` | 冻结条件下没有 SAFE 候选 | 不写成成功通过 |
| e15 core | 覆盖 Gate `P0_A_CORE_COVERAGE_PASS`；科学裁决 `REPEAT_CORE_NO_SAFE_CANDIDATE` | `FROZEN + NEGATIVE_RESULT` | 72 行覆盖完整且安全候选为 0 | 覆盖 PASS 不等于科学 PASS |
| e15 ANCF | `REPEAT_ANCF_CERTIFICATION` | `FROZEN + NEGATIVE_RESULT` | 跨解算器认证未闭合 | 不写成 ANCF 已认证 |
| e16 | `PASS_WITH_GEOMETRY_AND_FLEX_LIMITATIONS`；formal safe cases=0 | `FROZEN + LIMITED` | 指定范围内检查通过并保留限制 | 不写成正式安全候选已产生 |
| sim_10 | `SIM10_GATES_PASS` | `FROZEN + VERIFIED` | 冻结刚体/资源假设下 Gate 通过 | FLEX 未进入该判据 |
| sim_11 | `SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS` | `FROZEN + LIMITED` | provisional 参数范围内通过 | 参数未转正 |
| sim_12 Phase 1 | `SIM12_PHASE1_GATES_PASS` | `FROZEN + VERIFIED` | Phase 1 Gate 通过 | 不外推到未执行阶段 |
| SAFE-00 | `PASS`；`PENDING_REVIEW`；`next_stage_authorized=false` | `FROZEN + VERIFIED` | 决策核机器 Gate 通过 | 不代表独立评审或下游授权完成 |
| CTRL-01 | `REPEAT`；`next_stage_authorized=false` | `FROZEN + NEGATIVE_RESULT` | 冻结基准下保留真实负结果 | 不把 REPEAT 改写为 PASS |
| CTRL-02 | `PASS`；`PENDING_REVIEW`；未发出正式安全分类 | `FROZEN + LIMITED` | 模块 Gate PASS，并注明 provisional scope | 不写成正式安全闭环 |
| Wave 1 | `WAVE1_REPEAT`；主线合并与下一波均未授权 | `FROZEN + NEGATIVE_RESULT` | 实现缺陷已治理，冻结规则下负结果仍在 | 未经 PI CP6 不更改 verdict |
| Competition Demo | `COMPETITION_DEMO_READY`；17/17；offline=true；real-time=false；command_emitted=false；next=false | `FROZEN + LIMITED` | 离线演示包可解释、可回放 | 不等于实时、硬件或飞行就绪 |
| ASM-00 | raw `ASM00_AG0_BLOCKED_BY_INTERFACE`；external `ASM00_BLOCKED_BY_MISSING_PARAMETERS` | `FROZEN + BLOCKED` | 接口前检明确指出缺项 | 不得启动装配科学执行 |

以上表格不生成新科学结论，只转录当前机器字段并沿用既有证据分类。详细路径见 [dependency_inventory.csv](./dependency_inventory.csv)。

### 2.3 下一步应该做什么？

优先执行 `REORG05B_DOCS_ONLY_STATE_SYNC`：

1. 更正仍指向旧 HEAD、旧根路径或旧 Git tracking tier 的当前文档。
2. 建立一个只引用 Gate、不覆盖 Gate 的机器可读状态索引。
3. 为缺入口的模块补充薄 README；不移动、不重命名、不重构科学代码。
4. 把 provisional 参数、硬编码锚点和缺失外部输入做成审计表；未经新任务授权不集中改写。
5. 在 PI 作出 CP6 决策、ASM 接口合同齐备或硬件数据到位前，不扩大科学执行范围。

完整顺序和停止条件见 [next_reorg_plan.md](./next_reorg_plan.md)。

## 3. 入口与职责域审计

### 3.1 人类入口：通过

[PROJECT_MAP.md](../../../PROJECT_MAP.md) 已具备：

- 项目定位与八域导航；
- 科学结果、工程资产、证据和工具的分区说明；
- REORG04 后路径；
- 44 个可点击本地链接，当前均存在。

它适合作为“从哪里开始看”的入口，不应承载逐模块实时 verdict。

### 3.2 Agent 入口：规则通过，状态需下沉同步

[CLAUDE.md](../../../CLAUDE.md) 已明确：

- 不得恢复旧根级业务目录；
- Gate、冻结科学资产和路径绑定证据的保护规则；
- VLA、装配和硬件链的执行边界；
- 八个职责域及权威来源。

问题不在 `CLAUDE.md` 本身，而在 Agent 沿链接继续读取时，会遇到部分旧状态说明。因此要新增唯一的当前状态索引，并让知识库页面成为派生视图。

### 3.3 当前认知漂移

本次确认 10 份当前可见文档需要后续做“仅事实同步”：

1. `10_research/00_project_architecture/system_architecture.md`
2. `10_research/00_project_architecture/competition_storyline.md`
3. `10_research/00_project_architecture/simulation_scenario_map.md`
4. `10_research/00_project_architecture/paper_structure_plan.md`
5. `10_research/00_project_architecture/digital_twin_plan.md`
6. `10_research/00_project_architecture/experiment_roadmap.md`
7. `10_research/knowledge_base/project_context/current_state.md`
8. `10_research/knowledge_base/simulation/sim_modules_index.md`
9. `01_project/competition/航天工程与空间具身智能机械臂_研究进度与文献综合汇报_20260722.md`
10. `30_simulation/README.md`

主要漂移类型：

- 仍写 HEAD `b4dd48a` 或旧分支 `feat/sim09-grasp-evaluator`；
- 把已由 GIT-0 纳入版本控制的 competition、ASM-00、人工输入和架构文件写成 `LOCAL_ONLY_UNTRACKED`；
- 仍声称 sim_09 分散在根级 `src/tests/results/figures/tables`，或 e15/e16 位于根目录；
- 文献架构快照仍写 23 张阅读卡，而最终 committed baseline 已由并行提交更新为 29 张。

一般性规则“未跟踪文件不得冒充 committed baseline”仍然正确，不应删除；只需删除对当前已跟踪资产的错误套用。

## 4. 完整性复核

### 4.1 REORG 与 Gate 完整性

[REORG04 验收记录](../reorg04_validation.json) 记录：

- 15 份 Gate JSON 完成 path-only 迁移验证；
- 非路径字段差异 0；
- 科学仿真执行数为 0；
- 44 份 PDF 字节一致；
- 17 个根级入口项、8 个业务根目录。

这里的 `PASS` 是**重组验收 PASS**，不能替代各 Gate JSON 自己的科学 verdict。

### 4.2 文献完整性

当前 [manifest.yaml](../../../50_literature/references/manifest.yaml) 盘点：

- schema/version：3；manifest verdict：`REORG01R_COMPLETE`；
- 题录：45；`local_pdf`：44；磁盘 PDF：44；
- 44 份 PDF 均存在，manifest SHA-256 比对无不一致；
- committed baseline 阅读卡：29（不含 `INDEX.md`）；
- `mission_line`：debris_removal 13、on_orbit_assembly 3、both 9、platform_common 20；
- 唯一没有本地全文的是 `gerstmayr2013ancfreview`，DOI `10.1115/1.4023487`，access=`paywalled`。

manifest 当前 SHA-256：`b71294069deddef2a088dbc3ec63446f54c7d76f42045ed17a5fb066037913d6`。

审计期间，外部任务在提交 `b75352c` 中新增 6 张阅读卡并更新 `INDEX.md`，使 committed 计数从 23 变为 29。该提交的父提交正是本审计起点 `1c9183d`，变更范围只涉及 `50_literature/references/notes/`；本审计未改写这些卡片，也未把卡片内容提升为新的科学主张。

### 4.3 静态与链接完整性

| 检查 | 数量 | 结果 |
| --- | ---: | --- |
| Python AST | 168 | 0 失败 |
| JSON parse | 108 | 0 失败 |
| YAML parse | 38 | 37 成功、1 个已知例外 |
| 首方 Markdown | 263 | 最终验收快照已扫描，含本次审计和并行提交的阅读卡 |
| 本地 Markdown 链接 | 423 | 0 断链 |

已知 YAML 例外是 `20_engineering/config/visualization/scene_manifest_v1.yaml` 第 142 行的未加引号冒号。它在 REORG04 前已经存在，且当前内容等于仅做路径变换后的基线；本次不修改。

### 4.4 第三方仓库口径

磁盘上共有 17 个嵌套 Git 仓库，全部 clean：

- `80_third_party/vendor/`：9 个；
- `80_third_party/external/spacecraft_layout_refs/`：8 个。

文献 manifest 所称“10 个研究仓库”是另一种登记口径（9 个 vendor 加 1 个复用的 SpaceRobotEnv），不能写成磁盘上的全部嵌套仓库数量。

## 5. 模块可读性审计

`30_simulation/` 下有 20 个子目录（含 `common`）：

- 7 个使用标准 `README.md`：ASM-00、CTRL-01、CTRL-02、e15 core、e15 ANCF、e16、SAFE-00；
- 6 个有历史命名 README：sim_05、sim_06、sim_07、sim_08、sim_10、sim_11；
- 7 个没有模块 README：`common`、sim_01–04、sim_09、sim_12。

这不影响冻结证据本身，但影响新成员和 Agent 在不打开代码的情况下理解输入、输出、Gate 与限制。后续只应补“薄入口”，不应为了形式统一而移动或重构模块。

## 6. 风险登记摘要

| 风险 | 等级 | 影响 | 当前控制 |
| --- | --- | --- | --- |
| 当前文档仍引用旧 HEAD/旧 tracking tier | 高 | Agent 或汇报把已提交资产误判为本地草稿 | 本审计列出 10 个精确目标；建议 docs-only 同步 |
| `30_simulation/README.md` 描述不存在的旧布局 | 高 | 新人按错误路径寻找 sim_09/e15/e16 | PROJECT_MAP 是正确入口；后续改 README |
| 缺少唯一机器可读 CURRENT_STATE | 高 | 多份手写状态表继续漂移 | 先定义权威关系，再建立引用型 YAML |
| 科学 Gate 完整性与科学 PASS 被混淆 | 高 | 夸大成熟度或越权启动下游 | 本报告明确拆分两层 |
| provisional 参数和锚点分散 | 中 | 后续配置转正时可能产生静默漂移 | 当前冻结；先建盘点，不立即集中改写 |
| 模块 README 规范不一致 | 中 | 可发现性差、Agent 上下文成本高 | 补薄入口，不动科学代码 |
| 一个首方 YAML 语法例外 | 中 | 通用 YAML 工具无法直接读取该场景清单 | 已知、可定位、未扩散 |
| 第三方仓库数量口径不一致 | 低 | 汇报数字冲突 | 分开报告 17 个磁盘仓库与 10 个研究登记仓库 |

详细技术债见 [technical_debt.md](./technical_debt.md)。

## 7. 审计停止声明

REORG05-A 在架构审计层停止：

- 未移动任何目录；
- 未修改任何已有文件；
- 未运行 sim_09、e15、e16 或其他科学仿真；
- 未修改 Gate JSON、结果、配置、CAD、PDF 或第三方仓库；
- 未实现 VLA；
- 未实现装配；
- 未创建新的科学主张。

验收工作树只有本目录处于 untracked；并行阅读卡已由其外部任务独立提交，本审计没有暂存或提交任何文件。

下一阶段只有在用户明确授权后，才进入 [next_reorg_plan.md](./next_reorg_plan.md) 所列的 docs-only 状态同步。
