# e15 ANCF 认证知识卡

## 身份

- 模块路径：`30_simulation/e15_ancf_certification/`
- 资产分类：`NEGATIVE_RESULT / BLOCKED`
- 原始 Gate：`REPEAT_ANCF_CERTIFICATION`
- Gate 文件：`30_simulation/e15_ancf_certification/results/gate_summary.json`
- Gate SHA-256：`aab4d609e219279c2563c8a38743ac1784bbf16de399d5b8798439b0ac2dca80`

## 科学问题

ANCF 柔性求解是否在离散化、低振幅诊断和最终安全候选交叉求解层面满足认证合同？

## 模型与范围

- 检查：网格/时间步/脉冲趋势、历史状态分类、低振幅诊断和最终候选交叉求解。
- 关键规则：诊断锚点不能冒充最终安全候选。
- 排除：在没有核心安全候选时生成虚构最终候选，或把低振幅 PASS 当成整体认证。

## 机器证据

| 子项 | 结果 |
|---|---|
| 离散化趋势 Gate | PASS |
| 低振幅诊断 | 8/8 完成，Gate PASS |
| 历史分类 | 7/7 已分类，无 silent zero |
| 历史交叉求解诊断 | 6 个比较；最大相对差 `0.056373494...`，未全部低于 5% |
| 最终候选交叉求解 | `available=false`，Gate FAIL |
| 总体 | `REPEAT_ANCF_CERTIFICATION` |

5.637% 是**历史诊断**最大相对差，而非最终候选结果；最终候选不存在，因为冻结 E1.5 的安全候选为 0。

## 可用于论文的表述

- 可写：离散化和低振幅诊断完成，但整体认证仍为 REPEAT。
- 可写：fail-closed 规则阻止诊断锚点冒充最终候选。
- 禁止写：ANCF 已通过 5% 交叉求解认证。
- 禁止写：低振幅 Gate PASS 等于真实捕获候选 PASS。
- 禁止写：5.637% 是当前最终候选误差。

## 参数与假设

- 最终候选 Gate 限为 5%。
- 低振幅诊断 Gate 限为 10%，其用途不同，不能混用。
- 文献 `gerstmayr2013ancfreview` 本地 PDF 仍缺；文献缺口不改变机器 REPEAT。

## 上下游接口

- 上游：e15 core 安全候选。
- 下游：柔性安全域认证；当前阻塞。
- Paper 1 角色：限制与负结果，不是正式贡献结论。

## 解锁条件

需要合法的核心安全最终候选，并按冻结/新预注册的交叉求解合同完成候选级认证；不得用低振幅诊断替代。

## 来源

- `30_simulation/e15_ancf_certification/results/gate_summary.json`
- `30_simulation/e15_ancf_certification/config/certification_v1.yaml`
- `30_simulation/e15_core_coverage/results/core_gate_check.json`
- `50_literature/references/manifest.yaml`

`last_verified_head: b75352c1c226c0f3e9a4bc9c469b766e06f41616`

