# sim12 策略可行性知识卡

## 身份

- 模块路径：`30_simulation/sim_12_strategy_feasibility/`
- 资产分类：`VERIFIED`（Phase 1 合同内）
- 原始 Gate：`SIM12_PHASE1_GATES_PASS`
- Gate 文件：`30_simulation/sim_12_strategy_feasibility/results/sim_12_gate_check.json`
- Gate SHA-256：`a416c13481119bbdc61764d518a1abebc159a78bbd78fac132803069713dacd8`
- 柔性状态：`UNKNOWN_NOT_IN_CRITERIA`

## 科学问题

在 4 个冻结任务工况和 4 种策略中，策略输出是否满足守恒，是否表现出工况相关差异，以及允许的论文命题是否严格受绑定 Gate 约束？

## 模型与范围

- 输入：sim10/历史锚点、策略配置与冻结资源阈值。
- 规模：4 个任务工况×4 种策略，共 16 个单元。
- 输出：动量/资源账本、各工况可接受策略和 claim audit。
- 排除：无条件全局排名、柔性判据、硬件执行效果。

## 机器证据

| Gate | 结果 | 记录 |
|---|---|---|
| GS1 conservation | PASS | `max_eps_H=3.8498e-16`；S2 向量闭合最大值 `2.2204e-16` |
| GS2 differentiation | PASS | A_low→S1；B_anchor→ABORT；C_transition→S3a；D_extreme→ABORT |
| GS3 claim audit | PASS | 允许绑定 Gate 命题；明确禁止无条件策略排名和柔性结论 |

## 可用于论文的表述

- 可写：策略选择依赖当前活动的物理约束/绑定 Gate。
- 可写：在 B_anchor 工况，Gate 允许引用 S2 与 S1 的具体冲量—角动量账本差异。
- 可写：debris@3 deg/s 在四种当前策略中复现不可行结果。
- 禁止写：动量整形总能改善捕获。
- 禁止写：任意策略的无条件排名。
- 禁止写：柔性 Gate 结论。
- 禁止写：只用“轮容量翻倍”而脱离其余账本。

## 参数与假设

- Phase 1 只覆盖冻结 16 个单元。
- 柔性明确不在判据中。
- ABORT 是当前合同的正确输出之一，不应被改写成数据缺失。

## 上下游接口

- 上游：sim10 可行域、sim06/sim08 账本和策略配置。
- 下游：Paper 1 贡献 C1/C2、SAFE fail-closed 叙事。
- Paper 1 角色：策略—绑定 Gate 主证据。

## 解锁条件

扩充任务/策略空间、加入柔性或硬件约束时，必须单独冻结新配置和 Gate，不能覆盖 Phase 1 证据。

## 来源

- `30_simulation/sim_12_strategy_feasibility/results/sim_12_gate_check.json`
- `20_engineering/config/strategy_feasibility/strategies_v0.yaml`
- `10_research/sim_12/momentum_ledger.md`

`last_verified_head: b75352c1c226c0f3e9a4bc9c469b766e06f41616`

