% Space Embodied Robot Technical Onboarding Book V1.0
% 主文档 — build_pdf.py / build_docx.py 的内容源
% 约定: <!-- PAGE --> 分页; ![Figure N: 图注](路径) 图片; > 状态横幅; 表格为标准 md

# Cover

# Space Embodied Robot

## 自由漂浮空间服务航天器具身智能机械臂系统

### Technical Onboarding Package · V1.0

中国研究生未来飞行器创新大赛(第十二届) · 提交硬截止 2026-09-01
生成日期 2026-07-29 · 全部内容严格基于本地仓库真值, 未重新设计项目

> 当前工程裁决: B51_REVISE_INTERFACE_COLLISION — 未授权任何 COMPLETE / FLIGHT_READY / MANUFACTURING_READY 声明

![Asset: 航天器+真实B601臂 STOWED 集成视图(V2.2 工程线, 接口/收拢资格仍 HOLD)](../ASSETS/b601_integrated_stowed.png)

![Asset: V2.2 NATIVE 冻结 STOW 等轴视图(frozen_v22)](../ASSETS/asset_v22_iso_stowed_01.png)

![Asset: vendor B601 真实几何 q0 参考渲染(q0 非批准发射收拢矢量)](../ASSETS/b601_vendor_q0.png)

<!-- PAGE -->

# Chapter 1  项目一句话理解

> 一句话: 用 12U 自由漂浮服务星 + reBot B601 机械臂, 自主捕获翻滚非合作目标 — 并且"抓住之后还能稳得住"。

## 1.1 一页视觉摘要

- **输入**: 非合作旋转目标 — 150 kg 碎片 / 22 kg 目标星, 无配合接口, 自由翻滚
- **问题**: 捕获 ≠ 消旋 — 抓住瞬间组合体带着全部角动量继续转
- **解决**: 动力学约束 + 机械设计 + SAFE 决策 + 具身智能, 四条线同时闭环

![Figure 1: 系统总体架构 — 任务链与各环状态(状态以机器 Gate JSON 为准)](../FIGURES/fig01_system_architecture.png)

## 1.2 为什么难(三条已验证证据)

| 证据 | 数字 | 含义 | 状态 |
|---|---|---|---|
| sim_05 自由漂浮臂 | 臂致基座姿态扰动峰值 19.20°, 动量守恒 7.3e-17 | 自由漂浮耦合不可忽略 | PASS |
| sim_06 捕获冲量 | 碎片 @3°/s 捕获后 3.06°/s | 捕获 ≠ 消旋 | PASS(刚体边界) |
| sim_08 消旋预算 | \|H_c\| = 3.65 N·m·s = 12× 轮组容量 | 150 kg 碎片必须推力器消旋 | PASS |
| sim_07 柔性帆板 | 点捕获激振 vs 刚性锁定 ≈ 92× | 帆板柔性不可忽略(模态参数为占位) | PASS(参数占位) |

![Asset: sim_06 捕获后角速度分布(刚体边界, 非飞行验证)](../ASSETS/asset_sim06_ratemap_01.png)

![Asset: sim_08 消旋角动量 vs 轮组容量(12×)](../ASSETS/asset_sim08_wheels_01.png)

## 1.3 这不是单纯机械臂设计

研究链: **目标识别 → 任务规划 → 动力学可行性判断(sim_10/sim_12) → 机械臂运动 → 接触捕获(sim_11) → 组合体稳定(SAFE-00/CTRL-02)**。Paper 1 定案: 柔性耦合捕获任务可行域。

<!-- PAGE -->

# Chapter 2  航天器总体

> 12U 级服务平台 · 三舱布局 · 下置书页式太阳翼 · 顶部 B601 收拢走廊 — V2.2 NATIVE 为冻结基线(Level 0)。不修改 CAD。

## 2.1 平台组成

![Asset: V2.2 总装等轴快照(v22_engineering 参考级)](../ASSETS/spacecraft_v22_full_assembly.png)

| 区域 | 说明 |
|---|---|
| Service bus | 中舱平台设备区, 三舱布局主体 |
| Solar wing | 下置书页式太阳翼(收拢/展开/单翼故障多态) |
| Manipulator | 顶部 B601 收拢走廊, 25° clocking |
| Payload area | 前主承载区域 + 后腕部支撑 |

![Figure 2: 12U 航天器组成示意(CONCEPTUAL ONLY — 真实几何以 V2.2 CAD 截图为准)](../FIGURES/fig02_spacecraft_composition.png)

## 2.2 V2.2 冻结视图(frozen_v22)

![Asset: V2.2 NATIVE STOW 等轴](../ASSETS/asset_v22_iso_stowed_01.png)

![Asset: V2.2 顶视](../ASSETS/asset_v22_top_01.png)

![Asset: V2.2 Y0 剖面(三舱布局)](../ASSETS/asset_v22_section_Y0_01.png)

![Asset: V2.2 四分之一剖切](../ASSETS/asset_v22_cutaway_01.png)

## 2.3 构型状态机 — 验证状态全部为 HOLD

| 状态 | 定义 | 验证状态 |
|---|---|---|
| STOWED | 发射收拢态 | HOLD(state_policy 为 DIAGNOSTIC_ONLY 级) |
| DEPLOYED_NOMINAL | 标称展开态 | HOLD |
| L_FAIL / R_FAIL | 左/右翼展开故障态 | HOLD(与 PARTIAL_DEPLOYMENT 几何等同, O7) |
| PARTIAL / SERVICE | 部分展开 / 在轨维护态 | HOLD |

![Asset: L_FAIL 单翼故障态顶视(v22_engineering, 验证 HOLD)](../ASSETS/asset_v22_state_lfail_01.png)

![Asset: R_FAIL 单翼故障态顶视(v22_engineering, 验证 HOLD)](../ASSETS/asset_v22_state_rfail_01.png)

> 质量预算当前裁决: UNSOURCED_BLOCKED — 旧数值仅为审计快照, 不得引用。G5 连续间隙 = HOLD_NOT_RUN。

<!-- PAGE -->

# Chapter 3  B601 空间机械臂(重点)

> 采用真实 reBot B601 vendor CAD — 不是方块模型。accepted URDF 质量 4.6955559493429862 kg 是唯一动力学权威。

## 3.1 Vendor 真实几何(v22_engineering 视图)

![Asset: vendor B601 q0 参考](../ASSETS/b601_vendor_q0.png)

![Asset: vendor B601 STOW v2(clock 25°, 候选/参考级)](../ASSETS/b601_vendor_stow.png)

![Asset: DEPLOYED_NOMINAL 静态上下文(非连续运动证据)](../ASSETS/b601_state_deployed.png)

![Asset: 航天器+真实臂 STOWED 集成](../ASSETS/b601_integrated_stowed.png)

## 3.2 动力学模型(accepted URDF)

- 拓扑: **6R + 1 fixed + 2P**(joint1–joint6 revolute, gripper_joint fixed, gripper_joint1/2 prismatic)
- 质量: **4.6955559493429862 kg** — URDF 为唯一动力学权威, 视觉 CAD 质量不得替代
- 路径: `20_engineering/cad/spacecraft_layout/arm_b601_v1/arm_b601_v1.urdf`

![Figure 3: B601 运动链 — URDF 关节命名与验证状态](../FIGURES/fig03_b601_structure.png)

![Asset: B5.0 原生运行 q0 VTK 审查图(accepted_b50)](../ASSETS/asset_b601_q0_01.png)

![Asset: B5.0 基座适配器爆炸图(accepted_b50)](../ASSETS/asset_b50_adapter_exploded_01.png)

![Asset: 安装与坐标系证据可视化](../ASSETS/mount_and_frames_evidence.png)

## 3.3 PASS / HOLD 矩阵

| 项目 | 状态 | 依据 |
|---|---|---|
| vendor STEP 解析与 link 分组 | PASS | B5.0 ACCEPTANCE_REPORT(PARTIAL_ACCEPTANCE_WITH_EXPLICIT_HOLDS) |
| q0 参考 / STOW 参考 / 航天器集成 | PASS(带显式 HOLD) | 同上 |
| URDF 映射(质量/拓扑) | accepted | B51_CAD_URDF_KINEMATIC_CONSISTENCY.json 记录; URDF 为权威 |
| 完整 6R 运动链原生验证 | HOLD | T005 仅达首位形后失败, 0/20 位形持久化; T003 仅诊断 |
| 2P 夹爪 | HOLD | G3: 2P missing |
| 原生限位(native limit mates) | HOLD | G3: native limit mates missing |
| 连续运动验证 | 未运行 | G5 HOLD_NOT_RUN |

<!-- PAGE -->

# Chapter 4  数字线程

> CAD → STEP → URDF → MuJoCo → Isaac Sim → Embodied Agent — 三层模型, 各层权威分离。

![Figure 4: 数字线程与 L0/L1/L2 三层模型(G7 = HOLD_PARTIAL_DIGITAL_THREAD)](../FIGURES/fig04_digital_thread.png)

## 4.1 三层模型纪律

| 层 | 角色 | 权威 | 状态 |
|---|---|---|---|
| L0 动力学真值 | accepted URDF(质量/拓扑) | 唯一动力学权威, 禁改 | accepted |
| L1 工程 CAD | V2.2 NATIVE 冻结基线 | 几何权威, 禁改 | frozen |
| L2 仿真模型 | sim_05/10/11/12, MJCF/USD | 结果不得回写 L0/L1 | 部分 PASS / 部分 HOLD |

![Asset: sim_10 任务可行域地图(刚体假设, FLEX=UNKNOWN)](../ASSETS/sim10_feasibility_map.png)

![Asset: sim_11 场景 A1 臂展开(PROVISIONAL 柔性/接触参数)](../ASSETS/sim11_coupled_scene_A1.png)

> 状态限定: sim_11 = SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS(T_c=20 ms 占位, 帆板模态参数占位); MJCF/USD 段 = G7 HOLD_PARTIAL_DIGITAL_THREAD。

<!-- PAGE -->

# Chapter 5  当前工程状态

> Gate Dashboard — 严格来自 B51_GATE.json(2026-07-28), 不得自行修改。

![Figure 5: B5.1 Gate Dashboard — G0–G7 逐项裁决](../FIGURES/fig05_gate_dashboard.png)

## 5.1 Gate 逐项表

| Gate | 裁决(逐字) | 状态色 | 含义 |
|---|---|---|---|
| G0 | PASS | 绿 | 基线保护 |
| G1 | HOLD_HUMAN_DECISION_REQUIRED | 橙 | 接口决策需人工(H9 Mode A/B) |
| G2 | FAIL_GEOMETRY_REDESIGN_REQUIRED | 红 | 28 项 H10 全开, 8 项 UNACCEPTABLE_COLLISION |
| G3 | HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LIMIT_MATES_MISSING | 橙 | 运动链未闭合 |
| G4 | HOLD_PHYSICAL_RESTRAINT_AND_RELEASE_INTERFACE | 橙 | HDRM/物理收拢接口未闭合 |
| G5 | HOLD_NOT_RUN | 橙 | 连续间隙未运行 |
| G6 | HOLD_NOT_RUN | 橙 | 结构分析未运行 |
| G7 | HOLD_PARTIAL_DIGITAL_THREAD | 橙 | 数字线程部分 |

> 总裁决: **B51_REVISE_INTERFACE_COLLISION** — 不是 COMPLETE, 不是 FLIGHT_READY, 不是 MANUFACTURING_READY。父裁决至今未被撤销; B5.1R1 是其下的授权返工线(Phase 0 完成, Phase 1 已授权启动)。

![Asset: Gate 原因分解证据图(40_evidence)](../ASSETS/asset_evidence_gatebreak_01.png)

![Asset: 候选状态矩阵证据图(40_evidence)](../ASSETS/asset_evidence_statusmatrix_01.png)

<!-- PAGE -->

# Chapter 6  当前最大问题(Problem Map)

> 三个核心问题: H10 接口碰撞(G2 FAIL) · G3 运动链未闭合 · H9 包络人工决策(G1 HOLD)。

## 6.1 问题 1 — H10 接口碰撞(G2 FAIL)

- 28 项 H10 接口记录全部 OPEN(0/28 CLOSED), 其中 **8 项 UNACCEPTABLE_COLLISION**
- B5.1 纵梁基准与 canonical 基准差 **4.0 mm**; 双鞍座候选距 canonical 主结构 **3.0 mm**
- 因果链(B5.1R1 Phase 0): 4 mm = 陈旧遗留基准 + 截面/层定义变化; 3 mm = 可拆板层, 不得当垫片指令
- 仓库无碰撞截图 — 本页为台账 + 候选件评审图; 碰撞可视化 = CONCEPTUAL ONLY

| H10 台账 | 数值 |
|---|---|
| 记录总数 | 28(全部 OPEN) |
| UNACCEPTABLE_COLLISION | 8 |
| 桥接适配器与旧安装件公共体积 | ≈ 92235.7 mm³ |
| G08 鞍座与旧收拢支撑公共体积 | ≈ 9680.8 mm³ |

![Asset: B5.1 桥接适配器候选(candidate_b51, 禁止当作已完成)](../ASSETS/asset_b51_adapter_candidate_01.png)

![Asset: G07 主鞍座候选(candidate_b51)](../ASSETS/asset_b51_g07_saddle_candidate_01.png)

![Asset: G08 末端鞍座候选(candidate_b51)](../ASSETS/asset_b51_g08_saddle_candidate_01.png)

![Asset: B5.1R1 G07/G08 鞋面测量见证(witness_b51r1, 源绑定)](../ASSETS/asset_b51r1_g07_witness_01.png)

## 6.2 问题 2 — G3 运动链未闭合(HOLD)

6R + 2P 尚未完成原生运动验证: T005 仅达首个随机位形后 mate 重建失败(FK mismatch 0.0128 vs 容差 2e-7), 0/20 位形持久化; T003 诊断(10/10 合法方向、2/2 非法限位拒绝、6/6 离轴拒绝)仅诊断性; 2P 夹爪与原生限位 mates 缺失。

## 6.3 问题 3 — H9 包络(G1 HOLD_HUMAN_DECISION_REQUIRED)

包络/安装决策需要人工在 Mode A / Mode B 间拍板; 在人工决策前, G1 保持 HOLD, 且不得用 G1 未决为由跳过 G2 FAIL(verdict_logic: G1_HOLD_DOES_NOT_OVERRIDE_G2_FAIL)。

<!-- PAGE -->

# Chapter 7  下一阶段 B5.2 路线

> B5.2 = B601 Structural Integration & Articulation Closure。命名说明: 仓库授权线命名为 B5.1R1(当前 Next Gate = PHASE1-MASTER-SKELETON-V2), B5.2 是本规划对同一批工作的称呼 — B5.1 并未完成。

![Figure 6: B5.2 路线图 — 四 Task 与完成定义](../FIGURES/fig06_b52_roadmap.png)

## 7.1 四个 Task

| Task | 内容 | 验收依据 | 状态 |
|---|---|---|---|
| Task 1 主结构接口重构 | canonical skeleton(Master Skeleton V2) · adapter redesign(A/B/C 39 行权衡) · load path | B51R1_MASTER_SKELETON_V2_CAD_BRIEF / TRADE_RULES | Phase 1 已授权启动 |
| Task 2 B601 运动化 | B601_ARTICULATED_ENGINEERING_ARM: 6R · 2P · Limit Mate · q0 · STOW · DEPLOY | T005-A/B/C 验证合同 | CONTRACT_ONLY |
| Task 3 收拢机构 | elbow cradle · gripper cradle · HDRM 重设计 | G4 几何冻结前置 | HOLD |
| Task 4 数字线程 | CAD → STEP → URDF → MJCF → USD | G7 HOLD_PARTIAL_DIGITAL_THREAD; MJCF/USD 需另行立项 | PLANNED |

## 7.2 完成定义(Definition of Done)

① Master Skeleton V2 源绑定 → ② adapter A/B/C 同证据级权衡 → ③ 原生 6R+1fixed+2P 完整运动 → ④ H10 逐行闭合(28/28) → ⑤ T005-A/B/C 通过 → ⑥ G4 几何与接触/释放架构冻结 → ⑦ 之后才允许连续间隙(G5)与结构分析(G6)。不承诺时间表; 不涉及任何 FLIGHT_READY 表述。

<!-- PAGE -->

# Chapter 8  具身智能未来路线

> FUTURE WORK — 不是当前完成。Physics-Gated Agent 仅完成规划冻结; Vision / Dataset / VLA 均未实现、未授权(PLANNED)。

![Figure 8: 未来具身智能闭环(全部 PLANNED, 禁止写成已实现)](../FIGURES/fig08_embodied_loop.png)

## 8.1 未来链路

Vision → Pose Estimation → Physics Tool → SAFE → Planner → Manipulator → (回环)。

| 环节 | 现状 |
|---|---|
| Vision / Pose Estimation | PLANNED(数据集未建) |
| Physics Tool | PLANNED(合同未定) |
| SAFE 扩展 | SAFE-00 47/47 PASS 但 PENDING_REVIEW, next_stage_authorized=false |
| Planner / VLA | PLANNED(规划冻结, 未实现) |

<!-- PAGE -->

# Chapter 9  新成员如何加入

> 四个角色, 第一周即可上手; 跨角色接口纪律: 质量以 URDF 为准 · 几何以 V2.2 冻结为准 · 任何人不得单方面修改 Gate 输入。

![Figure 7: 新成员角色地图](../FIGURES/fig07_team_map.png)

## 9.1 角色与第一周任务

| 角色 | 负责 | 技能 | 第一周 |
|---|---|---|---|
| Role A 机械结构设计 | Adapter 重构 · Stow restraint · B601 CAD | SolidWorks | 读 Master Skeleton V2 简报; 熟悉 adapter A/B/C 39 行权衡矩阵(全部空白, NO_DOWNSELECT) |
| Role B 机器人仿真 | URDF · Isaac Sim · MuJoCo | ROS2 / Python | 跑通 URDF 只读加载; 规划 URDF→MJCF 转换(禁改 URDF) |
| Role C 动力学研究 | sim_10 · sim_12 · SAFE-00 | MATLAB / Python | 复跑 sim_10 扫描; 跟进帆板质量 0.348 kg 占位与 T_c=20 ms 实测替换待办 |
| Role D 具身智能 | Vision · Dataset · Agent(全部 PLANNED) | Isaac / RL / VLA | 读 Physics-Gated Agent 规划冻结文档与 asm_00 接口预检合同 |

<!-- PAGE -->

# Chapter 10  Engineering Rules

> 六条铁律 — 违反任何一条, 交付物直接拒收。

## 10.1 六条绝对禁止

1. **禁止修改 accepted URDF** — 唯一动力学权威; 改质量 = 推翻全部仿真结论
2. **禁止修改冻结 V2.2 CAD 基线**
3. **禁止把候选设计(candidate)称为已完成设计**
4. **禁止把仿真结果称为飞行验证**
5. **禁止用视觉 CAD 质量替代动力学质量**
6. **禁止删除/淡化 FAIL、HOLD 记录**

## 10.2 真值等级与工程处置

- 科学结论只认机器 Gate JSON; 测试 PASS ≠ Gate PASS
- B5.1R1 工程处置(译): 不得整体平移 4 mm; 不得把 3 mm 板层当垫片指令; 零距离/零共体积不算连接; 任务面/动力学安装面/显示安装面/25° clocking 是不同命名权威; H10 共因不闭合单行; 原生运动须驱动九个命名关节(含两个独立 P 关节); 文档重开不能替代文档内可复位序列
- 参数 SSOT: 占位参数(帆板质量、T_c)只改参数卡 yaml, 不得散落在文档里

## 10.3 真值来源(本书全部数字的出处)

| 真值 | 文件 |
|---|---|
| B5.1 裁决与 G0–G7 | 20_engineering/cad/B5_1_B601_interface_closure_candidate/07_VERIFICATION/B51_GATE.json |
| accepted URDF | 20_engineering/cad/spacecraft_layout/arm_b601_v1/arm_b601_v1.urdf |
| B5.1R1 返工线状态 | 20_engineering/cad/B5_1R1_B601_interface_collision_and_articulation_rework_candidate/B51R1_CURRENT_STATUS.md |
| 核心仿真证据 | CLAUDE.md(已验证核心证据区) + 各 sim 胶囊 results/*gate*.json |
| 完整索引 | PROJECT_ONBOARDING_PACKAGE/PROJECT_TRUTH_INDEX.json(69 个文件 sha256) |

> 本书为导航层: 如与 Gate JSON 冲突, 一律以 Gate JSON 为准。状态以机器 Gate JSON 为准。
