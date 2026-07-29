# 仿真模块知识卡索引

本目录是对既有仿真资产的**只读认知索引**。知识卡不替代模块 README、配置、结果或 Gate JSON，也不修改任何科学结果。

## 状态表

| 模块 | 资产分类 | 原始机器裁决 | 科学用途 |
|---|---|---|---|
| [sim09](sim_09.md) | `LIMITED` | Gate 无总体 verdict 字段 | 抓取候选预筛、失败模式和 Pareto 候选 |
| [sim10](sim_10.md) | `VERIFIED` | `SIM10_GATES_PASS` | Paper 1 冻结可行域主证据 |
| [sim11](sim_11.md) | `LIMITED` | `SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS` | 有限接触带宽与柔性侧证据 |
| [sim12](sim_12.md) | `VERIFIED` | `SIM12_PHASE1_GATES_PASS` | Paper 1 策略—绑定 Gate 主证据 |
| [e15 core](e15_core.md) | `NEGATIVE_RESULT` | `REPEAT_CORE_NO_SAFE_CANDIDATE` | 安全候选为零的冻结负结果 |
| [e15 ANCF](e15_ancf.md) | `NEGATIVE_RESULT / BLOCKED` | `REPEAT_ANCF_CERTIFICATION` | 柔性最终认证阻塞 |
| [e16](e16.md) | `LIMITED`，含负结果 | `PASS_WITH_GEOMETRY_AND_FLEX_LIMITATIONS` | 同步捕获扩展覆盖；正式安全候选为零 |

## 使用规则

1. 原始裁决必须逐字保留。
2. `Gate PASS`、科学结果状态和 `next_stage_authorized` 分开记录。
3. `UNKNOWN_NOT_IN_CRITERIA` 不得改写成“柔性通过”或“柔性失败”。
4. 机器结果数字来自当前 Gate；卡片与 Gate 冲突时，以 Gate 为准。
5. 新模块可复制 [_template.md](_template.md)，但必须先生成独立 Gate 合同。

`last_verified_head: b75352c1c226c0f3e9a4bc9c469b766e06f41616`

