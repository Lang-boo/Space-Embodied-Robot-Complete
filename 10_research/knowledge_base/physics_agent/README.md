# Physics Agent 薄知识入口

> 状态：`NAVIGATION_ONLY_PLANNING_AGENT`。本目录替代在项目根目录新建 `physics_agent/` 的建议。它只路由到既有真值、合同和阅读资产，不复制模型、结果、Gate、PDF 或题录。

## 启动顺序

1. 读[任务与禁止外推边界](../project_context/mission.md)；
2. 读[当前状态速查](../project_context/current_state.md)；
3. 读[Physics-Gated Agent 规划冻结](../../space_embodied_robotics/physics_gated_agent_plan.md)；
4. 如任务涉及比赛 Prototype，先读 [Space Embodied Agent V1 研究合同](../../space_embodied_robotics/space_embodied_agent_v1_contract.md)，再读 [COMP-PROT-02 数字本体架构入口](../../space_embodied_robotics/comp_prot_02/README.md) 和 [COMP-PROT-03-A0/A1 数字机体知识入口](../../space_embodied_robotics/comp_prot_03_a0_a1/README.md)；当前仅为 `DIGITAL_MODEL_ARCHITECTURE_ONLY`；
5. 按任务进入下表的 canonical 来源；
6. 数值、PASS、REPEAT、授权与哈希必须回到原始 Gate/config/manifest 核对。

## 领域路由

| 领域 | Canonical 入口 | 当前边界 |
|---|---|---|
| dynamics | [Paper 1 理论链](../../theory_graph/paper1_theory_chain.md)、[模块卡](../../../30_simulation/module_cards/README.md) | 只读冻结模型和 Gate，不重算 |
| contact/flexibility | [Q2](../../research_questions/Q2_flexible_coupling.md)、[sim_11/e15 模块卡](../../../30_simulation/module_cards/README.md) | provisional 与负结果原样保留 |
| spacecraft/resources | [参数登记](../../../20_engineering/parameter_registry/README.md)、[Q1/Q3](../../research_questions/README.md) | 来源和置信度不等于参数转正 |
| manipulation | [迁移合同](../../space_embodied_robotics/servicing_to_assembly_transition.md)、[任务分类](../../space_embodied_robotics/task_taxonomy.md) | BRIDGE-UT 为计划线，无独立 Gate |
| assembly | [Q6 合同](../../research_questions/Q6_on_orbit_assembly.md)、[ASM-00 Gate](../../../30_simulation/asm_00_interface_preflight/results/asm_00_gate_check.json) | AG0/ASM-01/02 保持 BLOCKED |
| VLA/embodied AI | [Q4](../../research_questions/Q4_embodied_intelligence.md)、[VLA 草案](../../vla/vla_generalization_plan.md)、[Prototype V1 合同](../../space_embodied_robotics/space_embodied_agent_v1_contract.md)、[数字本体架构](../../space_embodied_robotics/comp_prot_02/README.md)、[数字机体 manifest/评审协议](../../space_embodied_robotics/comp_prot_03_a0_a1/README.md) | 合同/架构态；模型一致性仍 blocked，不直控、不授权、不代表实现 |
| safety | [Gate 逻辑](../simulation/gate_logic.md)、[SAFE 模块卡](../../../30_simulation/module_cards/README.md) | SAFE PASS 不等于下游授权 |
| papers | [Paper Knowledge Agent](../papers/README.md)、[控制器状态](../papers/controller_state.yaml) | 文献证据与项目 Gate 分层 |
| roadmap | [总路线](../../space_embodied_robotics/research_roadmap.md)、[研究与文献队列](../../space_embodied_robotics/research_learning_and_literature_queue.md) | 规划不自动触发实施 |

## Agent 入口

- 总控研究 Agent：[`.codex/agents/space-embodied-intelligence-research-agent.md`](../../../.codex/agents/space-embodied-intelligence-research-agent.md)
- Physics Tool 合同审计角色：[`.codex/agents/physics-agent-architect.md`](../../../.codex/agents/physics-agent-architect.md)
- 数字机体多智能体评审 Chair：[`.codex/agents/digital-body-model-review-chair.md`](../../../.codex/agents/digital-body-model-review-chair.md)
- 文献总控：[`.codex/agents/paper-knowledge-orchestrator-agent.md`](../../../.codex/agents/paper-knowledge-orchestrator-agent.md)

总控 Agent 负责路由和证据边界；两个专项 Agent 不维护平行状态文件。

## 强制拒绝

- 把 `DRAFT_NOT_IMPLEMENTED` 写成已实现工具；
- 把 Physics Tool 称为 foundation model；
- 把 VLA/自然语言输出写入执行器；
- 把 UNKNOWN、OOD、过期或验签失败转成允许；
- 自签 HAG、修改 Gate/阈值或重算冻结结果；
- 创建第二套 Q 编号、manifest、阅读卡库或项目状态。
