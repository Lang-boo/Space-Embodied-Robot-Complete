# sim10 任务可行域知识卡

## 身份

- 模块路径：`30_simulation/sim_10_mission_feasibility/`
- 资产分类：`VERIFIED`（仅限冻结合同）
- 原始 Gate：`SIM10_GATES_PASS`
- Gate 文件：`30_simulation/sim_10_mission_feasibility/results/sim_10_gate_check.json`
- Gate SHA-256：`367078aa79853591b8da276f047c8c4fdbc4017e5136680fe90ad3432cc14265`
- 柔性状态：`UNKNOWN_NOT_IN_CRITERIA`

## 科学问题

在冻结目标、杠杆、转速、质量比和执行机构档位的扫描空间内，捕获后状态落入哪一种任务可行性区域，边界由速率还是资源约束控制？

## 模型与范围

- 输入：`20_engineering/config/mission_feasibility/scan_v0.yaml` 及其冻结依赖。
- 模型：捕获后组合体动量/惯量、姿态速率和执行机构资源账本。
- 输出：物理点分类、边界和与 sim06/sim08 的锚点交叉检查。
- 排除：柔性 Gate、硬件实测能力、概率成功率和完整轨道交会。

## 机器证据

| 指标 | Gate 值 |
|---|---:|
| 物理点 | 9,002 |
| `WHEELS_ONLY_FEASIBLE` | 6,323 |
| `THRUSTER_REQUIRED_FEASIBLE` | 730 |
| `INFEASIBLE_RATE` | 1,858 |
| `INFEASIBLE_RESOURCE` | 91 |
| 最大线动量残差 | `2.0937e-16` |
| 最大角动量残差 | `6.0298e-16` |

Gate X1–X4 与冻结哈希 Gate 均通过。X2 同时如实记录设计预期“边界随杠杆参数单调”在过渡质量比窄带内被精确求解器证伪；Gate 只判定该浅坑低于当前图网格的标签分辨率，并未删除负结果。

## 可用于论文的表述

- 可写：冻结扫描合同下形成四类任务可行区域。
- 可写：区域边界由捕获后速率和执行机构资源共同决定。
- 可写：过渡窄带存在已记录的浅非单调行为，且未改变当前离散区域标签。
- 禁止写：区域计数是真实任务发生概率。
- 禁止写：所有参数均来自 COTS 实物。
- 禁止写：已得到柔性航天器捕获可行域。

## 参数与假设

- 执行机构档为 sim08 placeholder CLASS 值。
- `t_detumble_max=3600 s` 为暂定任务假设。
- G3 致密球类没有 CAD 锚点。
- 杠杆参数定义与设计书符号存在已记录口径差异。

## 上下游接口

- 上游：sim06 捕获冲量锚点、sim08 执行机构预算、e15 阈值登记。
- 下游：sim12 策略比较、Paper 1 可行域图和 SAFE 合同。
- Paper 1 角色：主证据 C1/C2。

## 解锁条件

若目标模型、执行机构、柔性判据或阈值发生变化，必须新建扫描合同并重跑；不得覆盖本 Gate。

## 来源

- `30_simulation/sim_10_mission_feasibility/results/sim_10_gate_check.json`
- `20_engineering/config/mission_feasibility/scan_v0.yaml`
- `30_simulation/sim_06_capture_impulse/results/capture_impulse_matrix_v0.csv`
- `30_simulation/sim_08_detumble_actuator_budget/results/actuator_budget_sweep.csv`

`last_verified_head: b75352c1c226c0f3e9a4bc9c469b766e06f41616`

