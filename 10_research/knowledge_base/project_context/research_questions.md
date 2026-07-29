# 研究问题登记

_本页是知识库导航摘要；完整的 Q1–Q6 问题合同、范围和解锁条件见 `10_research/research_questions/`。它不授权新仿真。_

## Paper 1 当前问题

在冻结航天器、目标、执行器预算和模型适用域内：

1. 哪些目标状态对给定策略是物理可行的？
2. 当前最先绑定的动量、姿态速率、资源或稳定性 Gate 是什么？
3. 为什么策略选择不能由单一几何操纵度或无条件算法排名决定？

当前结构裁决：`STRUCTURE_FROZEN_EVIDENCE_BINDING_INCOMPLETE`。允许继续做逐主张证据绑定、核心文献精读和已有图表重排；不授权生成新科学结果。

## 当前证据可支持的辅助问题

| 问题 | 主要来源 | 状态 |
|---|---|---|
| 捕获冲量如何改变组合体状态和资源需求 | sim_06、sim_10、sim_12 | `VERIFIED/LIMITED` |
| 理想冲量模型在有限接触带宽下如何受限 | sim_11 | `LIMITED` |
| UNKNOWN、provisional 和负结果如何进入任务裁决 | SAFE、e15、CTRL-01、Wave 1 | `VERIFIED/NEGATIVE_RESULT` |
| 文献方法与项目机器证据如何分开陈述 | manifest、阅读卡、Gate JSON | `VERIFIED/LIMITED` |

## 未来问题，不属于当前成果

| 问题 | 当前状态 | 解锁条件示例 |
|---|---|---|
| 在轨装配接口如何形成正式单源 SSOT | `BLOCKED` | HAG-A、RF-1/2/3 与 success schema 闭合 |
| 带界不确定目标的状态估计、物理筛选和拒绝如何形成桥接闭环 | `PLANNED_SCOPE_ONLY` | 路线名为 `BRIDGE-UT`，绑定 Q3+Q4，不新增 Q；先冻结状态信封、UQ、OOD、候选基准和 SAFE 扩展合同 |
| Q6 预制接口模块装配何时可从 5D 接近进入 6D 锁紧 | `PLANNED_SCOPE_FROZEN_EXECUTION_BLOCKED` | 见 `10_research/research_questions/Q6_on_orbit_assembly.md`；先 AG0，后 AG1–AG5 |
| 连续多点接触和卡滞如何资格化 | `BLOCKED` | 正式 ASM-00 通过后才可启动 ASM-01 |
| 分阶段 5D/6D 装配控制如何验证 | `BLOCKED` | ASM-00/01、执行器实测和授权闭合 |
| markerless 感知如何跨越合成—真实域差 | `PLANNED` | 数据、协议和项目级 HIL Gate 获批 |
| VLA 如何安全生成候选技能 | `PLANNED` | 只能接入候选层，必须保留确定性工具与 SAFE 门 |
| 实时 DT3/DT4 如何建立 | `BLOCKED` | 统一状态流、时钟、双向接口和 HIL Gate |

## 来源

- [`完整科学问题树`](../../research_questions/README.md)
- [`paper_structure_plan.md`](../../00_project_architecture/paper_structure_plan.md)
- [`experiment_roadmap.md`](../../00_project_architecture/experiment_roadmap.md)
- [`dual_mission_literature_synthesis.md`](../../on_orbit_assembly/dual_mission_literature_synthesis.md)
- [`空间具身机器人研究总路线`](../../space_embodied_robotics/research_roadmap.md)
