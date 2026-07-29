# 02 · 航天器机械系统总结

> 适用范围：Space Embodied Robot 自由漂浮空间服务航天器具身智能机械臂系统——12U 级服务星平台的机械架构现状。
> 本文只转述仓库受控文件与机器裁决，不构成任何升级声明。科学结论以 Gate JSON / SSOT 为唯一权威；测试 PASS ≠ Gate PASS。状态标注：PASS / HOLD / FAIL / PLANNED。

## 1. 航天器平台

### 1.1 平台定位与包络

平台为 **12U 级自由漂浮服务平台**的工程数字样机。"12U 级"是项目内部构型与任务尺度描述，**不表示**已获得任何指定 CDS / 部署器的外部合规认证（状态：**HOLD**，`UNSOURCED_BLOCKED`——现行 Cal Poly CDS 与所选部署器 ICD 均未准入，见 `structure/MASS_BUDGET.md`、`structure/STRUCTURE_DELTA.md` S-01）。

- 当前原生显示包络：半宽 ±113.15 mm（可用全宽 226.3 mm），四根 17×17 纵梁位于角点 ±101.65 mm、X ∈ [−183, 183] mm（即 366 mm 原生显示长度）。出处：`20_engineering/cad/Space_Embodied_Robot_CAD_V2_2_NATIVE/V22_NATIVE01_PHASE1_REPORT.md`。
- 已登记冲突（保留，不得消解）：**366 mm 原生显示长度 vs 340.5 mm 历史动力学/显示轨**；NASA 2026 SOA 表中 12U 标准尺寸 226.3 × 226.3 × 366 mm 与项目冻结显示 profile 340.5 × 226.3 × 226.3 mm 不一致，当前 profile 标记 `NON_FLIGHT_DISPLAY_ONLY`（`10_research/knowledge_base/spacecraft_mechanical_design/README.md`）。
- 坐标约定（SSOT `20_engineering/stage1_spacecraft_layout/04_mass_inertia_budget/coordinate_frame_definition_v0.md`）：`+X_S` 由后服务舱指向前任务舱（任务面方向）；`+Y_S` 指向右太阳翼侧；`+Z_S` 按右手系补全（舱顶方向）。

### 1.2 三舱布局（状态：语义已建立 PASS／设备闭合 HOLD）

| 舱段 | 职责 | 当前状态 |
|---|---|---|
| 前任务舱（+X 端） | B601 安装、捕获载荷扩散、任务视觉与末端电子学 | 主结构与安装链几何已成形；真实设备与载荷未签署（HOLD） |
| 中央平台舱 | OBC、EPS/PMAD、电池、IMU、反作用轮 | 甲板与体积 owner 已划；选型、质量、热接口未闭合（HOLD） |
| 后服务舱（−X 端） | 推进、通信、集成与服务接口 | 包络与维护语义；推进未选型未资格化（HOLD） |

V2.2 NATIVE 中对应实体为前/中/后三块舱甲板（z ∈ [−40, −36] mm）加 5 环框 + 4 纵梁 + 6 可拆外板的主结构（`V22_NATIVE01_PHASE1_REPORT.md`；机器裁决 N6 PASS：主结构为框架式而非单一方盒）。三舱首先是结构与接口责任划分，不是用虚构设备填满 CAD。

### 1.3 太阳翼方案（状态：布局合同 PASS／收拢合规 FAIL-未闭合／翼板 PLANNED）

- 方案：**双侧下置、外挂式书本折叠（书页式）太阳翼**，左右两翼绕各自铰链独立展开；冻结的部署顺序为"太阳翼先释放展开并确认 → 然后才允许 B601 释放"（`structure/STRUCTURE_DELTA.md` C-09；布局接口合同 `20_engineering/cad/Space_Embodied_Robot_CAD_V2_2/110_Layout_and_Deployment_01/design/layout_decision_contract.json`，真值索引描述原文"下置书页翼"）。
- 翼根现状：V2.2 NATIVE 第一阶段曾把铰链置于 bus 内侧（X[126,174]、Y=±76），经衔接排查判定与"外挂式书本折叠翼根"架构相反，已按 Codex `SOLAR-ROOT-01` 重做（每侧 14 件，根部基座 X[−79,−43]、自 |Y|=113.15 向外、Ø8 通销、双扭簧、HDRM 座、硬止挡；机器裁决 N9 PASS，详见 `CODEX_CONTINUATION_RECONCILIATION.md` O9）。
- **负结果（必须保留，未闭合）**：收拢翼包宽 **238.3 mm > 226.3 mm**（超 12.0 mm）；翼根机构双侧下限宽 **302.3 mm > 226.3 mm**。两项已写入 Master Skeleton `PARAM_*` 属性（N10 PASS，`NEGATIVE_PRESERVED_NOT_CLOSED`）；当前封装**不能**被写成 12U 合规（`STRUCTURE_DELTA.md` C-05）。
- 翼板本体尚未建立（PLANNED，第二阶段），翼根至翼板根缘（Y=±110）的伸臂连接段标记 TBD。

### 1.4 B601 安装区域（状态：几何占位 PASS／物理接口 HOLD）

- 位置与朝向：安装区位于舱顶前方 +X 端。适配器外端面显示轨 `MOUNT_FACE_X = 198 mm`（2026-07-27 人工批准）；动力学/PDR 轨 `T_SM = [185.25, 0, 0] mm`、`R_SM = R_y(+90°)`（即 `[0, 1.5707963, 0] rad`，SSOT `nominal_frozen_v1`）。**双轨冲突未裁决**（V2.2 NATIVE 开放项 O3；`STRUCTURE_DELTA.md` I-02/I-03：物理飞行安装位置与朝向均为 `PLACEHOLDER`，禁止静默合并两轨）。
- 机械接口：Ø100 中央接口（轴平行 X）+ 160×160×12 mm 适配板 + Ø110 导向凸台，经载荷扩散板 → 前端框进入主结构；孔位、螺栓分布、材料、预紧全部 `PLACEHOLDER`（`STRUCTURE_DELTA.md` I-04/I-05，HOLD）。
- 25° clocking（安装面时钟角）：O11 机器裁决 `CLOCKING_REQUIRED_VALUE_FREE_ABOVE_7.894DEG`——时钟角是必需的（无时钟角时臂横向破包络 38.59 mm），具体数值由 q1 限位余量决定，25° 提供 17.106° 余量且**已人工批准**；但批准范围被 B5.1 Gate 限定为 `RATIFIED_FOR_B5_1_ENGINEERING_CANDIDATE_ONLY`（仅限 B5.1 工程候选，见 `B51_GATE.json` 与 `O11_CLOCKING_ADJUDICATION_REPORT.md`）。

## 2. 当前冻结构型：V2.2 NATIVE（冻结基线，真值等级 Level 0）

当前唯一冻结的整星原生 CAD 基线为 `20_engineering/cad/Space_Embodied_Robot_CAD_V2_2_NATIVE/Assembly/Space_Embodied_Service_Spacecraft_V2_2.SLDASM`，在项目真值索引（`01_project/competition/PROJECT_ONBOARDING_PACKAGE/PROJECT_TRUTH_INDEX.json`）中登记为 `frozen_v2_2_native_cad`、**authority_level = 0**（该索引 authority_scale 第 0 级 = accepted URDF / 冻结 CAD / 机器 Gate/SSOT；B5.1R1 锁定的 canonical 顶层装配）。

- 机器裁决：`NATIVE01_PHASE1_BUILT_PASS`（13/13 项 PASS：原生文件、冷启动重开断链 0、零重复装入、9 配置冷读回、全树干涉 0、框架式主结构、翼根实体化、权威与许可、O9 翼根对齐、O10 负结果保留、O11/O13 裁决、原生工程图存在），`evidence/phase1_machine_verdict.json`。
- **声明上限（不得升级）**：`review_status = PENDING_HUMAN_REVIEW`、`next_stage_authorized = false`。该裁决只覆盖原生构建验收面，不授权整臂运动、收拢闭合、制造或飞行发布（PASS 范围受限）。

冻结基线的布局语义（与 §1 对应）：

| 区域 | 内容 | 状态 |
|---|---|---|
| 下置书页式太阳翼 | 左右翼根子装配各 14 实体件（O9 返工后），机构自 bus 侧面 \|Y\|=113.15 向外 | 几何 PASS（原生构建面）；收拢超宽负结果未闭合 FAIL-保留 |
| 顶部 B601 收拢走廊 | `04_ARM_STOW_SUPPORT`：O13 v3 三鞍座（`Aft_Saddle` X[−20,0]、`Mid_Saddle` X[80,100]、`Fwd_Saddle` X[160,180]，塔高 147.93 / 101.77 / 96.27 mm 全 ≤150）+ 发射锁参考 + 释放净空包络 | 站位几何 PASS；接触资格（垫材料、预紧、发射载荷、壳体承载）HOLD；收拢向量 `CANDIDATE_HOLD` |
| 前主承载区域 | `02_B601_Mount_and_Load_Path`：扩散板 → 前端框 → 法兰 → 160×160×12 适配板 → Ø110 凸台 + 双载荷桥 + 线束通道 + 内维修盖 | 拓扑 CONFIRMED_TOPOLOGY_ONLY（`structure/LOAD_PATH.md`）；截面/材料/连接/刚度/强度全 PLACEHOLDER（HOLD） |
| 后腕部支撑 | 收拢后臂的腕部朝 −X 后方，由尾部辅助鞍座（O13 v3 `Aft_Saddle`，接触高 z=261.08）承托；设计意图为主根部硬点 + 远端/腕部辅助鞍座的多点直接载荷旁路（`STRUCTURE_DELTA.md` C-08） | 概念与站位 PASS；物理锁点坐标、预紧、HDRM 选型 HOLD（分离螺母仅 `DESIGN_ONLY` 候选） |

载荷路径主链（仅确认拓扑，`structure/LOAD_PATH.md`）：`B601 A0 → IF-RM-002 → 上法兰/适配器 → 载荷扩散板与主承力凸台 → 前任务面扩散区 → 前横向框 → 四条纵向主构件 → 舱段横框 → 部署器凸耳/导轨接口`。发射工况载荷必须经具名 HDRM 锁点直接旁路到主结构，**谐波/QDD 减速器不得承载**（C-06 硬约束）。

## 3. 构型状态机

状态语义出处：`20_engineering/cad/Space_Embodied_Robot_CAD_V2_2/110_Layout_and_Deployment_01/design/state_policy.json`（七态策略，真值等级 Level 1）。下表为任务要求的六态；该策略另登记第七态 `DEPLOY_FAILED_BOTH`（双翼均 0° 未展开，`DIAGNOSTIC_ONLY`）。

| 状态 | 定义（太阳翼 L/R 角度 + B601 表示） | 出处文件 | 验证状态 |
|---|---|---|---|
| `STOWED` | 0° / 0°，收拢；要求 B601 HIFI 表示但当时不可用 | `state_policy.json`；O13 v3 收拢向量（`O13_STOW_VECTOR_V3_REPORT.md`）；V2.2_NATIVE `STOWED` 配置 | **HOLD**：`HOLD_B601_HIFI_ABSENT`；收拢向量 `CANDIDATE_HOLD`（几何约束满足、接触资格未定）；`STOW_Z_LIMIT = UNKNOWN`；原生配置冷读回仅证明配置持久性（N4 PASS），非收拢合格 |
| `DEPLOYED_NOMINAL` | 90° / 90°，双翼展开 + q0 保守代理臂 | `state_policy.json`（绑定 `staging/state_DEPLOYED_NOMINAL_Q0.step`） | **HOLD**：`DIAGNOSTIC_ONLY`——仅命名静态场景，不是工作空间或连续净空证明 |
| `L_FAIL` | 左翼 0°（未展开）/ 右翼 90° + q0 代理 | `state_policy.json`；V2.2_NATIVE 同名配置 | **HOLD**：`DIAGNOSTIC_ONLY`；V2.2_NATIVE 第一阶段与 `R_FAIL`/`PARTIAL_DEPLOYMENT` 几何等同（开放项 O7，翼板本体不在范围内） |
| `R_FAIL` | 右翼 0° / 左翼 90° + q0 代理 | 同上 | **HOLD**：`DIAGNOSTIC_ONLY`；几何等同说明同 `L_FAIL` |
| `PARTIAL` | 中间展开态，角度未定义 | `state_policy.json` | **HOLD**：`UNKNOWN_HOLD`——5/15/30/60° 诊断样本不得定义正式 `PARTIAL` 状态 |
| `SERVICE` | 维护/服务态，访问顺序与服务位形待定 | `state_policy.json`；V2.2_NATIVE 以 `MAINTENANCE` 配置实现开盖态（抑制 `Removable_Panels`） | **HOLD**：`PENDING_RATIFICATION_HOLD`——无访问顺序、服务位形或原生配置授权；`MAINTENANCE` 配置冷读回仅证明配置机制可用 |

补充仓库事实（如实登记）：

- B5.1 Gate G5 对 `DEPLOYED_NOMINAL / L_FAIL / R_FAIL / DEPLOY_FAILED_BOTH` 的连续间隙评价全部为 `UNKNOWN_NOT_EVALUATED`（`HOLD_NOT_RUN`，被 G2/G3/G4 阻塞）——**任何"失效态间隙已验证"的说法都不成立**。
- V2.1 顶层装配存在同名 8 配置（含上述六态），但只读审计显示 `config_states_distinct = 1`——各配置几何状态无区分，仅为标签（`20_engineering/cad/audit/sw_open_rebuild_check.json`）。V2.2（非 NATIVE）为 6 种可区分状态；V2.2 NATIVE 为 3 种可区分状态、9 个配置（含 2 个工程对照配置 `STOW_VENDOR_25DEG_PROPOSAL`、`STOW_NO_CLOCK_COMPARATOR`，后者为已证伪对照组，仅保留作反例证据）。

## 4. 质量与惯量

质量预算 SSOT：`structure/MASS_BUDGET.md` 与 `20_engineering/stage1_spacecraft_layout/04_mass_inertia_budget/mass_inertia_budget_v1.csv`（真值索引登记为 `mass_inertia_status_ssot`）。**当前裁决：`UNSOURCED_BLOCKED`**——12U 质量上限、各分系统分配、余量全部为 `PLACEHOLDER`，"臂+平台是否超限"不可判定（`NOT_COMPUTABLE`）。

关键数字（严格按文件口径）：

| 项目 | 数值 | 状态与口径 |
|---|---|---|
| B601 数字模型质量 | 4.6955559493429862 kg | **PASS（限模型口径）**：accepted URDF 逐连杆数字求和，唯一动力学质量权威；已移至 `model_only_reference`，**不是实物称重，不参与物理 BOM 加总**（`STRUCTURE_DELTA.md` I-01） |
| 捕获目标：碎片 | 150.0 kg | 模型值（`target_debris_v0`，build123d 块模型，confidence=low）；仅任务对象设定，非服务星质量 |
| 捕获目标：目标星 | 22.0 kg | 模型值（`target_satellite_v0`，同上） |
| 旧 `servicer_12U_v0` | 24.0 kg | **CORRECTED**：历史配平目标，已排除出 BOM 与上限比较 |
| 旧 `servicer_12U_bus_v1` | 23.3032134 kg | **CORRECTED**：旧数字总线快照，非称重值，不可再与分系统行相加 |
| 旧安装适配器 `robot_mount_adapter_v0` | 1.2 kg | **CORRECTED**：有效密度估算；新 BOM 为 `PLACEHOLDER` |
| 旧 PDR 合计 | 29.8955559493429862 kg | **CORRECTED**：`AUDIT_ONLY_NOT_BASELINE`，大部分真实硬件缺失，**不能称整星质量** |
| 12U 质量上限 / 平台物理质量 / 余量 | `PLACEHOLDER` | **HOLD（`UNSOURCED_BLOCKED`）**：CDS、部署器 ICD、逐项 BOM 与称重均未准入 |

工程纪律：任何对象缺质量/质心/惯量/坐标系/参考点之一即 `blocking_TBD`，**禁入下游动力学**（`mass_inertia_budget_notes.md` 阻塞规则）；`PLACEHOLDER` 不能当零。解除阻塞路径：准入 CDS/部署器 ICD → 冻结选型与 datasheet → 按 `ASSEMBLY_GROUND.md` M1–M5 插入点分级称重（M4 最终收拢构型称重完成前，不得释放 GJM 与角动量预算的新物理基线）。

## 5. 与 B601 的结构接口现状

B601↔平台结构接口的当前裁决为 B5.1 最终裁决 **`B51_REVISE_INTERFACE_COLLISION`**（出处：`20_engineering/cad/B5_1_B601_interface_closure_candidate/07_VERIFICATION/B51_GATE.json`）：

- **G2 `FAIL_GEOMETRY_REDESIGN_REQUIRED`**：H10 接口台账 **28 行全开（28/28 OPEN），其中 8 行 `UNACCEPTABLE_COLLISION`**；B5.1 纵梁基准 105.65 mm vs canonical 101.65 mm（偏差 4.0 mm）；G07/G08 鞍座候选距 canonical 主结构 3.0 mm，落在可拆面板层上，载荷路径未到达主结构（**FAIL**，控制性失败）。
- G1 `HOLD_HUMAN_DECISION_REQUIRED`；G3 `HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LIMIT_MATES_MISSING`；G4 `HOLD_PHYSICAL_RESTRAINT_AND_RELEASE_INTERFACE`（收拢/释放物理接口仅概念文档）；G5/G6 `HOLD_NOT_RUN`；G7 `HOLD_PARTIAL_DIGITAL_THREAD`。仅 G0 PASS（基线防污染）。
- Gate `claim_limits` 原文：`NOT_COMPLETE`、`NOT_FLIGHT_READY`、`NOT_MANUFACTURING_READY`、`NO_LAUNCH_QUALIFICATION`。
- B5.1R1 授权返工线：Phase 0 完成（`B51R1_PHASE0_CAUSALITY_AND_CONTRACT_BASELINE_COMPLETE_WITH_MEASUREMENT_HOLD`，4 mm/3 mm 因果链诊断 PASS、H10 继承 0/28 闭合），Phase 1 启动包在 `B51R1_PHASE1_START_PACKAGE\`，下一授权门未通过（PLANNED）。

接口问题的逐项状态、因果链与对新人的禁止事项，见本包 [04 · B5.1 当前状态裁决说明](./04_B51_STATUS.md)。

---

*真值来源：`structure/LOAD_PATH.md`、`structure/MASS_BUDGET.md`、`structure/STRUCTURE_DELTA.md`、`structure/ASSEMBLY_GROUND.md`、`20_engineering/cad/Space_Embodied_Robot_CAD_V2_2_NATIVE/`（`V22_NATIVE01_PHASE1_REPORT.md`、`O11_CLOCKING_ADJUDICATION_REPORT.md`、`O13_STOW_VECTOR_V3_REPORT.md`、`CODEX_CONTINUATION_RECONCILIATION.md`、`evidence/phase1_machine_verdict.json`）、`.../110_Layout_and_Deployment_01/design/state_policy.json`、`20_engineering/cad/audit/sw_open_rebuild_check.json`、`20_engineering/stage1_spacecraft_layout/04_mass_inertia_budget/`、`B51_GATE.json`、`10_research/knowledge_base/spacecraft_mechanical_design/README.md`、`10_research/mechanical_design_progress_gallery_20260729/`。若本文与机器裁决文件冲突，以机器裁决文件为准。*
