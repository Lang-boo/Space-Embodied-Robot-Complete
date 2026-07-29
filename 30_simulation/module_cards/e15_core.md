# e15 core 覆盖与安全候选知识卡

## 身份

- 模块路径：`30_simulation/e15_core_coverage/`
- 资产分类：`NEGATIVE_RESULT`
- 覆盖 Gate：`P0_A_CORE_COVERAGE_PASS`
- 科学裁决：`REPEAT_CORE_NO_SAFE_CANDIDATE`
- Gate 文件：`30_simulation/e15_core_coverage/results/core_gate_check.json`
- Gate SHA-256：`761798e52ead35f8bf6200034af088e85f7bb9085c71d0883bf1e70c1cffe3a7`
- `next_stage_authorized=false`

## 科学问题

冻结 E1.5 的 72 个候选是否被完整、无静默缺失地分类；在当前阈值下是否存在可送入最终柔性认证的安全候选？

## 模型与范围

- 覆盖层：72 行候选必须全部获得明确状态和唯一主绑定约束。
- 核心数值层：仅对几何有效行进行核心安全判定。
- 排除：对几何无效行运行 ANCF、放宽阈值或用诊断锚点代替最终候选。

## 机器证据

| 指标 | Gate 值 |
|---|---:|
| 总行数/唯一 case | 72/72 |
| `GEOMETRY_INVALID` | 66 |
| `CORE_UNSAFE` | 6 |
| 安全候选 | 0 |
| 证据缺失 | 0 |
| ANCF 执行 | `false` |
| 阈值登记状态 | `PROVISIONAL` |

主绑定约束为 `IK_UNREACHABLE=66` 和 `POST_CAPTURE_RATE_EXCEEDS_LIMIT=6`。

## 可用于论文的表述

- 可写：覆盖 Gate 通过，72 行均被明确分类且无证据缺失。
- 可写：在当前冻结阈值下安全候选为 0，科学裁决为 `REPEAT_CORE_NO_SAFE_CANDIDATE`。
- 可写：负结果被保留并阻止了不合格候选进入 ANCF 最终认证。
- 禁止写：E1.5 总体通过。
- 禁止写：覆盖 PASS 等于科学 PASS。
- 禁止写：没有 ANCF 结果等于柔性响应为零。

## 参数与假设

- 阈值登记整体状态为 `PROVISIONAL`，且 `thresholds_widened=false`。
- 66 个几何无效行显式标记为不适用核心数值，而非静默丢弃。

## 上下游接口

- 上游：sim09 候选、硬约束和阈值登记。
- 下游：e15 ANCF；因安全候选为 0，最终候选认证不可用。
- Paper 1 角色：fail-closed 与负结果证据 C4。

## 解锁条件

不能通过放宽现有阈值解锁。需要新的、预注册且物理有据的候选生成/设计变更任务，并保留本负结果。

## 来源

- `30_simulation/e15_core_coverage/results/core_gate_check.json`
- `30_simulation/e15_core_coverage/config/threshold_registry_core_v1.yaml`

`last_verified_head: b75352c1c226c0f3e9a4bc9c469b766e06f41616`

