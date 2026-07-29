# 当前状态速查

_状态水印：2026-07-23；主状态来自现有架构冻结和 Gate JSON。发生冲突时以原始 Gate 为准。_

## 总裁决

- 架构：`ARCHITECTURE_FROZEN_WITH_INTERFACE_AND_VALIDATION_BLOCKERS`
- 框架：`FRAMEWORK_CONVERGED_WITH_INTERFACE_BLOCKERS`
- 当前科学主链：sim_10 → sim_12 → SAFE；sim_11 为 L3 侧证据
- 当前最高数字孪生成熟度：受限 DT2 离线证据回放
- 装配实施：`BLOCKED`
- VLA 实施：`PLANNED`
- 长期空间具身机器人路线：`RESEARCH_OS_03_SPACE_EMBODIED_ROBOTICS_INITIALIZED`；`NO_NEW_EXECUTION_AUTHORITY`
- 比赛 Prototype：`COMP-PROT-03-A0/A1 / DIGITAL_MODEL_ARCHITECTURE_ONLY`；入口见 [`comp_prot_03_a0_a1/README.md`](../../space_embodied_robotics/comp_prot_03_a0_a1/README.md)。文档合同完成，当前候选模型一致性 `BLOCKED_BY_EVIDENCE`，A2/模型构建/仿真未授权
- 当前运行规则：`NO_NEW_SIMULATION — STOP_AFTER_ARCHITECTURE_FREEZE`

## 资产状态索引

| 资产 | 状态 | 当前允许理解 |
|---|---|---|
| sim_01–04 | `LIMITED + FROZEN` | 早期动力学与走廊资产；没有补造独立 scientific PASS |
| sim_05–06 | `VERIFIED + FROZEN` | 数值锚点已被下游 Gate 退化复核 |
| sim_07–08 | `LIMITED + FROZEN` | 组件柔性响应和执行器预算，参数仍有限定 |
| sim_09/E1 | `LIMITED + FROZEN` | 抓取候选 campaign 完成，不等于 formal safe |
| E1.5、e15 core、e15 ANCF | `NEGATIVE_RESULT + FROZEN` | SAFE 候选和跨求解器认证未闭合 |
| e16 | `LIMITED + FROZEN` | 同步捕获离线扫描；formal safe=0，ANCF 未运行 |
| sim_10 | `VERIFIED + FROZEN` | 冻结刚体与资源假设下的任务可行域 Gate 通过 |
| sim_11 | `LIMITED + FROZEN` | 有限接触带宽模型通过，但帆板和接触时间参数 provisional |
| sim_12 Phase 1 | `VERIFIED + FROZEN` | 16 个 Phase 1 策略证明单元通过；FLEX 未入判据 |
| SAFE-00 | `VERIFIED + FROZEN` | fail-closed 决策核通过；`PENDING_REVIEW` 且不授权下游 |
| CTRL-01 | `NEGATIVE_RESULT + FROZEN` | 冻结 6D 场景下保持 `REPEAT` |
| CTRL-02 | `LIMITED + FROZEN` | 对外仅 `PASS_WITH_PROVISIONAL_SCOPE` |
| Wave 1 | `NEGATIVE_RESULT + FROZEN` | `WAVE1_REPEAT` 已治理关闭，verdict 不翻转 |
| 研究仪表板 | `NEGATIVE_RESULT + FROZEN` | 确定性离线综合为 `REPEAT_CORE`，不覆盖原始 Gate |
| ASM-00 历史前检 | `BLOCKED + LOCAL_ONLY_UNTRACKED` | 仅接口与授权前检，不是正式 SSOT 或物理装配仿真 |
| ASM-01/ASM-02、H0–H3 | `BLOCKED` | 上游接口、授权、参数或硬件资格未闭合 |
| Q6 研究合同 | `PLANNED + BLOCKED` | 1U/2U 预制接口模块装配范围已收敛；未增加任何科学执行权 |
| BRIDGE-UT 带界不确定目标操作 | `PLANNED` | 仅路线、分类、迁移接口和证据门；不是新 Q，没有独立 Gate 或执行权 |
| Physics-Gated Space Manipulation Agent | `PLANNING_ONLY` | 三模块职责和证据边界已冻结；状态信封合同、Physics Tool、SAFE 扩展与执行链均未实现/未授权 |
| Q6-L2 大型模块化结构 | `PLANNED + DEFERRED` | 仅领域先验和未来立项范围；不能由 Q6-L1 或捕获证据外推 |
| VLA 实体 | `PLANNED` | 只有候选层架构，没有实现和执行权 |

## 文献状态

| 项目 | 数量 | 解释 |
|---|---:|---|
| 唯一题录 | 45 | canonical 入口为 manifest |
| 已验证本地 PDF | 44 | 文件完整性已核验，不等于全部精读 |
| 完整阅读卡 | 29 | 可用于受限方法与边界论证 |
| 题录 + PDF、无完整阅读卡 | 15 | 使用前应补核心精读 |
| 缺全文 | 1 | `gerstmayr2013ancfreview`，只登记缺口 |

## 当前关键阻塞与合法触发器

- 实测帆板质量、模态和刚度：触发 sim_11 及受影响下游的新版本预注册复核。
- 实测 B601 夹爪接触时间：触发接触带宽支路的新版本复核。
- 轮力矩、轮动量和最小脉冲量转正：触发资源与控制支路复核。
- HAG-A、接口 SSOT v1 和 success schema 单源化：是正式 ASM-00 资格化前置。
- 新核心安全刚体候选：才允许进入新的 e15 认证任务。

这些触发器只定义未来门，不构成当前执行授权。

## 权威来源

- [`research_state_v4.md`](../../research_state_v4.md)
- [`system_architecture.md`](../../00_project_architecture/system_architecture.md)
- [`simulation_scenario_map.md`](../../00_project_architecture/simulation_scenario_map.md)
- [`manifest.yaml`](../../../50_literature/references/manifest.yaml)
- 科学问题树：`10_research/research_questions/`
- 理论图谱：`10_research/theory_graph/`
- 仿真模块卡：`30_simulation/module_cards/`
- 参数登记：`20_engineering/parameter_registry/`
