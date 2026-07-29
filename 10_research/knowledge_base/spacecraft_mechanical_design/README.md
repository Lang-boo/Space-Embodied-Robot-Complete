# Spacecraft Mechanical Design Knowledge Base

> `STATUS: LOCAL_ENGINEERING_KNOWLEDGE_BASE_READY`  
> `AUTHORITY: NAVIGATION_AND_DESIGN_TRANSFER_ONLY`  
> `SCIENTIFIC_GATE: false`  
> `CAD_OR_PHYSICS_AUTHORITY: false`

## 用途

本知识库服务于“12U 自主在轨服务航天器 V2.0 机械架构”及其后续人工批准的 CAD 工作。它帮助本地 Agent 区分：

- 标准规定了什么；
- 历史任务案例展示了什么系统分层；
- 哪些模式可以迁移为本项目设计提案；
- 哪些项目参数仍未知；
- 哪些内容不能进入飞行、制造、动力学或科学证据链。

它不替代：

- `20_engineering/config/geometry/`；
- `coordinate_frame_definition_v0.md`；
- accepted B601 URDF/STL；
- Gate JSON、原始结果和 A4-B1 evidence seal；
- 具体发射服务商、结构分析、试验或硬件资格。

## Agent 启动顺序

1. 读 [`knowledge_contract.yaml`](./knowledge_contract.yaml)；
2. 读 [`source_registry.yaml`](./source_registry.yaml)；
3. 读 [`01_CubeSat_standard/cubesat_structure_and_integration_rules.md`](./01_CubeSat_standard/cubesat_structure_and_integration_rules.md)；
4. 读 [`02_servicing_cases/case_transfer_cards.md`](./02_servicing_cases/case_transfer_cards.md)；
5. 按任务进入结构、机器人接口或 CAD 规则；
6. 读 [`06_agent_protocol/blocked_unknowns.yaml`](./06_agent_protocol/blocked_unknowns.yaml)；
7. 返回原始 SSOT/Gate/hash 核验后再输出。

## 目录

| 层 | 内容 | 不承担 |
|---|---|---|
| `01_CubeSat_standard/` | 12U 外形/接口/fit-check/部署器边界 | 发射合规认证 |
| `02_servicing_cases/` | OSAM-1、ETS-VII、DEOS 架构迁移卡 | 项目可行性证明 |
| `03_space_structure/` | 主/次结构、舱段、设备安装和维护模式 | 材料、强度、热或制造真值 |
| `04_robot_interface/` | B601 mount、反力链、接口审查 | 载荷、刚度或 FEA 结论 |
| `05_cad_rules/` | SolidWorks top-down、命名、属性、配置和证据规则 | 直接执行 CAD |
| `06_agent_protocol/` | 来源摄入、冲突裁决、未知量和审查流程 | 自动授权下一 Gate |

## 本轮关键纠正

1. `T_SM` 是服务星 `S` 到机械臂安装面 `M`；`T_SB` 现指 `S` 到自由漂浮动力学基座 `B`。
2. OSAM-1 已被 NASA 取消，只能作为历史架构案例。
3. OreSat 本地 SolidWorks 仓库是固定的历史参考；上游 README 已标记 deprecated。
4. NASA 2026 SOA 表中的 12U 尺寸 `226.3 × 226.3 × 366 mm` 与项目冻结显示 profile `340.5 × 226.3 × 226.3 mm` 不一致；当前 profile 继续标记 `NON_FLIGHT_DISPLAY_ONLY`，不能称标准 12U 合规。
5. A4-B1 已有结构化外框和三舱；V2.0 的增量是机械系统职责和接口闭环，而不是再包装一次视觉外形。

## 关联任务

- [V2.0 机械架构任务书](../../space_embodied_robotics/comp_prot_03_a4_b2_v2_mechanical_architecture/12U_autonomous_servicing_spacecraft_v2_mechanical_architecture_taskbook.md)
- [V1→V2 修正矩阵](../../space_embodied_robotics/comp_prot_03_a4_b2_v2_mechanical_architecture/v1_to_v2_correction_matrix.md)
- [专属本地 Agent](../../../.codex/agents/spacecraft-mechanical-design-agent.md)

## 当前裁决

`LOCAL_KB_READY / V2_CAD_NOT_AUTHORIZED / UNKNOWN_VALUES_NOT_FILLED`
