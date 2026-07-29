# Evidence Map — Space Embodied Intelligence Research Report V1.0

**生成日期：** 2026-07-29  
**用途：** 约束报告大纲、技术路线、创新点和现状盘点中的事实声明。  
**优先级：** 机器 Gate JSON > 冻结输入/授权记录 > 当前状态报告 > 研究综合/规划 > 可视化与演示。  
**规则：** 测试通过、文件存在或视觉上“像完成”均不能自动升级科学或工程状态。

## A. 项目与研究架构

| ID | 权威文件 | 当前状态/用途 | 可支持声明 | 不支持声明 |
|---|---|---|---|---|
| E01 | `CLAUDE.md` | 项目级工作约束与主线 | 12U+B601 主线、证据纪律、当前仿真链 | 替代机器 Gate |
| E02 | `01_project/competition/PROJECT_ONBOARDING_PACKAGE/PROJECT_TRUTH_INDEX.json` | 当前真值索引 | 权威文件入口、版本和哈希映射 | 自动关闭 FAIL/HOLD |
| E03 | `10_research/on_orbit_assembly/dual_mission_literature_synthesis.md` | 双任务研究综合 | 一套平台、两套工具、两条状态机、安全核架构 | 双任务系统已实现 |
| E04 | `10_research/00_project_architecture/system_architecture.md` | 体系架构资产 | 分层模块与接口 | 运行时服务已部署 |
| E05 | `10_research/framework_convergence/canonical_architecture.md` | 已收敛架构 | 捕获主线与后续扩展的层级关系 | 后续 Wave 已授权 |
| E06 | `10_research/framework_convergence/state_truth_report.md` | 当前总状态 | VERIFIED/LIMITED/PLANNED/REPEAT 边界 | 覆盖更新的机器 Gate |

## B. B601 与机械数字线程

| ID | 权威文件 | 当前状态/数值 | 可支持声明 | 不支持声明 |
|---|---|---|---|---|
| E10 | `20_engineering/cad/spacecraft_layout/arm_b601_v1/arm_b601_v1.urdf` | SHA-256 `1BC2...C164` | 10 links、9 joints、6R+1F+2P；数字模型质量 `4.6955559493429862 kg` | 实物称重、物理 BOM、原生 CAD Mate |
| E11 | `20_engineering/cad/B5_0_B601_space_manipulator_candidate/01_KINEMATICS/accepted_chain.json` | accepted URDF 可读抽取 | root、轴、限制、惯性检查 | 飞行零位、实物标定 |
| E12 | `20_engineering/cad/B5_1_B601_interface_closure_candidate/07_VERIFICATION/B51_GATE.json` | `B51_REVISE_INTERFACE_COLLISION` | G2 `FAIL_GEOMETRY_REDESIGN_REQUIRED`；28 OPEN | 接口闭合、B51 accepted |
| E13 | `B51R1_PHASE1_START_PACKAGE/B51R1_PHASE1_AUTHORIZATION.yaml` | `AUTHORIZED_WITH_FAIL_CLOSED_CONDITIONS` | Phase1 获准执行；25° clocking 仅候选轨 | Phase1 已验收 |
| E14 | `20_engineering/cad/B5_1R1_B601_interface_native_rework_candidate/07_VERIFICATION/B51R1_PHASE1_INTERMEDIATE_GATE_20260729.json` | `INTERMEDIATE_GATE_PARTIAL_PASS_WITH_SOLIDWORKS_SESSION_HOLD` | 基线隔离、耐久测量和中性见证 | 原生运动机构已生成/验收 |
| E15 | `20_engineering/cad/B5_1R1_B601_interface_native_rework_candidate/05_H10/B51R1_H10_PHASE1_STATUS_CURRENT.json` | `H10_OPEN_0_OF_28` | 28 行均未关闭 | 中性 STEP 获得 H10 信用 |
| E16 | `20_engineering/cad/B5_1R1_B601_interface_native_rework_candidate/06_T005/B51R1_T005_EXECUTION_READINESS_CURRENT.json` | `NOT_READY_NOT_RUN` | T005-A/B/C 均未运行 | G3 PASS、完整原生 6R+2P |
| E17 | `structure/BOM_12U.yaml` | `STRUCTURE_CONFIG_ISSUE_B601_STOW_Z_AND_SOLAR_PACKAGE_WIDTH` | 20 项物理质量均 placeholder；B601 仅模型参考 | 物理质量余量 |
| E18 | `structure/MASS_BUDGET.md` | `UNSOURCED_BLOCKED` | 质量上限/物理总质量未闭合 | 12U 质量合规 |
| E19 | `structure/INTERFACE_ARM_BUS.yaml` | 多项 blocked；`238.3 mm > 226.3 mm` 负证据 | 双轨位置与收拢/接口阻塞 | 部署器、收拢或飞行包络合格 |
| E20 | `20_engineering/design_inputs/v2_2_physical_architecture/gate_0_ruling_record.yaml` | 显示/机构轨 366.0 mm；动力学轨 340.5 mm / 185.25 mm | 双轨分离、V2.2 L1→L3 授权 | 静默混用或反哺动力学 SSOT |

## C. 捕获物理、控制与安全

| ID | 权威文件 | 当前裁决/锚点 | 可支持声明 | 不支持声明 |
|---|---|---|---|---|
| E30 | `30_simulation/sim_05_free_floating_arm/README_sim_05.md` | `VERIFIED / LIMITED`；基座峰值约 `19.20°` | 自由漂浮动力学基准 | 飞行轨迹；q2=+60° 超 URDF 上限 |
| E31 | `30_simulation/sim_06_capture_impulse/tests/verification_report_v0.md` | 150 kg：`3.06333049458°/s`、`3.65099263555 N·m·s` | 理想刚性塑性捕获的动量交换 | 柔顺接触安全 |
| E32 | `30_simulation/e15_ancf_certification/results/gate_summary.json` | `REPEAT_ANCF_CERTIFICATION`；最大差 `5.637349% > 5%` | 候选柔性认证未通过 | 柔性候选已认证 |
| E33 | `30_simulation/sim_08_detumble_actuator_budget/assumptions.yaml` | 全部执行器数值为 placeholder CLASS | 暂定消旋资源估算 | COTS 已选定、硬件可行 |
| E34 | `30_simulation/sim_10_mission_feasibility/results/sim_10_gate_check.json` | `SIM10_GATES_PASS`；9002 点 | 冻结刚体/资源范围的任务可行域 | FLEX 已进入判据、硬件认证 |
| E35 | `30_simulation/sim_11_coupled_dynamics/results/sim_11_gate_check.json` | `SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS` | 有限带宽耦合和接触时间敏感性 | 在线/学习型/泛化世界模型 |
| E36 | `30_simulation/sim_12_strategy_feasibility/results/sim_12_gate_check.json` | `SIM12_PHASE1_GATES_PASS`；16 cells | 最优策略由 binding gate 决定 | 无条件策略排名、柔性结论 |
| E37 | `30_simulation/safety_00_runtime_gate/results/safety_00_gate_check.json` | 模块 `PASS`；47/47；16/16；`UNKNOWN→ALLOW=0` | 冻结契约下 fail-closed 行为 | 生产/飞行认证、下游执行授权 |
| E38 | `30_simulation/control_01_end_effector_tracking/results/control_01_gate_check.json` | `REPEAT`；6 PASS / 4 REPEAT | 真实负结果和重复条件 | 末端控制全面闭合 |
| E39 | `30_simulation/control_02_base_attitude/results/control_02_gate_check.json` | provisional；7/16 稳定 | 暂定 L1 动量执行器范围 | L0 硬件有效性 |
| E40 | `10_research/partner_requirement_closure/wave1_results/wave1_gate_check.json` | `WAVE1_REPEAT` | 集成科学 Gate 未通过 | 测试 PASS 等于 Wave1 通过 |

## D. 抓点、Demo、具身智能与在轨建造

| ID | 权威文件 | 当前状态 | 可支持声明 | 不支持声明 |
|---|---|---|---|---|
| E50 | `30_simulation/sim_09_grasp_evaluator/results/e1_gate_check.json` | 72 例、69 IK、24 admissible、16 Pareto；无全局 final verdict | 有限抓点评价资产 | 抓取系统 PASS、formal-safe 候选 |
| E51 | `10_research/competition_convergence/competition_gate_check.json` | `COMPETITION_DEMO_READY` 17/17；`command_emitted=false` | 确定性 DT2 离线证据回放 | 实时/硬件/设备命令闭环 |
| E52 | `10_research/space_embodied_robotics/space_embodied_agent_v1_contract.md` | 本地规划合同 | 候选技能接口和 fail-closed 设计 | VLA/Agent 已实现 |
| E53 | `10_research/space_embodied_robotics/physics_gated_agent_plan.md` | 本地规划 | Physics-Gated Agent 路线 | 可运行的 Physics Tool |
| E54 | `10_research/vla/tool_contract_draft.yaml` | 草案，语义冲突未清 | 历史接口思路 | 正式 SSOT、已部署服务 |
| E55 | `30_simulation/asm_00_interface_preflight/results/asm_00_gate_check.json` | `ASM00_AG0_BLOCKED_BY_INTERFACE` | 装配前置接口阻塞 | 自主在轨建造已启动/通过 |

## E. 允许直接写入摘要的总括句

> 当前已形成经机器 Gate 约束的自由漂浮动力学、捕获冲量、任务可行域、有限带宽刚柔耦合、策略选择与运行时安全证据链；但柔性候选认证、末端控制和 Wave1 仍保持 REPEAT，多项执行器、接触和模态参数仍为 provisional/placeholder。因此，现阶段成果属于物理约束的离线数值证据、架构与局部 DT2 回放，不构成硬件有效性、飞行认证、实时数字孪生或自主在轨执行证明。

## F. 禁止声明

- 已完成空间碎片清除、完整消旋、转移或离轨；
- 已完成自主在轨建造；
- 已实现 VLA/具身智能闭环或 Physics Tool 服务；
- SAFE-00 PASS 等于生产或执行授权；
- 已有真实机械臂视觉抓取闭环；
- 已有 formal-safe 抓取候选；
- sim_10/sim_12 已考虑 FLEX；
- B5.1 已验收、H10 已关闭或 T005 已通过；
- 数字模型质量等于实物称重或物理 BOM；
- 366 mm 显示轨等于 12U/部署器飞行合规；
- 测试 PASS 自动覆盖 `REPEAT / HOLD / FAIL / UNKNOWN`。

