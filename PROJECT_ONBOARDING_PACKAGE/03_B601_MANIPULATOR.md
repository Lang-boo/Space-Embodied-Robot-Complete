# 03 B601 机械臂专项介绍

> 适用范围：Space Embodied Robot 自由漂浮空间服务航天器项目（中国研究生未来飞行器创新大赛·第十二届，提交硬截止 2026-09-01）新入驻机械/航天/机器人方向研究人员。
> 本文只描述 reBot B601 六自由度机械臂本体的来源、动力学模型、CAD 现状与仿真链接入方式。所有结论以仓库内机器裁决 JSON 与 accepted 真值文件为准；测试 PASS ≠ Gate PASS。凡涉裁决，一律保留英文原文字符串。

---

## 1. 来源：真实 reBot B601 vendor CAD，非示意模型

本项目机械臂 **不是** 方块/圆柱拼接的示意模型，而是来源于真实商用机械臂 **Seeed reBot Arm B601-DM** 的 vendor CAD 与 vendor URDF：

- 上游开源仓库：`https://github.com/Seeed-Projects/reBot-DevArm`，硬件许可 CERN-OHL-W-2.0。
- accepted URDF 为 HYBRID 模型（决策 D-5-final，2026-07-10，见 URDF 头部注释）：
  - 运动学 / 网格 / 夹爪：取自 vendor 的 `reBot_B601_DM_with_gripper.urdf`；
  - 惯量集（base_link + link1..6）：取自 vendor 的 `reBot-DevArm_fixend.urdf`——该文件与 vendor 标称约 4.5 kg 整机自重一致；`with_gripper` 文件的惯量因 CAD 材料导出未含电机而约低估 2 倍，故不采用；
  - 夹爪质量保留 `with_gripper` 文件数值；
  - 实物称重复核 = 待办（confidence medium）【HOLD】。
- vendor 几何在仓库中的注册位置：
  - vendor 分组 STEP 原件：`20_engineering/cad/Space_Embodied_Robot_CAD_V2_2/130_B601_Vendor_CAD_Direct_Integration_03/vendor_groups/`（如 `G01_Link1_1.step`）；
  - B5.0 线将其逐 link 变换到 accepted link 坐标系，生成 8 个 link-local 参考 STEP：`20_engineering/cad/B5_0_B601_space_manipulator_candidate/02_DESIGN/vendor_reference_linklocal/B50_REF_*_LINKLOCAL.step`（base_link、link1..6、gripper_detail），每个均带 SHA-256 登记；
  - 注册台账：`20_engineering/cad/B5_0_B601_space_manipulator_candidate/02_DESIGN/vendor_registration_ledger.json`（`B5_0_VENDOR_LINKLOCAL_REGISTRATION`）。台账规定的真值层级：**运动学与质量 = accepted URDF；几何 = vendor 分组 STEP 参考；候选原生 CAD = 后续 SolidWorks 对这些 link-local STEP 的导入件**。三者不得互相替代。

---

## 2. 动力学模型：accepted URDF 是唯一动力学质量权威

**权威文件**：`20_engineering/cad/spacecraft_layout/arm_b601_v1/arm_b601_v1.urdf`
SHA-256：`1BC2B7483CD8025D08BA6EADFD9E1F3B0477121714E7CF4DDC1794D9E471C164`
其可读投影：`20_engineering/cad/B5_0_B601_space_manipulator_candidate/01_KINEMATICS/B601_ACCEPTED_KINEMATIC_CHAIN.md`（`READ_ONLY_ACCEPTED_TRUTH_EXTRACT`）。

- 拓扑【accepted】：10 links / 9 joints = **6 revolute + 1 fixed + 2 prismatic**；根 link 为 `base_link`（即臂基坐标系 A0，`T_MA0` 恒等，+Z_A0 = +Z_M = 伸展方向）。
- accepted 总质量【accepted】：**`4.6955559493429862 kg`**（保留源小数字符串，不允许四舍五入后回写）。
- **质量权威规则（强制）**：URDF 质量是唯一动力学权威；任何视觉/原生 CAD 质量 **不得** 替代动力学质量（accepted chain 中 `CAD mass authority: EXCLUDED`；B5.1 一致性裁决中 `cad_mass_override_authorized: false`）。底座适配器原生文件同样嵌入 `MASS_AUTHORITY=EXCLUDED_ACCEPTED_URDF_ONLY`。

关节合同（名称、类型、限位以 URDF / `accepted_joint_contract.csv` 为准）：

| Joint | 类型 | Parent → Child | Axis | 限位 [rad]（prismatic 为 m） |
|---|---|---|---|---|
| joint1 | revolute | base_link → link1 | 0 0 1 | −2.8 ~ 2.8 |
| joint2 | revolute | link1 → link2 | 0 0 −1 | −3.14 ~ 0 |
| joint3 | revolute | link2 → link3 | 0 0 1 | −3.14 ~ 0 |
| joint4 | revolute | link3 → link4 | 0 0 1 | −1.87 ~ 1.57 |
| joint5 | revolute | link4 → link5 | 0 0 1 | −1.57 ~ 1.57 |
| joint6 | revolute | link5 → link6 | 0 0 1 | −3.14 ~ 3.14 |
| gripper_joint | fixed | link6 → gripper_link | — | — |
| gripper_joint1 | prismatic | gripper_link → gripper_left | 1 0 0 | 0 ~ 0.0715 |
| gripper_joint2 | prismatic | gripper_link → gripper_right | 1 0 0 | 0 ~ 0.0715 |

各 link accepted 质量（kg）：base_link 0.8366，link1 0.1613，link2 1.3266，link3 0.8353，link4 0.5200，link5 0.3830，link6 0.3663，gripper_link 0.181800159145243，gripper_left 0.0423278952416158，gripper_right 0.0423278949561274。

航天器坐标映射【accepted】：`R_SM = [[0,0,1],[0,1,0],[-1,0,0]]`；动力学安装轨 `T_SM` = **185.25 mm**，显示安装面轨 = **198.0 mm**，显式差值 **12.75 mm**，裁决 `DUAL_TRACK_EXPLICIT`——该 12.75 mm 差值 **不得** 被藏进任何 joint origin。

> 声明边界（accepted chain 原文）：以上仅为 accepted 数字运动学与惯量真值，不构成实物称重、作动器鉴定、制造、结构、发射或飞行权威。

---

## 3. 当前 CAD 状态：已完成什么、没完成什么

本节证据：`B5_0_B601_space_manipulator_candidate/07_VERIFICATION/ACCEPTANCE_REPORT.md`（总体结论 `PARTIAL_ACCEPTANCE_WITH_EXPLICIT_HOLDS`）、`02_DESIGN/B601_BASE_ADAPTER_DESIGN.md`、以及 B5.1 线 `B5_1_B601_interface_closure_candidate/03_ARTICULATION/` 三份裁决/登记文件。

### 3.1 已完成（有裁决背书）

- vendor STEP 解析与 link 分组【PASS（限固定 q0）】：原生 q0 参考运行 `B50_NATIVE_20260727T2214Z`，裁决 `B5_0_PHASE1_NATIVE_Q0_REFERENCE_PASS_WITH_G05_G08_HOLD_AND_RECORDED_TOOL_DEVIATIONS`。已确认：1 个零实体主骨架 + 8 个原生 link-local 几何件；9 个固定顶层装配组件；STEP 含 388 个实体；OCP 冷读、模型驱动工程图视图、变换与哈希校验通过；视觉复核为非塌陷多关节臂、无坐标尖刺。388-solid STEP 是交换权威（STL/GLB 预览缺 4 个零三角化面，不作准）。
- q0 参考位形与 STOW 参考【PASS（仅作参考）】：q0 参考已建立；**注意**——q0 参考 **不是** 已批准的发射收拢关节向量（ACCEPTANCE_REPORT 明示 "The q0 reference is not an approved launch-stowed joint vector"）。收拢宽度 `238.3 > 226.3 mm`、根部机构 `302.3 > 226.3 mm` 两项负证据仍然有效并被保留；Z 向收拢限界 `UNKNOWN`。
- 航天器集成参考几何【PASS（限参考包络）】：底座适配器参考包络运行 `B50_BASE_REF_20260728T0029Z`，裁决 `B5_0_PHASE3_BASE_ADAPTER_REFERENCE_ENVELOPE_PASS_WITH_PHYSICAL_INTERFACE_HOLD`。三个原生单体参考件：160×160×15 mm 上法兰、160×160×12 mm 扩散板、Ø100×15 mm 凸台； admitted X 栈 `[156,171]/[171,183]/[183,198] mm`；3 实体 STEP 最大包围盒误差 `9.999999406318238e-08 mm`。**全部文件标记 `DESIGN_PROPOSAL_REFERENCE_ENVELOPE`、`PHYSICAL_QUALIFICATION=FALSE`、`MANUFACTURING_AUTHORITY=NONE`**：无孔、无螺栓、无定位销、无材料、无公差，六维安装与载荷工况全部 `UNKNOWN_BLOCKED`。

### 3.2 未完成（必须明示的 HOLD / FAIL）

- 完整运动装配【HOLD】：**无 accepted 全 6R 原生运行**。B5.1 裁决 G3 = `HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LIMIT_MATES_MISSING`；`B51_JOINT_MATE_REGISTER.csv` 中全部 6 个 revolute 关节 `native_implementation_status = HOLD_NO_ACCEPTED_NATIVE_6R_EVIDENCE`。B5.0 装配体不保留任何关节自由度（6R 与 2P 均非可动 mate）。
- 原生限位（native limit mates）【HOLD】：原生限位 mate 不存在（`native_limit_mates_present = false`）；当前限位控制只有求解前 q 向量门槛（`PRE_SOLVER_Q_VECTOR_GATE_ONLY`），这不证明任何 SolidWorks 原生限位 mate。
- 2P 夹爪【HOLD】：两个 prismatic 夹爪关节 `NOT_IMPLEMENTED_G08_PARTITION_AND_ZERO_CALIBRATION_HOLD`（G05/G08 保持 `CHAIN_DERIVED_HOLD`）。URDF 中夹爪 prismatic 关节在 dynamics v1 中锁定于 capture-ready 位置。
- 连续运动验证【FAIL/HOLD】：T005（`B51_SEGMENT_CHAIN_6R_20260728T005`）请求 20 个随机合法位形，在首个随机位形处以 `segment-chain CAD FK mismatch` 失败（link6 最大齐次变换元素误差 0.012812317049107874，验收容差 2e-7），0/20 位形持久化，`native_6r_run_credit = NONE`。T003 诊断（`B51_T003_OFF_AXIS_STATE_DIAGNOSTIC`）结果：合法方向 10/10 通过、非法限位方向 2/2 拒绝、离轴拒绝 6/6（误差量级 1e-16）——但该文件自述 **"Diagnostic only"**，不构成 6R 验收证据；任何恢复方法仍需新的不可变 20 位形构建与独立进程重开。
- B5.1 最终裁决：`B51_REVISE_INTERFACE_COLLISION`（G0 PASS；G1 `HOLD_HUMAN_DECISION_REQUIRED`；G2 `FAIL_GEOMETRY_REDESIGN_REQUIRED`，28 项 H10 接口记录全开、8 项 `UNACCEPTABLE_COLLISION`；G3/G4 HOLD；G5/G6 `HOLD_NOT_RUN`；G7 `HOLD_PARTIAL_DIGITAL_THREAD`）。**未授权任何 COMPLETE / FLIGHT_READY / MANUFACTURING_READY 声明。** 返工走 B5.1R1 授权线：Phase 0 已完成（基线合同与因果链，带测量 HOLD），Phase 1 启动包位于 `<ROOT>\B51R1_PHASE1_START_PACKAGE\`。

---

## 4. 与仿真链的关系

- 入口路径：仿真链直接以 accepted URDF 为唯一臂模型输入。`30_simulation/sim_05_free_floating_arm/b601_model.py` 用 `xml.etree` 解析 `arm_b601_v1.urdf`（只读），完成 FK、几何雅可比 `J`/`Jp`/`J5`；夹爪（gripper_link + 左右指）按锁定状态刚性并入 link6（link6 复合质量 0.632756 kg），臂总质量 4.695556 kg 与 accepted 小数一致。安装冻结值：`t_SM = [0.18525, 0, 0] m`、`R_SM = R_y(+90°)`（SSOT §3.1 nominal_frozen_v1 / 决策 D-2）。
- sim_05【已建模，非飞行验证】：12U 服务星 + B601 的动量级 free-floating 模型（纯 numpy/scipy），复合基体 25.2 kg（servicer_12U_v0 24 kg + robot_mount_adapter_v0 1.2 kg），输出基座反作用与广义雅可比分析。**仿真结果一律不得称为"飞行验证"。**
- sim_11【已建模】：`sim_11_coupled_dynamics` 复用 sim_05 `b601_model.py`（只读 import），B601 臂 base_link + link1..6（4.6956 kg 混合 URDF，link6 已合并锁定夹爪）进入耦合动力学树形分支递推。
- CAD→URDF 一致性证据现状【HOLD】：`B5_1_B601_interface_closure_candidate/03_ARTICULATION/B51_CAD_URDF_KINEMATIC_CONSISTENCY.json` 状态 = `B51_CAD_URDF_KINEMATIC_CONSISTENCY_HOLD`。其源运行评估 13 项检查仅 2 项 PASS（`SOURCE_IS_IMMUTABLE_T005`、`MAX_JOINTS_IS_6`），其余 11 项 HOLD；随机位形 0/20 可用；`native_6r_evidence_pass = false`。含义：**URDF 侧（仿真用）是 accepted 的，但原生 CAD 与 URDF 的运动学一致性尚未闭环**，新人不得将任何 candidate 原生 CAD 位形读数当作 URDF 等效真值。

---

## 5. 新人可上手点

- 运行环境、目录公约与真值层级：见本包 `05_DEVELOPMENT_WORKFLOW.md`。
- 工程红线（裁决引用规则、candidate 资产表述规则、HOLD/FAIL 记录保留义务）：见本包 `06_ENGINEERING_RULES.md`（如编号有出入，以包内实际文件名为准）。

### 关键文件速查

| 用途 | 路径 |
|---|---|
| 动力学权威 URDF | `20_engineering/cad/spacecraft_layout/arm_b601_v1/arm_b601_v1.urdf` |
| 可读关节/质量合同 | `20_engineering/cad/B5_0_B601_space_manipulator_candidate/01_KINEMATICS/B601_ACCEPTED_KINEMATIC_CHAIN.md` |
| vendor 注册台账 | `20_engineering/cad/B5_0_B601_space_manipulator_candidate/02_DESIGN/vendor_registration_ledger.json` |
| B5.0 验收报告 | `20_engineering/cad/B5_0_B601_space_manipulator_candidate/07_VERIFICATION/ACCEPTANCE_REPORT.md` |
| CAD↔URDF 一致性裁决 | `20_engineering/cad/B5_1_B601_interface_closure_candidate/03_ARTICULATION/B51_CAD_URDF_KINEMATIC_CONSISTENCY.json` |
| 关节 mate 登记 | `20_engineering/cad/B5_1_B601_interface_closure_candidate/03_ARTICULATION/B51_JOINT_MATE_REGISTER.csv` |
| 随机位形验证登记 | `20_engineering/cad/B5_1_B601_interface_closure_candidate/03_ARTICULATION/B51_RANDOM_POSE_VERIFICATION.csv` |
| B5.1R1 Phase 1 启动包 | `<ROOT>\B51R1_PHASE1_START_PACKAGE\` |
| 仿真入口 | `30_simulation/sim_05_free_floating_arm/`、`30_simulation/sim_11_coupled_dynamics/` |

*状态图例：PASS = 有裁决背书；HOLD = 有证据但未闭环/待人或待证；FAIL = 机器裁决不通过且记录保留；PLANNED = 仅计划，无任何证据。*
