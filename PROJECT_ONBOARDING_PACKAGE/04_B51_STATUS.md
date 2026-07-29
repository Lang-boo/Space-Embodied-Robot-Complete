# 04 · B5.1 当前状态裁决说明

> 适用范围：B5.1（B601 机械臂接口闭合 / 关节运动 / 收拢）候选工程线及其授权返工线 B5.1R1。
> 本文只转述机器裁决与状态文件，不构成任何升级声明。科学结论以 Gate JSON 为唯一权威；测试 PASS ≠ Gate PASS。

## 1. 当前裁决

**最终裁决（Final verdict）：`B51_REVISE_INTERFACE_COLLISION`** —— 状态：FAIL 主导（G2 控制性失败），整体处于返工状态。

出处：`20_engineering/cad/B5_1_B601_interface_closure_candidate/07_VERIFICATION/B51_GATE.json`（`final_verdict` 字段）与 `B51_CURRENT_STATUS.md`。

必须明确的三条否定声明（Gate JSON `claim_limits` 原文）：

- **不是 `COMPLETE`**（NOT_COMPLETE）
- **不是 `FLIGHT_READY`**（NOT_FLIGHT_READY）
- **不是 `MANUFACTURING_READY`**（NOT_MANUFACTURING_READY），且 `NO_LAUNCH_QUALIFICATION`

该父裁决**至今未被撤销**。B5.1R1 不是推翻裁决，而是该裁决之下的**授权返工线**（见第 4 节）；在 B5.1R1 的后续 Gate 正式关闭 G2/G3/G4 之前，父裁决持续有效。

Gate 裁决逻辑（`verdict_logic` 原文要点）：

- `G0_PASS_RULES_OUT_BASELINE_CONTAMINATION` —— G0 PASS 仅排除基线污染；
- `G2_FAIL_REQUIRES_INTERFACE_COLLISION_REVISION` —— G2 FAIL 要求接口碰撞改版；
- `G1_HOLD_DOES_NOT_OVERRIDE_G2_FAIL` —— G1 HOLD 不覆盖 G2 FAIL；
- `ANY_FUTURE_ACCEPTED_6R_EVIDENCE_DOES_NOT_OVERRIDE_G2_FAIL` —— 未来任何被接受的 6R 证据也不覆盖 G2 FAIL；
- `CURRENT_DIAGNOSTIC_RECOVERY_DOES_NOT_CLOSE_6R_2P_OR_NATIVE_LIMIT_MATES` —— 当前诊断性恢复不关闭 6R/2P/native 限位 mate 缺口。

## 2. Gate 逐项表

| Gate | 状态 | 含义（工程化转述） | 出处文件 |
|---|---|---|---|
| G0 | **PASS** | 基线保护通过：canonical V2.2/B5.0 输入锁定、native 冷重开引用封存 56/56 在 B5.1 副本内、源哈希保持。声明范围仅限"引用封存与源哈希保持"，不证明任何接口正确性 | `00_AUDIT/B51_INPUT_LOCK_V2_CANONICAL.json`、`00_AUDIT/B51_NATIVE_REFERENCE_CONTAINMENT.json`（登记于 `07_VERIFICATION/B51_GATE.json`） |
| G1 | **HOLD** `HOLD_HUMAN_DECISION_REQUIRED` | 部分通过、需人工决策：Mode A 判定为"对当前 core box 代理不满足包装/架构合规"，Mode B"建议工程继续但未获批准"；发射/部署器 ICD 未绑定 | `07_VERIFICATION/B51_PHASE_BC_GATE.json`、`01_REQUIREMENTS/B51_PACKAGING_ENVELOPE_DECISION.md`、`01_REQUIREMENTS/B51_INTERFACE_CONTROL_DRAWING.md` |
| G2 | **FAIL** `FAIL_GEOMETRY_REDESIGN_REQUIRED` | H10 接口台账 **28 行全开（28/28 OPEN），其中 8 行 `UNACCEPTABLE_COLLISION`**；B5.1 纵梁基准中心 105.65 mm vs canonical 101.65 mm，**基准偏差 4.0 mm**；G07/G08 双鞍座候选距 canonical 主结构均为 **3.0 mm**（落在可拆板表面 0.0 mm，未直接坐到主结构纵梁/框架上） | `07_VERIFICATION/interface/B51_CANONICAL_INTERFACE_BREP_AUDIT.json`、`02_INTERFACE/B51_H10_CANONICAL_REDESIGN_ACTIONS.md` |
| G3 | **HOLD** `HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LIMIT_MATES_MISSING` | 无被接受的完整 6R 运行：T005 随机位形验证**未通过**（仅到达首位形后 mate 重建失败）；T004 中止；T003 为只读状态诊断（10/10 合法方向、2/2 非法限位拒绝、6/6 离轴拒绝），仅"文档重开"恢复了重建后 FK，且该结果**仅为诊断、无工程采信**；2P 证据 NOT_IMPLEMENTED、native 限位 mate 缺失 | `07_VERIFICATION/articulation/B51_SEGMENT_CHAIN_6R_20260728T005.json`、`...T003.json`、`...T004_ABORTED.json`、`B51_T003_OFF_AXIS_STATE_DIAGNOSTIC.json` |
| G4 | **HOLD** `HOLD_PHYSICAL_RESTRAINT_AND_RELEASE_INTERFACE` | HDRM/物理收拢与释放接口未闭合：仅有概念文档，鞍座载荷路径未直接连接 canonical 主结构，结构响应未运行 | `04_STOWAGE/B51_STOWAGE_LOAD_PATH.md`、`B51_CONTACT_PAD_AND_PRELOAD_TRADE.md`、`B51_HDRM_FUNCTIONAL_INTERFACE.md`、`B51_SADDLE_PRELIMINARY_STRUCTURAL_REPORT.md` |
| G5 | **HOLD** `HOLD_NOT_RUN` | 连续间隙（标称与非对称失效态）**未运行**，被 G2/G3/G4 阻塞；各项评价均为 UNKNOWN_NOT_EVALUATED | `05_CLEARANCE/B51_STATE_TRANSITION_GATE.json`、`05_CLEARANCE/B51_CONTINUOUS_CLEARANCE_CURVES.csv` |
| G6 | **HOLD** `HOLD_NOT_RUN` | 结构初析**未运行**：单位载荷、模态、长细比、局部屈曲、连接刚度证据均不可用 | `06_ANALYSIS/B51_INTERFACE_LOAD_CASE_REGISTER.yaml`、`B51_ADAPTER_PRELIMINARY_FEA.md`、`B51_STOW_SUPPORT_PRELIMINARY_FEA.md`、`B51_STRUCTURAL_HOLDS.md` |
| G7 | **HOLD** `HOLD_PARTIAL_DIGITAL_THREAD` | 数字线程部分：accepted URDF 质量被保持，但 CAD↔URDF 全拓扑验证未完成、visual/collision 交接未完成；native 集成、图纸、临时 BOM、Parasolid 交接不完整 | `03_ARTICULATION/B51_CAD_URDF_KINEMATIC_CONSISTENCY.json`、`B51_JOINT_MATE_REGISTER.csv`、`B51_RANDOM_POSE_VERIFICATION.csv`（登记于 `07_VERIFICATION/B51_GATE.json`） |

汇总出处：`08_DELIVERY/B51_DELIVERY_GAP_REGISTER.md`（该登记簿为 fail-closed：文件存在、native 6R 运行或渲染 STEP 均不产生接口/2P/结构/制造/发射/飞行授权）。

## 3. 发现的问题清单

按 `B51_CURRENT_STATUS.md` 如实转述（状态：FAIL/HOLD 均未关闭）：

1. **G2 仍为控制性失败**：H10 台账 28 行全部 OPEN，其中 8 行判为 `UNACCEPTABLE_COLLISION`。
2. **基准偏差 4.0 mm**：B5.1 纵梁基准（±105.65 mm，陈旧遗留基准）与 canonical 基准（±101.65 mm）不一致；G07/G08 双鞍座候选均距 canonical 主结构 3.0 mm，实际落在可拆板表面（0.0 mm），载荷路径未到达主结构。
3. **T005 未通过**：到达第一个随机位形后 mate 重建失败；T003 只读诊断仅记录状态（合法/非法/离轴判定均正确），文档重开虽恢复重建后 FK，但**仅为诊断结果、无工程采信**；无被接受的完整 6R 运行，2P 与 native 限位 mate 同样 HOLD。
4. **连续间隙与结构初析均未运行**（G5/G6 NOT RUN）。

H10 canonical 审计补充结论（`B51_CANONICAL_INTERFACE_BREP_AUDIT.json`，状态：诊断可行、几何需重设计）：

- canonical `native_STOWED.step` 73 实体、0 无效；bridge adapter 与 G07/G08 鞍座候选各 8 实体、0 无效——几何本身有效，问题在接口位置与装配关系；
- bridge adapter 与旧 `02_B601_Mount_and_Load_Path` 存在公共体积约 92235.7 mm³（`INTERSECTION_PRESENT`），G08 鞍座与旧 `04_ARM_STOW_SUPPORT` 存在公共体积约 9680.8 mm³；旧 occurrence 是**替换目标**而非新硬件的碰撞豁免权威；
- "零距离/零公共体积"**不构成**连接（栓接/胶接/合格装配）证明；
- 台账处置为追加式诊断、不覆盖原 ledger：`NO_ROWS_CLOSED`。

## 4. B5.1R1 返工线现状

B5.1R1 是父裁决 `B51_REVISE_INTERFACE_COLLISION` 之下的授权返工线。出处：`20_engineering/cad/B5_1R1_B601_interface_collision_and_articulation_rework_candidate/B51R1_CURRENT_STATUS.md`。

**Phase 0 已完成**（状态：`B51R1_PHASE0_CAUSALITY_AND_CONTRACT_BASELINE_COMPLETE_WITH_MEASUREMENT_HOLD`——基线合同与因果链完成，但带测量 HOLD：面级 occurrence 变换与接触面积的持久命名面记录未产出；Master Skeleton V2 仅简报、native part 未授权）。关键结论：

- 父 Gate 哈希 PASS（SHA-256 精确不变）、21/21 锁定源哈希匹配 —— 返工未污染基线；
- **4 mm 因果链（PASS_DIAGNOSTIC）**：陈旧遗留基准（stale legacy datum）+ 截面/层定义变化；**禁止**把所有几何整体平移 4 mm；
- **3 mm 因果链（PASS_DIAGNOSTIC）**：可拆板层（removable-panel layer）、无连接采信；**禁止**把 3 mm 板层当作垫片（shim）指令；禁止把零距离/零公共体积当作连接；
- **H10 继承：`28/28 OPEN`、`0/28 CLOSED`**（PASS_CONTRACT_ONLY）；共同的 H10 根因不关闭任何单独行；
- **adapter A/B/C 方案未决选（NO_DOWNSELECT）**：39 条准则行、加权评分全部空白；
- accepted 拓扑 `6R + 1 fixed + 2P` 已记录（PASS_TRACEABILITY）；未来 native 关节运动必须驱动 9 个命名关节（含两个独立 P 关节），而非坐标绝对 link 变换；文档重开不能替代可重置的文档内序列；
- T005-A/B/C、收拢约束均为 CONTRACT_ONLY（未做验收运行、无数值载荷/反力分配采信）。

**Phase 1 启动包已就位**：`B51R1_PHASE1_START_PACKAGE/`（含 `B51R1_PHASE1_AUTHORIZATION.yaml`、执行提示与 README）。

**Next Gate（下一授权门）**：`COMP-PROT-03-A4-B5.1R1-PHASE1-MASTER-SKELETON-V2-AND-NATIVE-REWORK-AUTHORIZATION`。在该 Gate 通过前，只允许做 Phase 0 级合同/因果链工作；骨架 V2、adapter A/B/C 可比几何、完整 native 6R+1 fixed+2P 关节、H10 逐行 exact-BREP 闭环、T005-A/B/C、G4 几何冻结、连续间隙与结构趋势分析均须在该授权之后按序进行。

## 5. 对新人的含义

可以信任（PASS / 已锁定）：

- **G0 基线**：canonical V2.2/B5.0 输入锁定、56/56 native 引用封存与源哈希——基线无污染，可作为一切比对的基准；
- **accepted URDF**：`20_engineering/cad/spacecraft_layout/arm_b601_v1/arm_b601_v1.urdf`，质量 `4.6955559493429862 kg`、拓扑 `6R + 1 fixed + 2P`，是**唯一动力学质量权威**（CAD 质量覆盖未授权，`cad_mass_override_authorized=false`）；
- B5.1R1 Phase 0 的因果链结论（4 mm / 3 mm 成因）与工程处置禁令——这是后续返工的合同基线。

不能信任（FAIL / HOLD，禁止使用其作为设计依据）：

- **接口几何**：B5.1 的 bridge adapter、G07/G08 鞍座候选均为 HOLD 级工程候选，基准错 4.0 mm、未坐到主结构，28 行 H10 全开——**严禁当作"已完成设计"引用或投产**；
- **运动链证据**：B5.1 内无被接受的完整 6R 运行，2P 未实现、native 限位 mate 缺失；T003 诊断结果无工程采信——任何"B5.1 CAD 内可动"的说法都不成立；
- **收拢机构**：G4 的 HDRM/物理收拢与释放接口仅有概念文档，载荷路径与结构响应均未闭合；G5 连续间隙、G6 结构初析未运行——不得据此作任何间隙/强度/发射结论；
- 任何仿真/诊断结果**不得称为"飞行验证"**；claim level 上限为 `ENGINEERING_DEFINITION_NOT_MANUFACTURING_RELEASE`。

---

*真值来源：`B51_GATE.json`、`B51_CURRENT_STATUS.md`、`B51_DELIVERY_GAP_REGISTER.md`、`B51_CANONICAL_INTERFACE_BREP_AUDIT.json`、`B51_H10_CANONICAL_REDESIGN_ACTIONS.md`、`B51R1_CURRENT_STATUS.md`（路径见正文）。若本文与上述机器裁决文件冲突，以机器裁决文件为准。*
