# 06 新成员任务分配（TEAM TASK ASSIGNMENT）

> 适用对象：新加入的机械 / 航天 / 机器人方向研究人员。
> 项目：Space Embodied Robot 自由漂浮空间服务航天器具身智能机械臂系统 —— 12U CubeSat 服务星 + reBot B601 六自由度机械臂，核心任务为自主捕获翻滚非合作目标（150 kg 碎片 / 22 kg 目标星），主线"面向抓取后可稳定性的预见式具身抓取"。中国研究生未来飞行器创新大赛（第十二届），**提交硬截止 2026-09-01**。
> 本文档只做任务分配与路径导航，不新增、不升级任何科学结论。科学结论只认各模块机器裁决 JSON（`*gate*.json` / `*_gate_check.json`）；**测试 PASS ≠ Gate PASS**；README、展示页、知识库不得升级裁决。文中每个关键结论均标注状态：**PASS / HOLD / FAIL / PLANNED**。

## 0. 全员入职三件事

1. 读 `CLAUDE.md`（项目约束、已验证核心证据、协作者待办）→ `PROJECT_MAP.md`（目录所有权）→ `10_research/knowledge_base/README.md`（证据导航与真值优先级）。
2. 接受一条纪律：候选设计（candidate 目录内资产）不是"已完成设计"；仿真结果不是"飞行验证"；FAIL / HOLD 记录必须保留并在汇报中明示。
3. 认领一个主角色。跨角色协作通过冻结接口与证据包完成，不通过多人同时修改同一基线完成（见第 5 节"跨角色接口"）。

---

## 1. 角色 A：机械结构设计

**负责**：Adapter（机械臂安装适配结构）重构、Stow restraint（收拢约束）、B601 CAD。
**技能要求**：SolidWorks、结构设计。

### 入口路径

`20_engineering/cad/B5_1R1_B601_interface_collision_and_articulation_rework_candidate/`，重点三个子目录：

- `01_DATUM/` —— 基准因果链审计与 Master Skeleton V2 CAD 简报；
- `05_TRADE/` —— adapter A/B/C 架构权衡矩阵与评分规则；
- `04_STOWAGE/` —— 收拢约束合同、DOF 矩阵与未知量登记册。

### 当前状态背景（必须知道）

- 母裁决 B5.1：**`B51_REVISE_INTERFACE_COLLISION`** —— G0 **PASS**；G1 `HOLD_HUMAN_DECISION_REQUIRED`（**HOLD**）；G2 `FAIL_GEOMETRY_REDESIGN_REQUIRED`（**FAIL**：28 项 H10 接口记录全开、其中 8 项 `UNACCEPTABLE_COLLISION`，longeron 基准偏差 4.0 mm、saddle-to-primary 间隙 3.0 mm）；G3 `HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LIMIT_MATES_MISSING`（**HOLD**）；G4 `HOLD_PHYSICAL_RESTRAINT_AND_RELEASE_INTERFACE`（**HOLD**）；G5 / G6 `HOLD_NOT_RUN`（**HOLD**）；G7 `HOLD_PARTIAL_DIGITAL_THREAD`（**HOLD**）。未授权任何 COMPLETE / FLIGHT_READY / MANUFACTURING_READY 声明（`claim_limits`: NOT_COMPLETE / NOT_FLIGHT_READY / NOT_MANUFACTURING_READY / NO_LAUNCH_QUALIFICATION）。
- B5.1R1 是 B5.1 裁决后的**授权返工线**：Phase 0 已完成（基线合同与 4.0 mm / 3.0 mm 因果链，裁决 `B51R1_PHASE0_CAUSALITY_AND_CONTRACT_BASELINE_COMPLETE_WITH_MEASUREMENT_HOLD`，**PASS 但带面级测量 HOLD**）；Phase 1 启动包在 `B51R1_PHASE1_START_PACKAGE/`，仅授权 Master Skeleton V2、原生运动装配与接口返工；H9 未自动裁决，制造 / 飞行 / 结构资格未授权（**PLANNED**）。

### 上手任务示例

1. **Master Skeleton V2 简报阅读**（`01_DATUM/B51R1_MASTER_SKELETON_V2_CAD_BRIEF.md`）：状态 `BRIEF_ONLY` —— 简报已建立，native CAD 尚未授权创建（`NATIVE_CAD_AUTHORING_NOT_AUTHORIZED`，**HOLD**）。读懂四个命名权威（task face、dynamics mount、display mount、25° clocking）为何必须保持独立。
2. **adapter A/B/C 权衡矩阵**（`05_TRADE/B51R1_ADAPTER_ARCHITECTURE_TRADE.csv` + `B51R1_ADAPTER_ARCHITECTURE_TRADE_RULES.md`）：39 条准则，当前 `weighted_score` 全部空白、`score_authority=DISABLED`、裁决 `NO_DOWNSELECT`（**HOLD**）。A 方案证据等级 `E2_VALID_STEP_CANDIDATE`，B / C 为 `E1_CONCEPT_ONLY`；四条强制否决准则（H10 28 行闭环、主结构 6DOF 载荷路径、D100 通道保持、canonical 结构修改授权）均未满足前禁止排序。
3. **Stow restraint 合同**（`04_STOWAGE/` 三件套）：状态 `CONTRACT_ONLY`，无任何数值载荷或反力分摊额度（**HOLD**）。

### 第一周建议

- 通读：返工目录 `README.md` 与 `B51R1_CURRENT_STATUS.md`（含工程处置红线：不得整体平移 4 mm；不得把 3 mm 面板层当垫片指令；零距离 / 零共体积不得计为连接）；`B51R1_PHASE1_START_PACKAGE/README.md` 与 `B51R1_PHASE1_AUTHORIZATION.yaml`。
- 机械侧没有"仿真复现命令"，对应动作是**只读核对**：确认 21/21 锁定源哈希可复查、母 Gate SHA-256 未被触碰；在测量 HOLD 解除与 Phase 1 授权落地前，不创建、不修改任何 STEP 或 SolidWorks 文件。

---

## 2. 角色 B：机器人仿真

**负责**：URDF、Isaac Sim、MuJoCo。
**技能要求**：ROS2、Python。

### 入口路径

- `20_engineering/cad/spacecraft_layout/arm_b601_v1/` —— accepted URDF 与夹爪网格；
- `30_simulation/` —— 全部仿真胶囊（sim_01～sim_12、e15 / e16、asm_00、safety_00、control_01 / 02）。

### 当前状态背景（必须知道）

- accepted URDF：`20_engineering/cad/spacecraft_layout/arm_b601_v1/arm_b601_v1.urdf`，总动力学质量 **4.6955559493429862 kg**（参数卡 `20_engineering/config/geometry/arm_b601_v1.yaml` 记 4.6956），拓扑 **6R + 1 fixed + 2P**，是项目**唯一动力学质量权威**（**PASS / accepted**）。它是 hybrid URDF：运动学 / 网格 / 夹爪来自 `reBot_B601_DM_with_gripper.urdf`，惯量集（base + link1..6）来自 `reBot-DevArm_fixend.urdf`（带夹爪文件的连杆质量约为真实一半，不可用）。
- `meshes_b601_gripper/`（10 个 STL，约 27 MB）处于 UNTRACKED 状态；动力学（如 sim_05）只需要 URDF 惯量，不需要网格。
- 数字线程整体未闭合：B5.1 G7 为 `HOLD_PARTIAL_DIGITAL_THREAD`（**HOLD**）。

### 上手任务示例

- **数字线程 CAD→URDF→MJCF→USD 的 URDF→MJCF 段**（**PLANNED**）：从 accepted URDF 单向派生 MJCF，建立 link / joint / limit / frame 映射与自动对拍。**URDF 为唯一动力学权威，只能向下游投影，不得反向修改**；任何从 MJCF / USD 侧发现的质量或惯量疑问，回到 URDF 与 `arm_b601_v1.yaml` 核实，而不是改 URDF。

### 第一周建议

- 通读：`arm_b601_v1/README.md`、`20_engineering/config/geometry/arm_b601_v1.yaml`（证据链、mount 变换、任务模式分类）；`10_research/space_embodied_robotics/comp_prot_03_a3_g0_digital_body_method/`（数字身体方法，DBM-7 投影规则：任何消费者不得反向成为真值源）。
- 跑通复现命令：`python 30_simulation/sim_05_free_floating_arm/tests/run_all.py`（22 项回归，含 `test_urdf_structure.py`、`test_mass_rollup.py`，直接消费 accepted URDF；基线 22/22 **PASS**）。

---

## 3. 角色 C：动力学研究

**负责**：sim_10（任务可行域）、sim_12（策略可行性）、SAFE-00（运行时安全门）。
**技能要求**：MATLAB、Python。

### 入口路径

`30_simulation/sim_10_mission_feasibility/`、`30_simulation/sim_11_coupled_dynamics/`、`30_simulation/sim_12_strategy_feasibility/`、`30_simulation/safety_00_runtime_gate/`。

### 当前 Gate 状态（引用时不得升级）

| 模块 | 机器裁决 | 状态 |
|---|---|---|
| sim_10 | `SIM10_GATES_PASS`（9000 点四门 fail-closed，tests 6/6） | **PASS**（刚体边界，FLEX=UNKNOWN 不入判据） |
| sim_11 | `SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS`（七子项全过，帆板模态参数与 T_c 为占位） | **PASS_WITH_PROVISIONAL_PARAMS**（占位未转正） |
| sim_12 | `SIM12_PHASE1_GATES_PASS`（16 例策略证明集） | **PASS** |
| SAFE-00 | Gate PASS（47/47），但 `review_status=PENDING_REVIEW`、`next_stage_authorized=false` | **PASS 带 PENDING_REVIEW**（UNKNOWN 永不 ALLOW） |

### 上手任务示例（来自 `CLAUDE.md` 协作者待办）

1. **帆板质量占位转正（论文最大硬伤，优先级最高）**：帆板质量 0.348 kg 为 SSOT 占位，真实面密度 2–5 kg/m²，差 5–10 倍；真实参数下"A1 柔性反馈可忽略"的结论可能翻转（**HOLD**，待外部输入 + 预注册重跑）。
2. **夹爪闭合时间实测替换**：硬件组实测 B601 夹爪闭合时间 → 替换 `scene_A2_capture.yaml` 的 `contact.T_c_ms_nominal`（现 20 ms 占位，PROVISIONAL，5–100 ms 已扫掠）→ 重跑 sim_11 带宽口径 Gate（**HOLD**，待硬件实测）。
3. **一般仿真数值案例替换**：杨恒提供数值案例设置后 → 替换 `20_engineering/config/coupled_scene/coupled_model_v0.yaml` 占位字段 → 重跑 sim_11 全部场景与 Gate（**HOLD**，待外部输入）。

### 第一周建议

- 通读：四个模块的 README / 中文报告（sim_10 报告含两项科学发现与偏差声明；sim_11 报告 §3.4 接触带宽修复与 §7 复现命令；sim_12 `docs/strategy_comparison_report.md` 的 binding-gate 分析；SAFE-00 README 的 HMAC 与 ABORT 语义）。
- 跑通复现命令：
  - `python 30_simulation/sim_10_mission_feasibility/tests/run_all.py`（6 项回归）；
  - `python 30_simulation/sim_12_strategy_feasibility/src/strategy_eval.py`（16 例策略评估）；
  - `python 30_simulation/safety_00_runtime_gate/tests/run_all.py` + `python 30_simulation/safety_00_runtime_gate/src/run_gates.py` + `python 30_simulation/safety_00_runtime_gate/src/run_diagnostics.py`；
  - 有余力再加 sim_11：`python 30_simulation/sim_11_coupled_dynamics/tests/run_all.py`（27 项）→ `python 30_simulation/sim_11_coupled_dynamics/src/run_gates.py --inline` → `python 30_simulation/sim_11_coupled_dynamics/src/run_gates.py --aggregate`。
- 红线：不得放宽阈值制造 PASS；不得把 20 ms 接触时间、帆板占位模态或执行器 CLASS 值写成实测；不得把局部通过写成飞行可行。

---

## 4. 角色 D：具身智能

**负责**：Vision、Dataset、Agent。
**技能要求**：Isaac、RL、VLA。

### 入口路径

- `10_research/vla/` —— VLA 泛化协议与工具合同草案；
- `10_research/space_embodied_robotics/` —— 研究路线、Physics-Gated Agent 规划、数字身体方法；
- `30_simulation/asm_00_interface_preflight/` —— 装配预检胶囊（授权前接口预检，不代表正式装配仿真已完成）。

### 诚实状态标注（不得夸大）

- Physics-Gated Agent **仅完成规划冻结**（`space_embodied_robotics/physics_gated_agent_plan.md`），状态 `PLANNED_NOT_AUTHORIZED`（**PLANNED**）。
- VLA 泛化协议 v0（`10_research/vla/vla_generalization_plan.md`）为 `PROTOCOL_DRAFT`：**未实现、未采数、未训练**（**PLANNED**）；渲染 / 域随机化管线 `NOT_STARTED`；Physics Tool 正式接口 **PLANNED**（`tool_contract_draft.yaml` 仅为草案）。视觉数据集同样未实现 / 未授权。
- asm_00 预检裁决：`ASM00_AG0_BLOCKED_BY_INTERFACE`（**HOLD / BLOCKED**；九判据成功评估器合同已冻结待 HAG-A 绑定）。
- 架构红线：VLA / Agent 任何输出不得直接或间接映射为力矩、关节速度或推进器指令；AprilTag 只能称"实验室合作标记替身"，不得作为无标记泛化证据；L4 决策限五词表（WAIT / REOBSERVE / CHANGE_CONFIG / ABORT / EXECUTE_UNDER_ASSUMPTIONS），且每个 EXECUTE 必须引用溯源三元组（gate_json_path + registry_sha256 + scenario_hash）。

### 上手任务示例

- 把 Agent 输出约束为结构化候选（candidate_action / required_evidence / physics_tools / expiration / fallback），并证明 `UNKNOWN` 不会被转换为 `ALLOW`（与 SAFE-00 的 fail-closed 语义对齐）（**PLANNED**）。
- 阅读并按组留出（group held-out）原则细化 Dataset 划分草案；评价真值只能来自冻结机器裁决（sim_10 扫描、sim_12 策略、sim_09 抓取评价器），不得自造 ground truth（**PLANNED**）。

### 第一周建议

- 通读：`10_research/vla/vla_generalization_plan.md`（§6 红线逐条）与 `tool_contract_draft.yaml`；`space_embodied_robotics/physics_gated_agent_plan.md`、`space_embodied_agent_v1_contract.md`、`research_roadmap.md`；`30_simulation/asm_00_interface_preflight/README.md` 及 `results/asm_00_gate_check.json`。
- 跑通复现命令：asm_00 胶囊按其 README 执行预检测试与 Gate 复现（命令以该胶囊 README 为准）；本周**没有任何训练类任务可跑**——数据集、渲染管线、Physics Tool 均未到位。

---

## 5. 跨角色接口

### 三条不可逾越的接口纪律

1. **动力学质量以 URDF 为准**：`20_engineering/cad/spacecraft_layout/arm_b601_v1/arm_b601_v1.urdf`（4.6955559493429862 kg，6R + 1 fixed + 2P）是唯一动力学质量权威。MJCF / USD / 场景模型只能由它单向派生；角色 B 不得反向修改，角色 C / D 不得从其他来源抄质量惯量。
2. **几何以 V2.2 canonical 冻结为准**：B5.1 返工及其授权返工线 B5.1R1 均不得修改 V2.0 / V2.1 / V2.2 canonical donor；未来接口几何只能从 named canonical primary faces 重建（B5.1R1 Phase 0 工程处置）。
3. **任何角色不得单方面改 Gate 输入**：阈值经冻结 registry SHA-256 绑定（禁止放宽）；参数卡、冻结证据、Gate JSON 的修改必须走授权流程；测试 PASS ≠ Gate PASS；任何文档不得把候选设计写成已完成、把仿真写成飞行验证、把 FAIL / HOLD 写成 PASS。

### 交付矩阵

| 提供方 | 接收方 | 交付物 | 状态锚点 |
|---|---|---|---|
| A 机械 | B 机器人 | 修正后 skeleton / STEP、坐标系、joint datum、表示标签 | B5.1R1 Phase 1 授权后（**PLANNED**） |
| B 机器人 | C 动力学 | URDF→MJCF 映射、惯量来源证明、场景 frame 合同 | URDF accepted（**PASS**）；MJCF 段（**PLANNED**） |
| C 动力学 | D 具身智能 | 可行域、binding gate、资源账本、Gate JSON 引用 | sim_10 / sim_12 **PASS**，sim_11 **PASS_WITH_PROVISIONAL_PARAMS** |
| D 具身智能 | C / SAFE-00 | 候选动作、适用域、有效期、溯源三元组、失败回退 | 协议草案（**PLANNED**） |
| C / SAFE-00 | A / B / D | `EXECUTE / MODIFY / ABORT / WAIT` 的范围化解释 | SAFE-00 **PASS 带 PENDING_REVIEW** |

### 冲突时的真值优先级（继承 `10_research/knowledge_base/README.md`）

机器 Gate JSON 与绑定哈希 > 冻结配置 / 接口 SSOT / 授权记录 > `state_truth_report.md` 与证据矩阵 > 文献 manifest > 显式标记 `LOCAL_ONLY_UNTRACKED` 的本地资产 > 叙述性报告、PPT、视频与历史记忆。
