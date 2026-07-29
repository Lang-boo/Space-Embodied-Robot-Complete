# sim09 抓取评估器知识卡

## 身份

- 模块路径：`30_simulation/sim_09_grasp_evaluator/`
- 资产分类：`LIMITED`
- 原始 Gate：`NO_GLOBAL_VERDICT_FIELD`
- Gate 文件：`30_simulation/sim_09_grasp_evaluator/results/e1_gate_check.json`
- Gate SHA-256：`67c43bfd7788c4012b4f6ca28de6fede70d74e71cb849cfbbb56d21636face47`

## 科学问题

在冻结候选集和硬约束下，哪些抓取工况通过逆运动学与冲量可接受性预筛，失败由什么原因触发，哪些候选进入 Pareto 集？

## 模型与范围

- 输入：目标/抓取候选、B601 几何与质量、硬约束和柔性评估接口。
- 模型：候选枚举、IK、冲量/约束筛选和柔性求解状态记录。
- 输出：候选状态、失败码、代表工况和 Pareto 前沿。
- 排除：全任务策略优选、最终柔性认证、正式安全域和总体 PASS。

## 机器证据

| 指标 | Gate 值 |
|---|---:|
| 总工况 | 72 |
| IK 可行 | 69 |
| admissible | 24 |
| Pareto 候选 | 16 |
| `IK_FAIL` | 3 |
| `IMPULSE_EXCEED` | 45 |
| `FLEX_SOLVER_FAIL` | 2 |
| `condition3_any_bucket_pass` | `true` |

柔性状态计数为：`OK=62`、`RETRY_OK_rtol1e-5=5`、`SKIPPED_INADMISSIBLE=3`、`FLEX_SOLVER_FAIL=2`。

## 可用于论文的表述

- 可写：在 72 个冻结候选中，69 个 IK 可行、24 个满足 admissible 条件、16 个进入 Pareto 前沿。
- 可写：主要失败码为冲量超限，另有 IK 和柔性求解失败。
- 禁止写：`sim09` 总体 Gate 已通过。
- 禁止写：24 个 admissible 候选均为任务安全候选。
- 禁止写：柔性求解状态等价于 ANCF 最终认证。

## 参数与假设

- 硬阈值仍受暂定/未验证参数影响。
- Gate JSON 没有 `verdict`/`overall` 字段，所以资产分类保持 `LIMITED`。
- 该模块的候选预筛不能替代后续任务资源、策略和安全 Gate。

## 上下游接口

- 上游：几何/质量/抓取点 SSOT 与 `sim06` 捕获冲量接口。
- 下游：`sim10` 任务可行域，以及 e15/e16 候选覆盖。
- Paper 1 角色：方法/候选生成支撑，不作为总体科学 PASS。

## 解锁条件

只有新增明确的全局科学 verdict 合同、阈值来源升级并完成独立复核后，才可讨论升级 `VERIFIED`。

## 来源

- `30_simulation/sim_09_grasp_evaluator/results/e1_gate_check.json`
- `20_engineering/config/grasp_evaluator/hard_constraints_v1.yaml`
- `20_engineering/config/geometry/arm_b601_v1.yaml`

`last_verified_head: b75352c1c226c0f3e9a4bc9c469b766e06f41616`

