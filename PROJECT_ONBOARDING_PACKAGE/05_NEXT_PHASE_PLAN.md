# 05 下一阶段计划：B5.2 — B601 Structural Integration & Articulation Closure

> 适用范围：Space Embodied Robot 自由漂浮空间服务航天器具身智能机械臂系统（中国研究生未来飞行器创新大赛·第十二届，提交硬截止 2026-09-01）。
> 本文档为入驻文档包组成部分，供机械 / 航天 / 机器人方向新加入研究人员阅读。
> 关键结论均标注状态：PASS / HOLD / FAIL / PLANNED / CONTRACT_ONLY。所有 Gate 结论以机器裁决 JSON（`*gate*.json` / `*_gate_check.json`）为准，本文档不升级任何裁决。

---

## 0. 命名关系说明（务必先读）

仓库中当前授权返工线的正式命名为 **B5.1R1**（`B5_1R1_B601_interface_collision_and_articulation_rework_candidate`），其父裁决为 B5.1 最终裁决 `B51_REVISE_INTERFACE_COLLISION`。B5.1R1 Phase 0 已完成，机器裁决为 `B51R1_PHASE0_CAUSALITY_AND_CONTRACT_BASELINE_COMPLETE_WITH_MEASUREMENT_HOLD`（见 `07_VERIFICATION/B51R1_GATE.json`），当前 Next Gate 是：

`COMP-PROT-03-A4-B5.1R1-PHASE1-MASTER-SKELETON-V2-AND-NATIVE-REWORK-AUTHORIZATION`

本包按技术负责人规划，将下一阶段工作范围称为 **B5.2（B601 Structural Integration & Articulation Closure）**。**B5.2 与 B5.1R1 Phase 1 指向同一批工作**：Master Skeleton V2、接口适配器重构、原生 `6R + 1 fixed + 2P` 运动化、收拢机构重构、H10/T005 验证与数字线程补全。不得将 B5.2 理解为 B5.1 已完成之后的全新任务；B5.1 的 FAIL/HOLD 记录全部继续有效并必须在 B5.2 内闭合。

**B5.1 父裁决基线（FAIL/HOLD 未解除，状态：HOLD/FAIL 保持）：**

| Gate | 裁决 | 含义 |
|---|---|---|
| G0 | PASS | 冻结输入哈希未变（21/21 输入锁，父 Gate SHA-256 校验一致） |
| G1 | HOLD_HUMAN_DECISION_REQUIRED | H9（Mode A / Mode B）需人工裁决 |
| G2 | FAIL_GEOMETRY_REDESIGN_REQUIRED | 28 项 H10 接口记录全开，其中 8 项 `UNACCEPTABLE_COLLISION` |
| G3 | HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LIMIT_MATES_MISSING | 无 accepted 全 6R 运行，2P 与原生限位 Mate 缺失 |
| G4 | HOLD_PHYSICAL_RESTRAINT_AND_RELEASE_INTERFACE | 物理约束与释放接口未冻结 |
| G5 / G6 | HOLD_NOT_RUN | 未运行 |
| G7 | HOLD_PARTIAL_DIGITAL_THREAD | 数字线程不完整 |

**授权边界（PLANNED 工作的前提）**：B5.1R1 Phase 1 已获人工授权（`B51R1_PHASE1_AUTHORIZATION.yaml`，`AUTHORIZED_WITH_FAIL_CLOSED_CONDITIONS`，2026-07-29），但授权**不等于** H9 已裁决，**不授权**制造、发射、飞行、连续间隙或结构资格结论。未授权任何 COMPLETE / FLIGHT_READY / MANUFACTURING_READY 声明。

---

## Task 1 主结构接口重构：Canonical Skeleton、Adapter Redesign、Load Path

**当前状态：CONTRACT_ONLY（合同与简报已冻结，原生 CAD 件未授权创建；H9 分支未裁决）**

### 目标

- 建立唯一接口定位母体 `B51R1_MASTER_SKELETON_V2.SLDPRT`，承载全部命名基准，不承载动力学质量、不进 BOM、排除质量统计。
- 在 A/B/C 三方案比较基础上重构基座接口适配器（`B51R1_BASE_ADAPTER.SLDASM`），明确六分量根部载荷路径，落到真实主承力结构而非可拆面板。
- 不得以"整体平移 4 mm"或"加 3 mm 垫片"方式掩盖基准冲突；`185.25 mm`（dynamics/PDR mount）与 `198.0 mm`（V2.2 display mount）两条 mount track 的冲突须经人工裁决，不得在关节原点加隐式偏置。

### 输入（已冻结 / 已登记合同）

- `01_DATUM/B51R1_MASTER_SKELETON_V2_CAD_BRIEF.md` — Skeleton 简报，状态 `BRIEF_READY / SOURCE_BOUND_DATUM_CANDIDATES / NATIVE_PART_NOT_AUTHORIZED`。
- `05_TRADE/B51R1_ADAPTER_ARCHITECTURE_TRADE_RULES.md` 与 `05_TRADE/B51R1_ADAPTER_ARCHITECTURE_TRADE.csv` — A/B/C 权衡规则与 39 准则行（13 准则 × 3 方案），状态 `TRADE_FRAME_READY / WEIGHTED_SCORE_DISABLED / NO_DOWNSELECT`。
- `02_H10/B51R1_H10_COMMON_CAUSE_ANALYSIS.md` 与 `02_H10/B51R1_H10_INHERITED_CLOSURE_LEDGER.csv` — H10 共因分析与 28 行继承台账（`28/28 OPEN`，`0/28 CLOSED`）。
- `01_DATUM/B51R1_DATUM_CAUSALITY_AUDIT.json`、`01_DATUM/B51R1_DATUM_MEASUREMENT_PLAN.csv` — 4 mm / 3 mm 偏差因果链（PASS_DIAGNOSTIC）与面级测量计划（HOLD）。
- Phase 1 执行提示词 `CODEX_B51R1_PHASE1_EXECUTION_PROMPT.md` 第 3、4、6 节（耐久基准测量、Master Skeleton V2、接口适配器方案比较）。

### 产出物

- `B51R1_MASTER_SKELETON_V2.SLDPRT`：含 `CS_S`、`PLN_TASK_FACE_X183`、纵梁中心线/主外面/面板面分层命名面、分离的 `CS_M_DYNAMICS_X185_25` 与 `CS_M_DISPLAY_X198`、候选 `CS_A0_CLOCKED_25_DEG`（属性 `RATIFIED_FOR_B5_1_ENGINEERING_CANDIDATE_ONLY`）、G07/G08 命名接口原点/法向/切向/允许滑移方向、太阳翼与机械臂释放扫掠禁入体、Mode A/B 双分支配置（H9 未裁决前不得默认任一分支）。
- `01_MEASUREMENT/` 耐久测量三件套：`B51R1_DURABLE_DATUM_MEASUREMENT.json`、`B51R1_DATUM_CAUSALITY_AUDIT.md`、`B51R1_DATUM_TRANSFORM_MATRIX.csv`。
- 接口权衡输出：`B51R1_INTERFACE_TRADE_MATRIX.csv`、`B51R1_INTERFACE_TRADE_DECISION.md`；选定候选后的 `B51R1_BASE_ADAPTER.SLDASM`（定位销/面、紧固件功能包络、Ø100 中央通道、承力横梁或加强框、明确载荷路径；材料与紧固件等级保持 provisional）。
- 三个候选方案现状：A（双横梁桥式，`E2_VALID_STEP_CANDIDATE`）、B（前后主框跨接，`E1_CONCEPT_ONLY`）、C（局部加强框/承力筒，`E1_CONCEPT_ONLY`，另需 canonical 结构修改授权）。

### 验收 Gate

- H10 逐行闭合：28/28 disposition complete、`UNACCEPTABLE_COLLISION = 0`、`UNRESOLVED = 0`（分类限于 `INTENDED_BOLTED_LAP` / `INTENDED_MACHINED_SEAT` / `INTENDED_CLEARANCE_CUTOUT` / `UNACCEPTABLE_COLLISION` / `REFERENCE_GEOMETRY_FALSE_POSITIVE`）。共因聚类（RC-H10-A..F）只作规划依据，不能闭合任何单行。
- Adapter 强制否决项：`H10_28_ROW_CLOSURE`、`PRIMARY_STRUCTURE_6DOF_LOAD_PATH`、`D100_PASSAGE_PRESERVED`、`CANONICAL_STRUCTURE_MODIFICATION_AUTHORITY`；H9 未裁决前全部 `weighted_score` 留空、`score_authority = DISABLED`。
- 对应父 Gate：G2 由 `FAIL_GEOMETRY_REDESIGN_REQUIRED` 解除的唯一路径是 H10 28/28 行级证据闭合（含返工前后精确干涉体积、最小距离、同机位局部图、替换件 SHA-256）。

### 依赖关系

- 上游：Phase 0 因果链（PASS_DIAGNOSTIC）与面级耐久测量（当前 HOLD，未闭合前停止 CAD 写入）；H9 人工裁决或 Mode A/B 双分支等证据保留。
- 下游：Task 2 运动装配与 Task 3 收拢机构的全部定位必须引用 Master Skeleton V2，禁止顶层拖动定尺寸；Task 1 未冻结前不得生成发布候选 STEP/工程图。

---

## Task 2 B601 运动化：B601_ARTICULATED_ENGINEERING_ARM（6R、2P、Limit Mate、q0、STOW、DEPLOY）

**当前状态：CONTRACT_ONLY（T005-A/B/C 合同已冻结，执行 HOLD；accepted 全 6R 运行不存在）**

### 目标

建立规划命名为 **B601_ARTICULATED_ENGINEERING_ARM** 的工程运动臂（授权装配名为 `B51R1_B601_NATIVE_ARTICULATED.SLDASM`），实现稳定、可复位的原生 `6R + 1 fixed + 2P` 运动装配：6 个 R 关节各有唯一原生旋转驱动、q0 零位、注册轴/符号与原生 Limit Angle Mate；1 个 fixed joint 为完全约束的命名零自由度关系；2 个 P 关节各自独立分区、独立驱动、原生 Limit Distance Mate，限位 `[0, 0.0715] m`（零位标定前端点只能称 `MIN_NUMERIC` / `MAX_NUMERIC`，不得称全开/全闭；accepted mimic 数为 0，禁止 mimic 或单宽度替代）。配置态至少覆盖 `Q0`、`STOWED`、`DEPLOYED_NOMINAL`、`SERVICE`、`2P_OPEN`、`2P_HALF`、`2P_CLOSED` 等十个受控状态，全部由原生配合驱动值与受控抑制矩阵产生，禁止移动实体存姿态。

### 输入（已冻结 / 已登记合同）

- `03_ARTICULATION/B51R1_T005_ABC_VERIFICATION_CONTRACT.md` — T005-A/B/C 验证合同，当前裁决 `T005 FAIL / G3 HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LIMIT_MATES_MISSING`。
- `03_ARTICULATION/B51R1_ACCEPTED_TOPOLOGY_GAP_REGISTER.csv`、`03_ARTICULATION/B51R1_T005_CAUSAL_HYPOTHESIS_LEDGER.csv`。
- accepted 动力学权威：`20_engineering/cad/spacecraft_layout/arm_b601_v1/arm_b601_v1.urdf`，SHA-256 `1BC2B7483CD8025D08BA6EADFD9E1F3B0477121714E7CF4DDC1794D9E471C164`，拓扑 `10 links / 6 revolute + 1 fixed + 2 prismatic`，质量 `4.6955559493429862 kg`（唯一动力学质量权威）。
- Phase 1 执行提示词第 5 节（双层装配：10 个 link carrier + 工程几何刚性挂接，禁止供应商复杂面直接做运动配合）。

### 产出物

- 运动载体层：`B51R1_CARRIER_BASE` … `B51R1_CARRIER_LINK_09`（轻量、隐藏、排除 BOM/质量，仅含 accepted link frame、父/子关节 frame、关节轴、零位基准面、visual 安装坐标系）。
- 顶层运动装配 `B51R1_B601_NATIVE_ARTICULATED.SLDASM`。
- 驱动真值登记：`04_CONFIGURATION/B51R1_JOINT_MATE_REGISTER.csv`、`B51R1_JOINT_ZERO_AND_SIGN_REGISTER.yaml`、`B51R1_URDF_CAD_FRAME_MAPPING.yaml`（逐关节记录 `joint_name / type / parent / child / CAD mate / axis / sign / zero / lower / upper / source URDF / source hash`）。
- T005 验证输出：`06_T005/B51R1_T005_A_IMMUTABLE_POSES.json`、`B51R1_T005_B_SEQUENTIAL_RESET.json`、`B51R1_T005_C_COLD_REOPEN.json`。

### 验收 Gate（T005-A/B/C 验证合同）

- T005-A 独立位形重建：q0 + 20 个冻结随机合法位形（seed `6015106`）+ STOW，共 22 个，每个从 hash 一致的标准初始状态独立建立；退出条件 `22/22`、零警告/错误、零 Mate 翻转、零抑制漂移。
- T005-B 连续顺序驱动：单文档不关闭执行 `q0 → q01 … q20 → STOW → q0`（23 个臂状态）及两 P 序列 `[0,0] → [0.03575,0] → [0,0.03575] → [0.03575,0.03575] → [0.0715,0.0715] → [0,0] m`；任何必需的重开即 T005-B 失败。
- T005-C 保存/关闭/冷重开：q0、STOW、一个随机中间位形、P 对称 min/mid/max 与非对称 `[0.0715,0]`、`[0,0.0715] m`，在新进程中全部通过。
- 误差度量 `e_p` / `e_R` / `e_q` / `e_max`；`e_max <= 2.0e-7` 仅作诊断兼容阈值，`e_p`/`e_R`/`e_q` 数值接受阈值为 `TBD_HUMAN_AUTHORITY`，批准前不可能产出 G3 PASS。容差沿用父合同，不得临时放宽。

### 依赖关系

- 上游：Task 1 的 Master Skeleton V2 与 carrier 架构；8 项 T005 进入条件（URDF 十 link 角色与九命名关节落地、轴/符号与 accepted URDF 一致、SHA-256 清单、命令日志与失败现场保留等）。
- 下游：Task 3 收拢姿态、Task 4 数字线程导出；G3 解除前禁止连续间隙分析。
- 禁止升级声明：`T005_PASS`、`6R_NATIVE_DRIVE_PASS`、`6R+1F+2P_COMPLETE`、`NATIVE_LIMIT_MATES_PASS`、`G3_PASS` 等在全部进入与退出条件通过前一律禁止。

---

## Task 3 收拢机构：Elbow Cradle、Gripper Cradle、HDRM 重新设计

**当前状态：CONTRACT_ONLY（功能合同已冻结，几何与载荷数值 HOLD；候选分配 PROPOSED_NOT_RATIFIED）**

> 术语映射：技术负责人规划中的 elbow cradle 对应仓库 G07 主鞍座（`B51R1_G07_MAIN_SADDLE.SLDASM`），gripper cradle 对应 G08 末端鞍座（`B51R1_G08_EE_SADDLE.SLDASM`），HDRM 对应 `B51R1_HDRM_FUNCTIONAL_ENVELOPE.SLDASM`。

### 目标

重新设计 G07/G08 收拢约束与 HDRM 功能包络：基座承担工作状态根部载荷，G07/G08 在发射/收拢状态参与约束；导向、承载、预紧、释放功能分离；禁止三个刚性接口形成无柔顺重复约束；释放后不得侵入机械臂初始抬离轨迹。

### 输入（已冻结 / 已登记合同）

- `04_STOWAGE/B51R1_STOW_RESTRAINT_CONTRACT.yaml` — 收拢约束合同，状态 `CONTRACT_READY_GEOMETRY_AND_LOAD_VALUES_HOLD`；7 个状态、4 个接口、28 行 DOF 矩阵、28 行 UNKNOWN。
- `04_STOWAGE/B51R1_STOW_RESTRAINT_DOF_MATRIX.csv`、`04_STOWAGE/B51R1_STOW_RESTRAINT_UNKNOWN_REGISTER.csv`。
- 当前几何诊断：G07/G08 各 8 个有效 STEP 实体，距主结构 `3.0 mm`、距面板 `0.0 mm`，`named_axial_stop_present = false`，`attachment_credit = NONE`；G08 与废弃支撑存在 `9680.832 mm3` 重叠，处置要求 `EXPLICIT_REPLACEMENT_OR_EXCLUSION_REQUIRED`。
- Phase 1 执行提示词第 7 节（G07/G08 收拢约束）。

### 产出物

- `B51R1_G07_MAIN_SADDLE.SLDASM`、`B51R1_G08_EE_SADDLE.SLDASM`、`B51R1_HDRM_FUNCTIONAL_ENVELOPE.SLDASM`。
- `B51R1_STOW_RESTRAINT_DOF_ALLOCATION_MATRIX.csv`：逐行定义约束自由度、接触法向、允许切向滑移、预紧方向、接触垫/浮动补偿、安装误差吸收、释放方向、释放后残留突出包络、到位/释放检测接口；数值默认 `UNKNOWN`，不得推断。
- 候选分配（未批准）：G07 = 唯一轴向止动 + 次级导向 + 柔顺垫；G08 = X 向浮动 + 次级导向 + 柔顺垫；HDRM = 仅预紧、不自动拥有自由度。多轴向止动方案须另行提供间隙、柔顺、公差与刚度证明。

### 验收 Gate

- 对应父 Gate：G4 `HOLD_PHYSICAL_RESTRAINT_AND_RELEASE_INTERFACE` —— 几何与接触/释放架构冻结，含 `RELEASE_NOT_CONFIRMED` 阻断机械臂抬升并导致中止的联锁定义。
- 合同规则：转动约束由接触跨距与刚度派生而非三个重复刚性转动 Mate；摩擦在合格前不得拥有必需自由度；`LIFT_OFF_CLEAR` 后 G07/G08/HDRM 必须完全脱离；反力分配在合格接触/刚度模型存在前保持 UNKNOWN。
- 零距离或静态端点间隙不构成连续间隙或连接证明（`ZERO_DISTANCE_OR_STATIC_ENDPOINT_CLEARANCE_IS_NOT_CONTINUOUS_CLEARANCE_OR_ATTACHMENT_PROOF`）。

### 依赖关系

- 上游：Task 1 Skeleton 的 G07/G08 命名接口基准（当前 TBD，Phase 1 补齐）；Task 2 的 `STOWED` / `ARM_RELEASE_START` / `ARM_CLEAR_OF_RESTRAINT` 受控配置。
- 下游：G4 冻结是连续间隙与结构分析的前置条件之一；G6（释放相关）当前 `HOLD_NOT_RUN`。

---

## Task 4 数字线程：CAD → STEP → URDF → MJCF → USD

**当前状态：HOLD（G7 = `HOLD_PARTIAL_DIGITAL_THREAD`）；MJCF / USD 段为 PLANNED（仓库尚无对应验证合同）**

### 目标

打通并校验 CAD → STEP → URDF → MJCF → USD 的数字线程，使每一环的参考系、质量、关节与限位都可回溯到唯一权威源，且任一环节的变换可机器复算。

### 输入（已冻结 / 已登记合同）

- accepted URDF 权威（见 Task 2，SHA-256 锁定，禁止修改）。
- `04_CONFIGURATION/B51R1_URDF_CAD_FRAME_MAPPING.yaml`（Task 2 产出）作为 CAD ↔ URDF 坐标映射真值。
- Master Skeleton V2 简报的确定性 STEP 检查与快照要求（可见几何存在后强制执行）。
- Phase 1 执行提示词第 11 节（工程图与交换文件）：**只有 H10 与 T005 通过后才生成发布候选**，包括顶层装配 SLDDRW、适配器 ICD、G07/G08 接触与释放图、B601 关节/零位/限位图、STEP、用于 L2 的简化网格；并须修复现有空白 PDF 问题（图框只引用受控质量账本，不读 SolidWorks 默认质量）。

### 产出物

- 发布候选 STEP（PLANNED，H10 与 T005 通过前不得生成）。
- URDF ↔ CAD frame 映射与逐关节源哈希登记（随 Task 2）。
- MJCF 与 USD 导出及校验（PLANNED，尚无冻结合同；导出参数、惯性一致性校验与接受阈值需另行立项并经人工授权，不得在本阶段虚构验收标准）。

### 验收 Gate

- 对应父 Gate：G7 `HOLD_PARTIAL_DIGITAL_THREAD` 的解除需逐环可追溯：CAD（原生装配）→ STEP（确定性检查 + 快照）→ URDF（accepted 哈希不变）→ MJCF / USD（待立合同）。
- 任一冻结文件哈希变化即 fail-closed（`B51R1_BLOCKED_PARENT_BASELINE_DRIFT`）。

### 依赖关系

- 上游：Task 1–3 全部 Gate（G2/G3/G4）解除；发布候选导出被明确排在 H10 与 T005 通过之后。
- 下游：L2 仿真与后续控制/算法工作的模型输入；任何仿真结果不得称为"飞行验证"。

---

## 完成定义（Definition of Done）

以下顺序来自 `B51R1_CURRENT_STATUS.md` 的 "Next work allowed only after named Gate" 列表，不可重排为并行冲刺：

1. 以 source-bound 属性创建 Master Skeleton V2。
2. 将 adapter A/B/C 三方案几何建设到可比较的授权证据等级。
3. 实现完整原生 `6R + 1 fixed + 2P` 运动化（含 2P 与原生限位、q0 零位、注册轴/符号）。
4. H10 逐行返工前后精确 BREP 闭合：**28/28 全部闭合**、`UNACCEPTABLE_COLLISION = 0`、闭合关键字段无 `UNKNOWN`/`TBD`/`OPEN` 或未授权间隙阈值。
5. 运行并通过 T005-A、T005-B、T005-C（**accepted 全 6R 运行**成立、2P + 原生限位完成）。
6. 冻结 G4 几何与接触/释放架构。
7. **只有在 G2、G3、G4 全部冻结之后**，才允许启动连续间隙分析与经批准输入的结构趋势分析。

Phase 1 出口 Gate 至少检查：G0 冻结哈希不变；G1 H9 显式裁决或双分支评估保留；G2 28/28 H10 闭合且 unacceptable=0；G3 原生 `6R+1fixed+2P`、原生限位、T005-A/B/C 通过；G4 G07/G08 约束 DOF 与释放路径定义；引用 100% 内部可解析；无基线污染。

允许的最高阶段结论为：

`B51R1_PHASE1_NATIVE_INTERFACE_AND_ARTICULATION_CANDIDATE_ACCEPTED_WITH_H9_AND_PHYSICAL_QUALIFICATION_HOLDS`

明确禁止：`COMPLETE`、`MANUFACTURING_READY`、`FLIGHT_READY`、`LAUNCH_QUALIFIED`、`CONTINUOUS_CLEARANCE_PASS`（除非后续 Gate 独立通过）。本计划不承诺任何时间表；所有时间相关目标仅以大赛提交硬截止 2026-09-01 为外部约束，内部排期由技术负责人另行发布。
