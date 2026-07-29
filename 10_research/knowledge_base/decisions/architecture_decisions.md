# 架构决策登记

> 本页索引已经形成的架构与治理决策，不改变任何科学 Gate。

| ID | 决策 | 状态 | 依据与边界 |
|---|---|---|---|
| ADR-001 | 科学结论以最终 Gate JSON、原始结果和绑定哈希为最高证据 | `FROZEN` | 摘要、PPT、测试和知识库均不能覆盖 Gate |
| ADR-002 | 采用 L0 任务、L1 安全、L2 控制、L3 世界模型、L4 候选、L5 验证的六层架构 | `FROZEN` | L4 不拥有命令或授权权力 |
| ADR-003 | 竞赛主链固定为可行域→策略→SAFE→离线解释 | `FROZEN` | 装配、VLA、实时 DT 和硬件不作为当前完成项 |
| ADR-004 | 负结果原样保留 | `FROZEN` | e15、CTRL-01、Wave 1 等 REPEAT 不因展示需要被改写 |
| ADR-005 | `10_research/integration/` 保留为治理域；离线 dashboard 归入 `70_tools/research_dashboard/` | `VERIFIED` | REORG03-A 已完成路径与哈希验收 |
| ADR-006 | 历史 ASM-00 名称不代表正式 SSOT，比赛期只增加职责占位、不物理迁移 | `CURRENT` | 历史 Gate 与路径绑定保持不动 |
| ADR-007 | 根目录不再新增一般文档，外来资料进入 `01_project/inbox/` | `CURRENT` | 路径锁定历史输入保留原位直到正式解除绑定 |
| ADR-008 | `10_research/knowledge_base/` 采用薄索引，不建立第二套状态、题录、阅读卡或 Gate | `CURRENT` | 任何冲突回到 canonical 来源裁决 |
| ADR-009 | 长期路线采用“任务能力轴 × 自主性轴”，线性 Stage 只作叙事，不继承 PASS | `CURRENT` | BRIDGE-UT 与 Q6-L1 可并行建合同，均需独立 Gate 与授权 |
| ADR-010 | Physics Agent 知识入口位于 `10_research/knowledge_base/physics_agent/` | `CURRENT` | 根目录不新增 `physics_agent/`，薄入口不复制模型、结果或题录 |
| ADR-011 | Physics Tool 当前只定义为确定性、证据绑定的未来评价接口 | `CURRENT` | 草案冲突未闭合、工具未实现；不得称 foundation model 或执行授权系统 |

## 来源

- [`system_architecture.md`](../../00_project_architecture/system_architecture.md)
- [`agent_management_plan.md`](../../00_project_architecture/agent_management_plan.md)
- [`PROJECT_MAP.md`](../../../PROJECT_MAP.md)
- [`reorg03a_report.md`](../../../01_project/governance/reorg03a_report.md)
