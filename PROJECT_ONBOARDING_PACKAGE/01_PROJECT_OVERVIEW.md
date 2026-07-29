# 01 项目总览（PROJECT OVERVIEW）

> 所属包：`PROJECT_ONBOARDING_PACKAGE/`（新研究人员入驻文档包，第 01 号）
> 编写日期：2026-07-29
> 路径约定：文中所有相对路径以项目根目录 `F:\China Graduate Future Flight Vehicle Innovation Competition\`（下称 `<ROOT>`）为基准。

**阅读须知（证据纪律，先读这三条）**

> - 科学结论只认机器裁决 JSON（各模块 `results/*gate*.json`）；**测试 PASS ≠ Gate PASS**；README、展示页与本文均不得升级裁决。
> - 状态标签约定：`PASS`（机器 Gate 通过，仅在注明限定范围内成立）/ `HOLD`（挂起待条件）/ `FAIL`（机器裁决未通过）/ `REPEAT`（有效负结果）/ `PLANNED`（仅有规划，未实现）。
> - 候选设计 ≠ 已完成设计；仿真结果 ≠ 飞行验证；FAIL / HOLD 记录必须保留并明示，不得删除或淡化。

---

## 1. 项目背景

本项目（Space Embodied Robot，自由漂浮空间服务航天器具身智能机械臂系统）面向**中国研究生未来飞行器创新大赛（第十二届）**，提交硬截止 **2026-09-01**。系统对象：**12U CubeSat 服务星 + reBot B601 六自由度机械臂**；核心任务：**自主捕获翻滚非合作目标（150 kg 碎片 / 22 kg 目标星）**；研究主线：**"面向抓取后可稳定性的预见式具身抓取"**。

### 1.1 为什么需要自由漂浮空间机器人

在轨服务（碎片清除、故障目标星捕获与服务）要求航天器在**无对接配合**的前提下接近并抓取目标。目标具有两个决定性强约束：

- **非合作**：无配合对接接口、无配合标志器，抓取点与抓取时机只能由服务星自主判断；
- **翻滚**：目标带有残余角速度，接触瞬间服务星-目标构成新的自由漂浮组合体。

服务星本身处于自由漂浮状态：机械臂运动会反作用扰动基座姿态（sim_05 实测峰值 19.20°，见 §4），"臂动座不稳"是构型固有属性，不是控制器的瑕疵。

### 1.2 捕获后组合体角动量问题（核心物理难点）

两条已冻结的机器裁决证据定义了本项目的真问题：

- **sim_06（矢量式捕获冲量）**：以 3°/s 翻滚的碎片被捕获后，组合体仍残留 **3.06°/s** —— **捕获 ≠ 消旋**；
- **sim_08（执行器预算）**：150 kg 碎片消旋需推力器；组合体角动量 **|H_c| = 3.65 N·m·s = 12× 轮组容量** —— 单靠反作用轮组无法吸收。

含义：捕获策略必须在**接触之前**预见"抓住之后稳不稳"，而不是先抓住再抢救。这就是"预见式具身抓取"的物理动机。

### 1.3 具身智能需求（感知-决策-动力学耦合）

捕获可行性由动力学约束（角动量账本、接触带宽、柔性耦合、执行器容量）决定，而非单纯几何可达。因此 Agent 不能只生成轨迹，必须把任务规划建立在世界模型的可裁决证据之上：每一次"能不能抓、怎么抓、抓完稳不稳"的回答，都要落到具体的仿真 Gate 与安全核裁决上（见 §3 研究链）。

---

## 2. 系统组成

```
Space Embodied Robot 系统层次（自底向上）
│
├── L-1  12U CubeSat 服务航天器平台
│        状态：设计迭代中（V2.0 CAD 尚未授权；CAD 资产非制造放行/质量实测）
│        几何/质量 SSOT：20_engineering/config/geometry/ 、
│              20_engineering/stage1_spacecraft_layout/04_mass_inertia_budget/
│        设计入口：10_research/knowledge_base/spacecraft_mechanical_design/README.md
│
├── L-2  reBot B601 六自由度机械臂
│        状态：B5.1 裁决 B51_REVISE_INTERFACE_COLLISION → 授权返工线 B5.1R1 进行中
│        accepted URDF（唯一动力学质量权威）：
│              20_engineering/cad/spacecraft_layout/arm_b601_v1/arm_b601_v1.urdf
│              质量 4.6955559493429862 kg，拓扑 6R + 1 fixed + 2P
│
├── L-3  视觉/感知系统
│        状态：PLANNED（SPEED/SPEED+ 位姿估计评估数据已登记，
│              NOT_DOWNLOADED_BY_POLICY；感知链路尚未实现）
│        登记处：10_research/00_project_architecture/system_architecture.md（资产登记表）
│
├── L-4  动力学与机器裁决工具链（sim_05 / sim_10 / sim_11 / sim_12 + SAFE-00）
│        状态：FROZEN（各模块自带 src/results/tests/docs 与 Gate JSON）
│        路径：30_simulation/（sim_01–sim_12 及控制/安全胶囊均在此域）
│
└── L-5  具身智能 Agent（六层架构中的 L4 候选生成层）
         状态：PLANNED（允许：任务解释、候选技能、工具调用计划、失败恢复建议；
               禁止：直接输出关节力矩、推进器命令或安全授权）
         入口：.codex/agents/space-embodied-intelligence-research-agent.md
         架构定义：10_research/00_project_architecture/system_architecture.md（L4 节）
```

### L-2 机械臂的设计 Gate 现状（新入机械/结构方向成员必读）

B5.1 最终裁决为 **`B51_REVISE_INTERFACE_COLLISION`**，各子门状态：

| 子门 | 裁决 |
|---|---|
| G0 | `PASS` |
| G1 | `HOLD_HUMAN_DECISION_REQUIRED` |
| G2 | `FAIL_GEOMETRY_REDESIGN_REQUIRED`（28 项 H10 接口记录全开、8 项 `UNACCEPTABLE_COLLISION`） |
| G3 | `HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LIMIT_MATES_MISSING` |
| G4 | `HOLD_PHYSICAL_RESTRAINT_AND_RELEASE_INTERFACE` |
| G5 / G6 | `HOLD_NOT_RUN` |
| G7 | `HOLD_PARTIAL_DIGITAL_THREAD` |

**B5.1 未授权任何 `COMPLETE` / `FLIGHT_READY` / `MANUFACTURING_READY` 声明。** 其授权返工线 **B5.1R1**：Phase 0 已完成（基线合同与因果链，带测量 HOLD）；Phase 1 启动包见 `<ROOT>\B51R1_PHASE1_START_PACKAGE\`。

---

## 3. 当前研究路线

**本项目不是单纯机械臂设计。** 机械臂（L-2）只是执行末端；研究对象是从感知到组合体稳定的完整任务链，每一环都有对应的机器裁决证据：

```
目标识别 ──► 任务规划 ──► 动力学可行性判断 ──► 机械臂运动 ──► 接触捕获 ──► 组合体稳定
(PLANNED)   (L0 求值)    sim_10 可行域          (L2 控制)    sim_11 接触带宽  SAFE-00 / CTRL-02
                         sim_12 策略证明集
```

各环节现状：

1. **目标识别** —— `PLANNED`：感知/位姿估计链路未实现（见 §2 L-3）。
2. **任务规划** —— 六层冻结架构中的 L0 任务求值层（架构裁决 `ARCHITECTURE_FROZEN_WITH_INTERFACE_AND_VALIDATION_BLOCKERS`，见 `10_research/00_project_architecture/system_architecture.md`）。
3. **动力学可行性判断** —— sim_10 任务可行域（`SIM10_GATES_PASS`）给出"能不能抓"的四门资源分区；sim_12 Phase1 策略证明集（`SIM12_PHASE1_GATES_PASS`）给出"怎么抓"的 binding-gate 判据（最优捕获策略是 binding gate 的函数：A→S1、C 过渡带→S3a、B/D→ABORT）。
4. **机械臂运动** —— 自由漂浮臂-基座耦合证据 sim_05（扰动峰值 19.20°）；末端控制器 CTRL-01 为真实 `REPEAT` 负结果（严格 6D 任务零空间收益不足，已收口存档）。
5. **接触捕获** —— sim_11 v1.1 接触带宽（`SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS`）：理想冲量 Δt=0 对模态能指标不适定，修复为等冲量半正弦有限接触窗（T_c = 20 ms 名义值 **PROVISIONAL**，待 B601 夹爪实测）。
6. **组合体稳定** —— SAFE-00 运行时安全门（47/47 PASS 但 `PENDING_REVIEW`、`next_stage_authorized=false`）与 CTRL-02 姿态分账（`PASS_WITH_PROVISIONAL_SCOPE`、`PENDING_REVIEW`）。

**竞赛科学主链**（与未授权的装配支路解耦）：sim_10 → sim_12 → SAFE，sim_11 与 CTRL-02 为侧证据输入。

**论文定案**：**Paper 1 = 柔性耦合捕获任务可行域**（约束依赖的策略选择 + 任务可行域 + 接触带宽），现行架构见 `10_research/paper1_architecture.md`。

---

## 4. 已验证核心证据速览

以下数值与裁决字符串引自 `<ROOT>\CLAUDE.md` 及各模块 Gate JSON，引用时**不得改数字、不得省略限定语**。

- **sim_05**（B601 6R 自由漂浮臂-基座耦合）：臂致基座姿态扰动峰值 **19.20°**，动量守恒 **7.3e-17**。状态：`FROZEN / VERIFIED`——仅作数值锚点（被 sim_11 G3b 与 sim_10 X1 精确退化复核）。
- **sim_06**（矢量式捕获冲量）：碎片 @3°/s 捕获后组合体 **3.06°/s**（捕获≠消旋）。状态：`FROZEN / VERIFIED`——数值锚点。
- **sim_07**（ANCF 柔性帆板）：点捕获激振 vs 刚性锁定 **≈92×**，振铃 37–75 s。状态：`FROZEN / LIMITED`——组件级证据，帆板模态参数为占位，真实参数下结论可能翻转（头号论文风险，外部参数卡待批）。
- **sim_08**（执行器预算）：150 kg 碎片消旋需推力器（**|H_c| = 3.65 N·m·s = 12× 轮组容量**）。状态：`FROZEN / LIMITED`——组件级、参数含占位。
- **sim_10**（任务可行域，2026-07-18）：9000 点四门 fail-closed 扫描，裁决 **`SIM10_GATES_PASS`**。限定：冻结刚体/资源假设下成立，FLEX=UNKNOWN 未入判据；锚点精确落回——碎片 (μ=6.25) ω⁺=3.0633°/s→`INFEASIBLE_RATE`，卫星 (μ=0.917) 1.3872°/s→`WHEELS_ONLY`。
- **sim_11 v1.1**（全耦合动力学 + 接触带宽，2026-07-18）：裁决 **`SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS`**（七子项全过）。限定：**PROVISIONAL 参数**——T_c = 20 ms 名义值待 B601 夹爪实测（5–100 ms 已扫掠），帆板模态参数为占位；窗内组合动量守恒 2.7e-14。
- **sim_12 Phase1**（策略证明集，2026-07-18）：16 例，裁决 **`SIM12_PHASE1_GATES_PASS`**（GS1 守恒 3.85e-16）。限定：仅 Phase 1，FLEX 未入判据。
- **SAFE-00**（运行时安全门）：**47/47 PASS**，但 `review_status=PENDING_REVIEW` 且 **`next_stage_authorized=false`**。限定：冻结合同/案例下 UNKNOWN 永不 ALLOW、七绕过面全封；**PASS ≠ 获得执行授权**。
- **CTRL-02**（姿态分账）：`PASS_WITH_PROVISIONAL_SCOPE`，`review_status=PENDING_REVIEW`。限定：7/16 仅在 R5 PROVISIONAL 执行器及时窗模型下 `STABILIZED_WITHIN_WINDOW`；L0 硬件有效稳定性 `NOT_EVALUATED_NO_ACTUATOR_DYNAMICS`。
- **Wave1**（控制闭环集成，2026-07-20）：机器裁决 **`WAVE1_REPEAT`**——有效负结果，已按方案 B 文档化收口存档，verdict 不变。限定：CTRL-01 相关结论引用须带"**冻结增益与预注册轨迹下**"限定语；W1-R12/R13 登记为硬件触发重跑。

---

## 5. 阅读路径

新成员按以下顺序继续入驻阅读：

1. 本包 **02 号文件**（同目录 `PROJECT_ONBOARDING_PACKAGE\`，下一号文档）；
2. 本包 **03 号文件**；
3. 本包 **04 号文件**。

读完本包后，回到真值源头自行核对（优先级从高到低）：

- 各模块机器裁决 JSON：`30_simulation/<模块>/results/*gate*.json`（科学结论唯一权威）；
- `<ROOT>\CLAUDE.md`（项目约束、已验证核心证据、协作约定）；
- `10_research/research_state_v4.md`（现行研究状态指针）→ `01_project/competition/项目现状总览_20260720.md`（面向汇报的全貌）；
- `10_research/00_project_architecture/system_architecture.md`（六层架构冻结与允许/禁止主张清单）；
- `<ROOT>\PROJECT_MAP.md`（目录导航与资产所有权，不替代 Gate）。

---

_本文只重组并引用已冻结的真值，不产生新仿真或新科研结论；若本文与任何 Gate JSON 冲突，以 Gate JSON 为准。_
