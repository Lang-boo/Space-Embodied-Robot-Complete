# 项目时间线（PROJECT_TIMELINE）

- 项目：Space Embodied Robot —— 自由漂浮空间服务航天器具身智能机械臂系统（中国研究生未来飞行器创新大赛·第十二届）
- 对象：12U CubeSat 服务星 + reBot B601 六自由度机械臂；核心任务：自主捕获翻滚非合作目标（150 kg 碎片 / 22 kg 目标星）
- 提交硬截止：**2026-09-01**
- 本文件生成基准日：2026-07-29
- 适用读者：新入驻的机械 / 航天 / 机器人方向研究人员

> **引用纪律**：本文件所有裁决字符串与数值均直接引用仓库内机器裁决 JSON（`*gate*.json` / `*_gate_check.json`）、状态文件与 git 提交史，未做任何升级或推断。**测试 PASS ≠ Gate PASS**；候选（candidate）目录内资产一律为工程候选，不构成"已完成设计"；仿真结果不构成"飞行验证"。FAIL / HOLD 记录按原样保留并明示。日期一律来自文件内时间戳或 git 提交史；git 提交史目前覆盖至 2026-07-22，其后的机械 CAD 事件日期全部取自文件内时间戳。

---

## 1. 里程碑时间线

状态图例：`PASS` = 机器/人工验收通过（限声明范围）；`HOLD` = 挂起待决；`FAIL` = 未通过、记录保留；`PLANNED` = 仅规划，未授权实现。

| 日期 | 事件 | 裁决/状态 | 出处文件 |
|---|---|---|---|
| 2026-06-16 | stage 1 航天器布局库入库，工程资产起点 | 基线建立 | git 提交史 |
| 2026-07-09 | 坐标 / 质量惯量 / 接口 SSOT 冻结（S/B/M/T/D/C，T_SM）；CAD v0 参数化方块模型 ×5 + 对象级质量惯量预算；sim_01–sim_03 v0 仿真基线（自由漂移 / 目标翻滚 / 臂基座反作用）；sim_04 反应感知捕获走廊 | 基线建立 | git 提交史 |
| 2026-07-10 | 几何接口决策 v1 冻结（T_SM 回填、160×160 基线、质量分配）；Gate A：sim_06 捕获冲量求解器 + sim_08 消旋执行机构预算口径验证；sim_07 Phase 1 ANCF 平面梁基准 5/5 | Gate A PASS（口径验证，非任务结论） | git 提交史；`30_simulation/sim_06_capture_impulse/README_sim_06.md` |
| 2026-07-11 | 真实 B601 6R 臂定为主线（D-5 final），accepted URDF 确立（`20_engineering/cad/spacecraft_layout/arm_b601_v1/arm_b601_v1.urdf`，质量 4.6955559493429862 kg，拓扑 6R + 1 fixed + 2P，唯一动力学质量权威）；sim_05 真实臂重跑：臂致基座姿态扰动峰值 19.20°，动量守恒 7.3e-17；sim_07a 捕获激振 ANCF 帆板响应（点捕获 vs 刚性锁定 ≈92×） | 主线决策落定 | git 提交史；`CLAUDE.md` |
| 2026-07-12 | 研究重构：只读真值审计 + "预见式具身抓取"方向收敛（11 文件） | 方向收敛 | git 提交史 |
| 2026-07-13 | sim_09 抓取评估器：Gate E0（评估器合同 + 锚点 t1–t7）与 Gate E1（72 例薄切片，稳定裕度 +0.22，锚点 8/8） | E0 / E1 PASS | git 提交史 |
| 2026-07-14 | VIZ Stage 0–5（资产审计、静态图、六段回放视频、离线抓取浏览器）；E1.5 核心证据覆盖 | VIZ-Gate 0 accepted（6/6） | git 提交史 |
| 2026-07-15 | e15 ANCF 交叉求解认证（fail-closed）；e16 216 例同步捕获战役 | **e15 `REPEAT_ANCF_CERTIFICATION`**（交叉求解最大差 5.64% > 5% 门槛；全耦合新模型须重过该 Gate） | git 提交史；`30_simulation/e15_ancf_certification/results/gate_summary.json`；`CLAUDE.md` |
| 2026-07-16 | 杨恒（动力学建模合作者）提交《建议.docx》：构型与"机械臂如何嵌入动力学模型"核心问题 | 外部协作输入 | `CLAUDE.md`；`01_project/inbox/source_documents/建议.docx` |
| 2026-07-17 | 研究战略裁决（第二收敛点）：Paper 1 = 柔性耦合捕获任务可行域；路线 A（浮动基座树形多体）为主线、路线 B（NCF+ANCF）对标；sim_11 路线 A 落地（A1 臂展开 + A2 捕获冲量），v1.0 经对抗审查判 G4 FAIL 并冻结 | 战略定案；sim_11 v1.0 **G4 FAIL**（保留） | `01_project/competition/研究战略裁决_第二收敛点_20260717.md`；`CLAUDE.md`；git 提交史 |
| 2026-07-18 | sim_10 任务可行域（9000 点四门 fail-closed 扫描）；sim_11 v1.1 以"有物理依据的捕获带宽"路径解除 G4（等冲量半正弦有限接触窗，T_c=20 ms 名义值 **PROVISIONAL**）；sim_12 Phase 1 十六例策略证明集 | `SIM10_GATES_PASS`；`SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS`；`SIM12_PHASE1_GATES_PASS` | `CLAUDE.md`；git 提交史 |
| 2026-07-19 | Wave 1 控制三模块落地：SAFE-00 运行时安全门；CTRL-01 末端跟踪基线；CTRL-02 动量控制 | SAFE-00 PASS 47/47（`review_status=PENDING_REVIEW`，`next_stage_authorized=false`）；CTRL-02 `PASS_WITH_PROVISIONAL_SCOPE`；CTRL-01 三缺陷修复 + 七项真实负结果预注册保留 | git 提交史；`CLAUDE.md` |
| 2026-07-20 | Wave1 集成终裁；比赛交付链 Gate（17/17）；研究框架收敛：比赛脊柱冻结，On-Orbit Assembly Wave A 为唯一候选科学实施主线但 `PLANNED_NOT_AUTHORIZED`（HAG-A 前） | **`WAVE1_REPEAT`（原样入档，非 PASS）**；`COMPETITION_DEMO_READY` 17/17 | `CLAUDE.md`；git 提交史；`10_research/competition_convergence/competition_gate_check.json` |
| 2026-07-21 | 文献与开源资料索引 LIT-00 / LIT-01 | 文献基线 | git 提交史 |
| 2026-07-22 | REORG04：根目录收敛为八大业务域并重冻结路径 | 目录冻结（不升级科学结论） | git 提交史；`CLAUDE.md` |
| 2026-07-23 | 路线覆盖：近期唯一主动工作 = Paper 1 证据/查新收口；Physics-Gated Agent 仅完成**规划冻结**（状态信封合同、Physics Tool、SAFE 扩展、VLA 等均未实现/未授权） | 规划态冻结；不改写 2026-07-20 机器裁决 | `CLAUDE.md` |
| 2026-07-24 | V2.0 机械架构验收（A4-B2 任务书域）：机械架构 / 知识库验收 | 验收完成（非科学 Gate） | `10_research/space_embodied_robotics/comp_prot_03_a4_b2_v2_mechanical_architecture/v2_entry_gate.yaml`（reviewed_on 2026-07-24）；同目录 `verification_report.md` |
| 2026-07-25 | V2.1 / B4.1：60 个原生文件参考 CAD 构建完成 | **`B4_1_ACCEPTANCE_HOLD`**（6 PASS / 17 HOLD / 0 FAIL，`release_ready=false`；有参考 CAD，不是物理机构或工程图发布） | `20_engineering/cad/Space_Embodied_Robot_CAD_V2_1/evidence/B4_1_GATE_STATUS.yaml`（snapshot 2026-07-25T17:34Z） |
| 2026-07-27 | 用户裁决：VENDOR-CAD-03 封存为 B601 几何来源与工程 HOLD 记录，NATIVE-01 原生主线成立；V2.2_NATIVE Phase 1 构建；V2.2_NATIVE 108/108 冻结记录匹配（V2.2 原生冻结基线） | `NATIVE01_PHASE1_BUILT_PASS`（带明确 claim limits；不升级为整臂运动/制造发布） | `20_engineering/cad/Space_Embodied_Robot_CAD_V2_2_NATIVE/V22_NATIVE01_PHASE1_REPORT.md`；`20_engineering/design_review/SER_MECH_V3_0/MECH_ARCHITECTURE_RESET_01/CAD_BASELINE_DECISION.md` |
| 2026-07-27/28 | B5.0 两个有界里程碑：B601 固定 q0 原生参考（run `B50_NATIVE_20260727T2214Z`）+ 基座适配器参考包络（run `B50_BASE_REF_20260728T0029Z`） | **`PARTIAL_ACCEPTANCE_WITH_EXPLICIT_HOLDS`**（固定 q0 参考 PASS；G05/G08 HOLD；非整星机构完全验收） | `20_engineering/cad/B5_0_B601_space_manipulator_candidate/07_VERIFICATION/ACCEPTANCE_REPORT.md` |
| 2026-07-28 | B5.1 接口闭合 + 运动学预试最终裁决（输入锁 2026-07-28T10:35Z；状态文件 12:18Z） | **`B51_REVISE_INTERFACE_COLLISION`**：G0 PASS；G1 `HOLD_HUMAN_DECISION_REQUIRED`；G2 **`FAIL_GEOMETRY_REDESIGN_REQUIRED`**（28 项 H10 接口记录全开、8 项 `UNACCEPTABLE_COLLISION`）；G3 `HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LIMIT_MATES_MISSING`；G4 `HOLD_PHYSICAL_RESTRAINT_AND_RELEASE_INTERFACE`；G5/G6 `HOLD_NOT_RUN`；G7 `HOLD_PARTIAL_DIGITAL_THREAD`。未授权任何 COMPLETE / FLIGHT_READY / MANUFACTURING_READY 声明 | `20_engineering/cad/B5_1_B601_interface_closure_candidate/B51_CURRENT_STATUS.md` |
| 2026-07-28 | B5.1R1 Phase 0（B5.1 裁决后授权返工线）：父输入 21/21 锁定、基线合同与基准因果链、H10 继承台账、拓扑差距登记、收拢约束与适配器贸易合同 | `B51R1_PHASE0_CAUSALITY_AND_CONTRACT_BASELINE_COMPLETE_WITH_MEASUREMENT_HOLD`（0 个新 CAD/STEP；0/28 H10 闭合；T005-A/B/C 未运行；`phase1_authorized=false`） | `20_engineering/cad/B5_1R1_B601_interface_native_rework_candidate/00_BASELINE/GATES/B51R1_PHASE0_GATE.json`（2026-07-28T19:21Z） |
| 2026-07-29 | B5.1R1 Phase 1 启动包人工授权：仅授权 Master Skeleton V2、原生运动装配与接口返工；H9 未自动裁决，制造/飞行/结构资格未授权 | `AUTHORIZED_WITH_FAIL_CLOSED_CONDITIONS`（gate：`MASTER_SKELETON_V2_AND_NATIVE_REWORK_AUTHORIZATION`） | `B51R1_PHASE1_START_PACKAGE/B51R1_PHASE1_AUTHORIZATION.yaml`（authorization_date 2026-07-29） |

---

## 2. 三条主线演进

### 2.1 动力学仿真线：sim_05 → sim_10 → sim_11 → sim_12

- **sim_05 自由漂浮基座-臂耦合**（2026-07-11，PASS）：真实 B601 6R 臂接入后，臂致基座姿态扰动峰值 19.20°（旧值 13.13° 作废），动量守恒 7.3e-17。该数值是"中心体按刚体建模"决策的依据。
- **sim_10 任务可行域**（2026-07-18，`SIM10_GATES_PASS`）：9000 点四门 fail-closed 扫描给出捕获后可稳定化的任务可行域；碎片锚点 (μ=6.25) ω⁺=3.0633°/s → `INFEASIBLE_RATE`，卫星锚点 (μ=0.917) 1.3872°/s → `WHEELS_ONLY`。属刚体边界结论，`FLEX=UNKNOWN` 不入判据。
- **sim_11 刚柔耦合捕获**（2026-07-17 v1.0 G4 FAIL → 2026-07-18 v1.1 `SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS`）：v1.0 因理想冲量 Δt=0 对模态能指标不适定被冻结；v1.1 以等冲量半正弦有限接触窗（T_c=20 ms 名义值 **PROVISIONAL**，待 B601 夹爪实测替换）解除阻断，七子项全过。**帆板模态参数为占位**；帆板质量 0.348 kg 为 SSOT 占位（真实 2–5 kg/m²），"A1 柔性反馈可忽略"结论在真实参数下可能翻转，为当前头号风险（HOLD 于待办）。
- **sim_12 捕获策略可行域**（2026-07-18，`SIM12_PHASE1_GATES_PASS`）：16 例策略证明集，核心结论"最优捕获策略 = binding gate 的函数"（A→S1、C 过渡带→S3a 轮组预置省 13×、B/D→ABORT）；Gate0 账本经 Reviewer-2 独立复算修正后 REPEAT→PASS。
- 配套认证：**e15 ANCF 交叉求解认证 = `REPEAT_ANCF_CERTIFICATION`**（2026-07-15，5.64% > 5%）——任何全耦合新模型必须重过该 Gate，当前无人豁免。

### 2.2 机械 CAD 线：V2.0 → V2.2 冻结 → B5.0 → B5.1 REVISE → B5.1R1

- **V2.0 机械架构**（2026-07-24 验收）：建立机械系统职责与接口闭环的任务书域基线；后续裁决定性为"已冻结历史基线"，物理接口、质量惯量、载荷与资格限制保留（`V2_SYSTEM_MECHANICAL_CAD_COMPLETE_WITH_PHYSICAL_LIMITATIONS`）。
- **V2.1 / B4.1**（2026-07-25，`B4_1_ACCEPTANCE_HOLD`）：60 个原生文件参考 CAD，6 PASS / 17 HOLD，非发布态。
- **V2.2 → V2.2_NATIVE 冻结**（2026-07-27）：用户裁决封存供应商 VENDOR-CAD-03 路线，确立 NATIVE-01 原生主线；V2.2_NATIVE 108/108 冻结记录匹配，成为只读原生几何 source baseline（`READ_ONLY_NATIVE_SOURCE_BASELINE`）；V2.2 功能树降为 `REFERENCE_DONOR_ONLY`。
- **B5.0**（2026-07-27/28，`PARTIAL_ACCEPTANCE_WITH_EXPLICIT_HOLDS`）：B601 固定 q0 原生参考装配 + 基座适配器参考包络两个里程碑验收；G05/G08（自由度与收拢）HOLD。为当时最完整整臂几何，但未保留机构自由度。**注意：B5.0 是"部分验收 + 显式 HOLD"，不是整星机构完全验收。**
- **B5.1 接口闭合与运动学预试**（2026-07-28，**`B51_REVISE_INTERFACE_COLLISION`**）：G2 几何控制性失败——28 项 H10 接口记录全开、8 项 `UNACCEPTABLE_COLLISION`；基准偏差 4.0 mm（longeron datum）/ 3.0 mm（鞍座）；无 accepted 全 6R 运行，2P/原生限位 mates 缺失（G3 HOLD）；收拢约束物理接口未决（G4 HOLD）；连续间隙与结构初析未运行（G5/G6 `HOLD_NOT_RUN`）。
- **B5.1R1 授权返工线**（Phase 0：2026-07-28，合同/因果链完成但带测量 HOLD；Phase 1：2026-07-29 人工授权启动）：当前前沿。授权范围仅限 Master Skeleton V2、原生 6R+1fixed+2P 运动载体装配、原生限位与零位定义、接口返工、H10 28 行复验、T005-A/B/C 验证准备与执行。八项 fail-closed 触发条件冻结（冻结哈希变更、未解析外部引用、H9 静默假设、与 accepted URDF 轴/符号冲突等）。**Phase 1 期间 0 个新 CAD/STEP 已获验收；H10 0/28 闭合；父级 G2 仍 FAIL、G3/G4 仍 HOLD。**

### 2.3 智能 / 控制线：SAFE-00 → CTRL-01/02 → Wave1 REPEAT → Physics-Gated Agent 规划冻结

- **SAFE-00 运行时安全门**（2026-07-19）：47/47 检查通过，fail-closed 裁决（冻结合同/案例下 UNKNOWN 永不 ALLOW、七绕过面全封）；但 `review_status=PENDING_REVIEW`、`next_stage_authorized=false`——通过不等于放行。
- **CTRL-01 末端跟踪**（2026-07-19）：三缺陷修复闭环（能量账本 7.9e-2→5.63e-12、T3 碰撞合同伪影、C2_MATCH5 比较器），七项真实负结果预注册保留；引用须带"冻结增益与预注册轨迹下"限定。
- **CTRL-02 基座姿态分账**（2026-07-19，`PASS_WITH_PROVISIONAL_SCOPE`）：7/16 仅在 R5 PROVISIONAL 执行器与时窗模型下 `STABILIZED_WITHIN_WINDOW`；L0 硬件有效稳定性 `NOT_EVALUATED_NO_ACTUATOR_DYNAMICS`；W1-R12/R13 登记为硬件触发重跑。
- **Wave1 集成终裁**（2026-07-20，**`WAVE1_REPEAT`**）：integrator-R 唯一集成裁决，余项全部归类真实负结果，CP6 按方案 B 文档化负结果收口。**Wave1 不是 PASS，不得作为"控制闭环已验证"引用。**
- **Physics-Gated Agent**（2026-07-23 路线覆盖）：仅完成**规划冻结**（PLANNED）；状态信封正式合同、Physics Tool、SAFE 扩展、VLA、装配与新仿真均未实现 / 未授权。On-Orbit Assembly Wave A 为唯一候选科学实施主线，HAG-A 人工授权前 `PLANNED_NOT_AUTHORIZED`。

---

## 3. 当前位置与下一步

### 3.1 位置感（基准日 2026-07-29）

- 距 **2026-09-01 提交硬截止约 34 天**。
- 比赛交付链 `COMPETITION_DEMO_READY` 17/17 已于 2026-07-20 通过——演示交付链就绪，但科学主线与机械主线均有未闭合 HOLD/FAIL。
- 动力学仿真线：四个 sim Gate 全过（sim_10/11/12 + sim_05 基线），但带两类悬置：① sim_11 的 T_c=20 ms 为 PROVISIONAL 占位，待夹爪实测重跑带宽 Gate；② 帆板模态/质量占位参数可能翻转"A1 柔性反馈可忽略"结论（头号风险）；③ e15 认证为 REPEAT，新耦合模型须重认证。
- 机械 CAD 线：处于 B5.1R1 Phase 1 执行起点。父级 B5.1 的 G2=FAIL、G3/G4=HOLD、G5/G6=HOLD_NOT_RUN 全部未闭合；28 项 H10 记录 0/28 闭合；无 accepted 全 6R 原生运动装配。**机械主线是当前最大的工程阻塞面。**
- 智能/控制线：Wave1=REPEAT（负结果已文档化收口）；Physics-Gated Agent 仅规划冻结，下一步科学实施（On-Orbit Assembly Wave A）等待 HAG-A 人工授权。

### 3.2 下一 Gate（按线）

- **机械线（当前活跃）**：B5.1R1 Phase 1 已授权（`MASTER_SKELETON_V2_AND_NATIVE_REWORK_AUTHORIZATION`，2026-07-29）。Phase 1 执行后的机器关口依次为：H10 28/28 行复验闭合 → T005-A/B/C accepted 运行（解除 G3 HOLD）→ 父级 B5.1 G2/G4 重裁 → G5 连续间隙与 G6 结构初析准入。其间 H9 挂载分支与 25° 钟角仍需人工裁决（`HUMAN_DECISION_REQUIRED`）。
- **智能/控制线**：HAG-A 人工授权关口（On-Orbit Assembly Wave A 实施前提，当前 `PLANNED_NOT_AUTHORIZED`）。
- **仿真线（硬件触发）**：W1-R12/R13 硬件触发重跑；B601 夹爪闭合时间实测 → 替换 `scene_A2_capture.yaml` 的 `contact.T_c_ms_nominal` → 重跑 sim_11 带宽口径 Gate；杨恒数值案例到位后替换 `coupled_model_v0.yaml` 占位字段并重跑 sim_11 全场景。

### 3.3 给新入驻人员的三条硬提醒

1. 引用任何结论前先查对应目录的机器裁决 JSON；文档、展示页、README 一律不得升级裁决。
2. B5.1R1 返工期间，V2.2 冻结基线、accepted B601 URDF、供应商 STEP、B5.0/B5.1 证据均为只读真值，禁止修改或覆盖。
3. 任何 `COMPLETE` / `FLIGHT_READY` / `MANUFACTURING_READY` 表述当前均未授权，写作与汇报中禁用。

---

*本文件为 PROJECT_ONBOARDING_PACKAGE 组成部分，仅汇总既有裁决与日期，不产生新结论。若仓库内机器裁决 JSON 更新，以 JSON 为准并同步修订本文件。*
