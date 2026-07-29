# 10_research/ — 研究治理域总览 — 2026-07-23

> 本目录 = PI 研究管理层（规划/审计/裁决/论文），**科学结论仍只认各 sim 模块
> `results/*_gate_check.json`**。状态快照见 `research_state_v4.md`。

## 研究框架（六层，与依赖方向一致）

```
L0 任务层      sim_10 可行域 + sim_12 策略库          [PASS，冻结]
L1 安全决策层  SAFE-00 运行时安全门                    [PASS；PENDING_REVIEW；不自动授权] → 装配扩展(规划)
L2 控制层      CTRL-01 末端轨迹 / CTRL-02 姿态分账     [REPEAT收口/PASS_WITH_PROVISIONAL_SCOPE] → ASM-02(规划)
L3 世界模型层  刚体 / FFR+接触带宽(sim_11) / ANCF      [PASS*] → ROM 选择器(规划)
L4 具身智能层  VLA 协议 + 工具合约草案 + 装配V2.5对照 [规划；未实现]
L5 地面验证层  H0→H1→H2→H3（仅地面组件验证口径）        [未启动]
```

## 目录地图

| 目录 | 内容 | 状态 |
|---|---|---|
| `00_project_architecture/` | 竞赛级系统架构、叙事、论文、场景、数字孪生、实验和 Agent 冻结计划 | 现行架构入口 |
| `research_questions/` | Q1–Q6 科学问题树、范围、证据和解锁条件 | Q1–Q5 为 RESEARCH-OS-01；Q6 为范围就绪、实施阻塞 |
| `theory_graph/` | Paper 1 理论链、假设登记与机器可读关系图 | 派生认知层，不替代模型 |
| `contribution_map/` | Paper 1 候选贡献与 Claim–Evidence 矩阵 | 新颖性待系统检索 |
| `research_os_01/` | 初始化计划、来源快照与验收记录 | 审计入口 |
| `research_os_02/` | Q6 模块装配范围、在线先验和证据生成路线 | `Q6_SCOPE_READY_EXECUTION_BLOCKED` |
| `space_embodied_robotics/` | 双轴总路线、迁移合同、Physics-Gated Agent 规划冻结、Prototype V1 研究合同、数字本体/模型知识库、多智能体评审协议、12U+B601 候选构型与数字骨架、四层数字身体构建方法、学习/文献队列与未来论文门 | `DIGITAL_BODY_METHOD_CONTRACT_ONLY`；`CAD_ENTRY_BLOCKED_BY_EVIDENCE` |
| `sim_12/` | 策略研究 Gate0 账本+预注册+审计（Phase1 已交付至 30_simulation/） | 冻结 |
| `partner_requirement_closure/` | 伙伴需求闭环：Wave0 规划包 + Wave1 结果/终裁（wave1_results、wave1_repeat、任务卡） | Wave1 已收口 |
| `on_orbit_assembly/` | 在轨组装规划包（15 个规划/审计文件+3 任务卡，READY_WITH_INTERFACE_BLOCKERS） | 待批 Wave A |
| `framework_convergence/` | 真值、六层架构、证据矩阵、双红队与下一波授权登记 | 现行框架审计 |
| `competition_convergence/` | 比赛收敛 Lane C：launch_manifest、三场景回放、比赛 Gate、执行报告 | `COMPETITION_DEMO_READY`（17/17）；媒体已渲染于 `40_evidence/` |
| `control/` `rom/` `vla/` `integration/` | Wave0 六 Agent 单项计划书 | 计划态 |
| `panel/` | 帆板参数 registry v2 草案 + 敏感性矩阵 | 等杨恒参数卡 |
| `paper1_architecture.md` | Paper 1 架构 v1.0（标题/摘要/贡献/图表/风险） | 现行 |
| `research_state_v3/v4.md` | 状态快照（v4 现行） | — |

完整顶层目录所有权和路径锁定例外见 [`../PROJECT_MAP.md`](../PROJECT_MAP.md)。

## Space Embodied Agent Prototype 入口

- V1 研究合同：[`space_embodied_agent_v1_contract.md`](./space_embodied_robotics/space_embodied_agent_v1_contract.md)
- 合同 Schema 与文档级验收：[`20_engineering/config/competition_prototype/`](../20_engineering/config/competition_prototype/)
- 数字本体架构：[`comp_prot_02/README.md`](./space_embodied_robotics/comp_prot_02/README.md)
- 数字机体知识库与评审合同：[`comp_prot_03_a0_a1/README.md`](./space_embodied_robotics/comp_prot_03_a0_a1/README.md)
- 12U+B601 候选构型与 Digital Skeleton：[`comp_prot_03_a2_candidate_model_review/README.md`](./space_embodied_robotics/comp_prot_03_a2_candidate_model_review/README.md)
- 四层数字身体构建方法：[`comp_prot_03_a3_g0_digital_body_method/README.md`](./space_embodied_robotics/comp_prot_03_a3_g0_digital_body_method/README.md)
- 状态：`DIGITAL_BODY_METHOD_CONTRACT_ONLY`；A 构型已形成 Geometry + Physical + Task Semantic + Evidence Chain 的 `PARTIAL_WITH_EXPLICIT_UNKNOWNS` 实例，但 15 项 blocker 的项目证据状态未被本方法改变，`CAD-SKELETON-G0` 仍为 `CAD_ENTRY_BLOCKED_BY_EVIDENCE`。
- 未授权：Agent/Physics Tool/SAFE/控制器实现、RL、Isaac Sim/ROS/Basilisk 集成、VLA 训练、新科学仿真或 CAD/URDF 生成。
- 下一 Gate：`COMP-PROT-03-A3-G0-EVIDENCE-CLOSURE`；目标是使 `CAD-SKELETON-G0` 达到可申请 A3 的评审状态，仍不能自动进入 CAD。

## 裁决索引（现行 verdict 一览）

sim_10 `SIM10_GATES_PASS` · sim_11 `SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS` ·
sim_12 `SIM12_PHASE1_GATES_PASS` · SAFE-00 `PASS`（`PENDING_REVIEW`，
`next_stage_authorized=false`） · CTRL-02 `PASS_WITH_PROVISIONAL_SCOPE`
（7/16 仅在 R5 PROVISIONAL 执行器及时窗模型下稳定；L0 硬件有效稳定性未评估） ·
CTRL-01 `REPEAT`（CP6 方案 B 收口，7 项真实负结果保留） ·
Wave1 `WAVE1_REPEAT`（存档合并） · 装配规划 `READY_WITH_INTERFACE_BLOCKERS` ·
比赛 Lane C `COMPETITION_DEMO_READY`（17/17，离线 DT2，`command_emitted=false`） ·
ASM-00 预检 `ASM00_AG0_BLOCKED_BY_INTERFACE`（九判据合同冻结待 HAG-A 绑定） ·
文献体系 `REORG01R_COMPLETE`（44 PDF/29 卡、15 份仅题录级归档，缺 gerstmayr2013）。

允许/禁止声明与逐模块限定见
`framework_convergence/claim_evidence_matrix.csv`；当前唯一候选科学实施主线是
Wave A，但在 HAG-A 前状态为 `PLANNED_NOT_AUTHORIZED`。
SSOT/gate registry 八项与 ASM-01"八项+第九项"冲突已在合同层闭合
（九判据单源评估器 `30_simulation/asm_00_interface_preflight/contracts/assembly_success_evaluator_v1.yaml`
冻结），HAG-A 前须完成绑定。

## 治理惯例

规划轮=只读多 Agent+双红队+纯规划提交；实施轮=≤3 写入 worktree+唯一集成；
技能清单 `.codex/skills/README.md`（skill 0–11）；阈值 registry SHA-256 绑定；
负结果预注册保留；UNKNOWN 永不放行。
