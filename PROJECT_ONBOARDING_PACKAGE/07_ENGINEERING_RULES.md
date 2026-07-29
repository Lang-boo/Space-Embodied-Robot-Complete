# 07 工程规则（新成员必读禁止事项）

> 适用对象：Space Embodied Robot 自由漂浮空间服务航天器具身智能机械臂系统项目全体新入驻研究人员（机械 / 航天 / 机器人方向）。
> 项目：中国研究生未来飞行器创新大赛（第十二届），12U CubeSat 服务星 + reBot B601 六自由度机械臂，自主捕获翻滚非合作目标（150 kg 碎片 / 22 kg 目标星），提交硬截止 2026-09-01。
> 本文件只定义工程纪律，不产生任何新的科学结论。状态标注约定：PASS / HOLD / FAIL / PLANNED，全部以机器裁决 JSON 为准。

---

## 1. 六条绝对禁止

以下六条没有例外、没有"临时先改一下"。违反任何一条，直接后果是你产生的全部下游结论作废，且污染他人已冻结的证据链。

### 1.1 禁止修改 accepted URDF

- 唯一动力学质量权威：`20_engineering/cad/spacecraft_layout/arm_b601_v1/arm_b601_v1.urdf`，质量 4.6955559493429862 kg，拓扑 `6R + 1 fixed + 2P`。
- 该 URDF 及其钉死的包哈希（pinned package hashes）是 B601 运动学树、连杆/关节命名、父子关系、关节类型/轴线/原点/限位、连杆质量/质心/惯量的最高权威（真值等级第 1 级，见第 2 节）。
- 理由：sim_05（臂致基座姿态扰动峰值 19.20°）、sim_10（裁决 `SIM10_GATES_PASS`）、sim_11 v1.1（裁决 `SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS`）等全部已通过的机器 Gate 都建立在该动力学参数之上。**改质量 = 推翻全部仿真结论**，所有 PASS 裁决立刻失去依据。
- 后果：任何对 accepted URDF 的未授权修改视为推翻全项目科学证据链，必须回滚并重新审计。

### 1.2 禁止修改冻结 V2.2 CAD 基线

- 冻结对象：V2.2 / V2.2_NATIVE 原生 CAD 证据（spacecraft layout、安装/传力路径设计意图、stow-support 与 solar-root 设计意图，含其中显式记录的负结果与 `UNKNOWN` 字段）。
- 理由：冻结基线是 B5.1 裁决（`B51_REVISE_INTERFACE_COLLISION`）和 B5.1R1 返工线的对照基准。改动基线会使 28 项 H10 接口记录、8 项 `UNACCEPTABLE_COLLISION` 的 before/after 闭包失去参照。
- 后果：基线被改后，H10 逐行 exact-BREP 闭包（B5.1R1 下一步第 4 项）无法进行，返工线整体失效。

### 1.3 禁止把候选设计称为已完成设计

- 凡路径含 `_candidate` 的目录（如 `20_engineering/cad/B5_0_B601_space_manipulator_candidate/`、`20_engineering/cad/B5_1R1_B601_interface_collision_and_articulation_rework_candidate/`）内资产，一律是 **provisional geometry（暂定几何）**，直到其自身 Gate 通过。
- 当前真实状态：B5.1 裁决 `B51_REVISE_INTERFACE_COLLISION`——G0 PASS；G1 `HOLD_HUMAN_DECISION_REQUIRED`；G2 `FAIL_GEOMETRY_REDESIGN_REQUIRED`（28 项 H10 全开、8 项 `UNACCEPTABLE_COLLISION`）；G3 `HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LIMIT_MATES_MISSING`；G4 `HOLD_PHYSICAL_RESTRAINT_AND_RELEASE_INTERFACE`；G5/G6 `HOLD_NOT_RUN`；G7 `HOLD_PARTIAL_DIGITAL_THREAD`。**未授权任何 COMPLETE / FLIGHT_READY / MANUFACTURING_READY 声明。**
- B5.1R1 返工线状态：Phase 0 完成（`B51R1_PHASE0_CAUSALITY_AND_CONTRACT_BASELINE_COMPLETE_WITH_MEASUREMENT_HOLD`，带测量 HOLD），Phase 1 启动包位于 `B51R1_PHASE1_START_PACKAGE\`，下一 Gate 为 `COMP-PROT-03-A4-B5.1R1-PHASE1-MASTER-SKELETON-V2-AND-NATIVE-REWORK-AUTHORIZATION`（PLANNED，未通过）。
- 后果：把候选写成"已完成设计"属于虚报状态，违反铁律并误导后续装配与仿真输入。

### 1.4 禁止把仿真结果称为飞行验证

- 仿真 Gate PASS（如 `SIM10_GATES_PASS`、`SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS`）只证明**模型内、参数卡下**的结论成立，不是飞行验证、不是硬件验证。
- 反例警示：SAFE-00 运行时安全门虽 47/47 PASS，但 `review_status=PENDING_REVIEW`、`next_stage_authorized=false`；CTRL-02 的 L0 硬件有效稳定性为 `NOT_EVALUATED_NO_ACTUATOR_DYNAMICS`——即连执行器动力学都尚未评估。
- 后果：把仿真称为飞行验证属于科学不端级别的夸大，且会触发 e15 式重复认证（`REPEAT_ANCF_CERTIFICATION`：全耦合新模型须重过该 Gate）。

### 1.5 禁止用视觉 CAD 质量替代动力学质量

- 权威分离（BASELINE_TRUTH_HIERARCHY）：B601 模型质量/质心/惯量的控制源是 accepted URDF；**禁止替代物**包括 SolidWorks 默认密度、体积拟合实体（volume-fit solids）以及任何从外观 CAD 反推的质量。
- 同理：B601 运动学树禁止用 vendor STEP 或 CAD 外观替代；spacecraft 显示布局禁止静默使用动力学包络；spacecraft 动力学坐标系禁止用原生显示安装面替代；材料/载荷/紧固件/HDRM 在签署前一律 `UNKNOWN/TBD`，禁止用"看起来合理"的目录假设填充。
- 后果：视觉质量与真实动力学质量可差数倍（参见第 5 节帆板质量占位案例），会使"柔性反馈可忽略"这类关键结论在真实参数下翻转。

### 1.6 禁止删除/淡化 FAIL、HOLD 记录

- 显式保留的冲突与负结果（不得关闭、隐藏、抑制、减薄、移动或赋无支撑默认值）：
  - 366 mm 原生显示长度 vs 340.5 mm 动力学/显示历史；
  - `MOUNT_FACE_X=198 mm` 视觉轨 vs `T_SM=185.25 mm` 动力学/PDR 轨；
  - 25° clock 批准措辞冲突；
  - O13 stow vector 保持 `CANDIDATE_HOLD`；
  - `STOW_Z_LIMIT=UNKNOWN`；
  - C5 `238.3 mm > 226.3 mm`；
  - solar-root 下界宽度 `302.3 mm > 226.3 mm`；
  - 结构载荷、材料、接头与紧固件保持 unknown；
  - 物理 TCP、F/T 硬件、相机选型、接触与 HDRM 鉴定保持 open。
- 预注册负结果（如 Wave 1 的 C3 孤立零空间真零、冻结增益闭环锚超差等七项）同样必须保留，引用时须带"冻结增益与预注册轨迹下"限定。
- 后果：删除/淡化 FAIL、HOLD 记录 = 篡改裁决历史。Gate 数值、布尔值、字段结构与裁决文本在任何迁移、返工、展示中必须保持语义一致。

---

## 2. 真值等级制度

仓库 `BASELINE_TRUTH_HIERARCHY.md` 定义了从高到低的权威顺序（数字越小权威越高，高等级与低等级冲突时以高等级为准）：

| 等级 | 来源 | 权限 |
|---|---|---|
| 1 | accepted B601 URDF 及 pinned package hashes：拓扑、连杆/关节命名、父子关系、关节类型/轴线/原点/限位、质量/质心/惯量 | 动力学最高权威 |
| 2 | 冻结的项目接口/坐标系合同与当前机器 Gate | 接口与裁决权威 |
| 3 | 冻结 V2.2/V2.2_NATIVE 原生 CAD 证据：布局、安装/传力路径、stow-support、solar-root 设计意图，含显式负结果与 UNKNOWN | CAD 基线权威 |
| 4 | pinned vendor B601 STEP 与厂商文档 | 仅视觉外观参考 |
| 5 | V2.2 donor STEP/原生子装配 | 仅布局与工程参考 |
| 6 | 图片、论文、无尺寸比例 | 仅设计意图参考 |
| 7 | 新 B5.0 工程候选（candidate） | 暂定几何，Gate 通过前无任何权威 |

铁律配套规则：

- **科学结论只认机器裁决 JSON**（各胶囊的 `results/*gate*.json`、`*_gate_check.json`）。**测试 PASS ≠ Gate PASS**——测试通过只是 Gate 的输入之一。
- 展示页、README、知识库、仪表板**不得升级裁决**；摘要不覆盖原始 Gate。
- 引用任何已验证数值（如 sim_05 19.20°、sim_07 ≈92×、sim_10 9000 点扫描、|H_c|=3.65 N·m·s）时不得改数字，须回到对应 Gate JSON 核对。

---

## 3. 工程处置细则（B5.1R1 Engineering disposition，逐条译注）

以下九条来自 `B51R1_CURRENT_STATUS.md` 的 Engineering disposition 段，是 B5.1 裁决后授权的返工纪律，违反即返工无效：

1. **不得整体平移 4 mm**（Do not translate all geometry by `4 mm`）。4 mm 因果链的裁决是 `PASS_DIAGNOSTIC`——它是陈旧遗留基准加上截面/板层定义变化造成的诊断结论，不是几何修复指令。
2. **不得把 3 mm 板层当垫片指令**（Do not treat the `3 mm` panel layer as a shim instruction）。3 mm 因果链同为 `PASS_DIAGNOSTIC`：它是可拆卸面板层，**不产生任何连接贡献**（no attachment credit）。
3. **零距离/零共体积不算连接**（Do not count zero distance/zero common volume as attachment）。两个面贴在一起不等于有连接关系，连接必须有显式定义。
4. **任务面、动力学安装面、显示安装面与 25° clocking 是四个不同的命名权威**（Keep task face, dynamics mount, display mount, and `25 deg` clocking as distinct named authorities）。禁止互相混用或静默替代——这正是第 1.5 条权威分离在接口几何上的具体化。
5. 未来接口几何必须从**命名规范主面**（named canonical primary faces）重建，并保持显式的面板语义（maintain explicit panel semantics）。
6. **H10 共因不闭合单行**（A common H10 root cause does not close an individual row）。28 项 H10 接口记录即使同根因，也必须**逐行**做 before/after exact-BREP 闭包（当前状态 `28/28 OPEN`、`0/28 CLOSED`）。
7. **原生运动必须驱动九个命名关节——含两个独立 P 关节——而不是坐标绝对变换**（A future native articulation must drive nine named joints, including two independent P joints, rather than coordinate absolute link transforms）。当前 native articulation 为 HOLD：驱动器、限位、零参考、固定件与 2P 均未完备，G3 的 `HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LIMIT_MATES_MISSING` 即此问题。
8. **文档重开不能替代文档内可复位序列**（A document reopen may test persistence but cannot substitute for a resettable in-document sequence）。重开只能检验持久性，不等于模型可复位。
9. 未来 stow 设计必须对每个状态/接口/自由度**只分配一次**，并显式论证任何柔顺、浮动、间隙或有意冗余（当前 stow restraint 为 `CONTRACT_ONLY`，无数值载荷或反力分摊贡献）。

后续工作授权顺序（仅在指定 Gate 通过后才允许）：Master Skeleton V2（源绑定属性）→ adapter A/B/C 可比几何 → 完整原生 `6R + 1 fixed + 2P` 运动 → H10 逐行闭包 → T005-A/B/C → 冻结 G4 几何与接触/释放架构 → 连续间隙与批准输入结构趋势。当前适配器 A/B/C 权衡为 `NO_DOWNSELECT`（39 条准则行，加权分全空），禁止提前选型。

---

## 4. 目录与命名纪律（REORG04 八域规则）

当前目录裁决 `REORG04_ROOT_COLLAPSE`：根目录业务资产只允许进入以下八个域，**禁止**重新建立根级 `sim/`、`config/`、`docs/`、`results/`、`src/`、`pdf/` 或"补充论文"等平行目录。

| 域 | 唯一职责 |
|---|---|
| `01_project/` | 治理、比赛材料、人工输入 |
| `10_research/` | 研究状态、架构、论文与专题规划 |
| `20_engineering/` | 参数卡、CAD、接口和系统设计 |
| `30_simulation/` | 仿真、控制、安全和机器 Gate 胶囊 |
| `40_evidence/` | 图、表、视频、离线展示和证据快照 |
| `50_literature/` | 题录、阅读卡和论文 PDF |
| `70_tools/` | 研究看板与项目可视化工具 |
| `80_third_party/` | 外部代码和第三方依赖 |

落位纪律：

- 新参数进 `20_engineering/config/`；新展示工件进 `40_evidence/`；新工具进 `70_tools/`。
- `30_simulation/<module>/` 内部可保留 `src/`、`tests/`、`results/`、`docs/` 模块子目录；每个 sim_XX/eXX 自带 results/tests/docs/机器裁决。
- 命名规则见 `01_project/governance/naming_convention.md`；REORG02/03/04 整理报告见 `01_project/governance/`。
- 路径迁移只允许路径字符串与文件 SHA-256 变化；Gate 数值、布尔值、字段结构与科学裁决文本必须与迁移前基线一致。

---

## 5. 参数 SSOT 纪律

占位参数（placeholder / PROVISIONAL 参数）只有一个合法修改位置：**参数卡 yaml**。禁止把参数值散落在文档、报告、聊天记录里——文档里出现的参数值只是引用，不是源。

当前两个高优先级占位参数：

- **帆板质量 0.348 kg（SSOT 占位）**：真实值 2–5 kg/m²，差 5–10 倍。真实参数下"A1 柔性反馈可忽略"结论可能翻转，属论文最大硬伤。只许修改 `20_engineering/config/coupled_scene/coupled_model_v0.yaml` 的占位字段，改后**必须重跑 sim_11 全部场景与 Gate**。
- **接触时间 T_c = 20 ms（名义 PROVISIONAL）**：待硬件组实测 B601 夹爪闭合时间。只许修改 `scene_A2_capture.yaml` 的 `contact.T_c_ms_nominal`，改后重跑带宽口径 Gate（5–100 ms 已扫掠，帆板模态参数同为占位）。

通用规则：任何 `UNKNOWN/TBD/PROVISIONAL` 参数在签署前禁止用"合理假设"填实；替换占位参数后，引用该参数的全部仿真与 Gate 必须重跑重裁（参考 sim_11 v1.0 → v1.1 的 G4 FAIL → `SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS` 闭环先例）。

---

## 附：本文件真值来源

- `<ROOT>\CLAUDE.md`（项目约束、真值入口、占位参数待办）
- `<ROOT>\PROJECT_MAP.md`（REORG04 八域与路径/证据规则）
- `<ROOT>\20_engineering\cad\B5_1R1_B601_interface_collision_and_articulation_rework_candidate\B51R1_CURRENT_STATUS.md`（Engineering disposition 九条与授权顺序）
- `<ROOT>\20_engineering\cad\B5_0_B601_space_manipulator_candidate\00_AUDIT\BASELINE_TRUTH_HIERARCHY.md`（真值等级、权威分离、保留冲突清单）

> 若本文件与上述来源冲突，以来源文件与各机器 Gate JSON 为准。
