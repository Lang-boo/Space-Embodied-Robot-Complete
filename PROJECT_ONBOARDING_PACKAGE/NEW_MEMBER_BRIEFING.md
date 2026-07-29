# 新成员简报（NEW_MEMBER_BRIEFING）——你的第一份阅读文件

> 所属包：`PROJECT_ONBOARDING_PACKAGE/`（新研究人员入驻文档包）
> 生成日期：2026-07-29
> 适用读者：新加入的机械 / 航天 / 机器人方向研究人员
> 定位：独立成文，不依赖其他文件也能看懂全局；15 分钟内可读完。读完后按 `README_NEW_MEMBER.md` 的阅读顺序继续。

---

## 1. 三段话电梯陈述

**我们在做什么。** 本项目（Space Embodied Robot，自由漂浮空间服务航天器具身智能机械臂系统）面向中国研究生未来飞行器创新大赛（第十二届），提交硬截止 **2026-09-01**。系统 = **12U CubeSat 服务星 + reBot B601 六自由度机械臂**；核心任务 = **自主捕获翻滚非合作目标（150 kg 碎片 / 22 kg 目标星）**。研究主线是"面向抓取后可稳定性的预见式具身抓取"：捕获策略必须在接触之前预见"抓住之后稳不稳"，而不是先抓住再抢救。

**为什么难。** 两条已冻结的机器裁决证据定义了真问题：其一，**捕获 ≠ 消旋**——sim_06 证明以 3°/s 翻滚的碎片被捕获后，组合体仍残留 **3.06°/s**；其二，sim_08 证明 150 kg 碎片消旋需推力器，组合体角动量 **|H_c| = 3.65 N·m·s = 12× 轮组容量**，单靠反作用轮组无法吸收。此外帆板是柔性的：sim_07 测得点捕获激振 vs 刚性锁定 **≈92×** 放大（组件级证据、参数含占位）；服务星本身自由漂浮，"臂动座不稳"是构型固有属性（sim_05 实测臂致基座姿态扰动峰值 19.20°）。

**你现在加入时项目在哪。** 动力学仿真线主 Gate 已过（sim_10 `SIM10_GATES_PASS`、sim_12 `SIM12_PHASE1_GATES_PASS`、sim_11 `SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS`，均带限定语）；**机械主线处于返工期**：B5.1 最终裁决 `B51_REVISE_INTERFACE_COLLISION`（G2 控制性 FAIL：28 项 H10 接口记录全开、8 项 `UNACCEPTABLE_COLLISION`），授权返工线 B5.1R1 Phase 0 已完成、Phase 1 已于 2026-07-29 获人工授权启动。视觉/感知与具身智能 Agent 均为 PLANNED（未实现）。

---

## 2. 极简系统链

```
12U CubeSat 服务星（设计迭代中，六态构型全部 HOLD）
        │  安装/承载（接口未闭合，B5.1 REVISE）
        ▼
reBot B601 六自由度机械臂（accepted URDF 唯一动力学权威；B5.1R1 返工中）
        │
        ▼
视觉/感知（PLANNED：位姿估计链路未实现）
        │
        ▼
动力学工具链（sim_10 → sim_12 PASS；sim_11 侧证据 PASS 带 PROVISIONAL 参数）
        │
        ▼
SAFE-00 运行时安全门（47/47 PASS，但 PENDING_REVIEW、未授权下一阶段）
        │
        ▼
具身智能 Agent（PLANNED：仅规划冻结，未实现）
```

---

## 3. 五个必须知道的事实

1. **accepted URDF `4.6955559493429862 kg` 是唯一动力学权威。** 文件：`20_engineering/cad/spacecraft_layout/arm_b601_v1/arm_b601_v1.urdf`，拓扑 `6R + 1 fixed + 2P`。任何视觉/原生 CAD 质量不得替代它（`cad_mass_override_authorized: false`）；下游模型只能由它单向派生。
2. **B5.1 裁决 `B51_REVISE_INTERFACE_COLLISION`，无任何 COMPLETE / FLIGHT_READY / MANUFACTURING_READY。** 子门：G0 `PASS`；G1/G3/G4/G7 `HOLD`；G2 `FAIL_GEOMETRY_REDESIGN_REQUIRED`（28 项 H10 接口记录全开、8 项 `UNACCEPTABLE_COLLISION`）；G5/G6 `HOLD_NOT_RUN`。父裁决至今未撤销，B5.1R1 是其下的授权返工线，不是推翻裁决。
3. **SAFE-00 47/47 PASS 但 `PENDING_REVIEW` 且 `next_stage_authorized=false`。** 通过 ≠ 获得执行授权；冻结合同/案例下 UNKNOWN 永不 ALLOW。引用 SAFE-00 时必须带这两个限定字段。
4. **仿真 PASS 都带限定语，最要害的是 PROVISIONAL 参数。** sim_11 的帆板质量 **0.348 kg 为 SSOT 占位**（真实面密度 2–5 kg/m²，真实参数下"A1 柔性反馈可忽略"结论可能翻转，头号论文风险）；接触时间 **T_c = 20 ms** 为名义值 PROVISIONAL，待 B601 夹爪实测（5–100 ms 已扫掠）。占位参数转正前，相关 PASS 只在冻结参数卡下成立。
5. **具身智能 Agent 仅规划冻结，未实现。** Physics-Gated Agent 状态 `PLANNED_NOT_AUTHORIZED`；VLA 协议为草案，未实现、未采数、未训练；视觉数据集未授权。任何"智能已上线"的说法都不成立。

---

## 4. 你第一周要做的三件事

1. **读 `07_ENGINEERING_RULES.md` 全文**：六条绝对禁止 + 真值等级制度 + B5.1R1 工程处置细则。这是在本项目工作的先决条件，违反任何一条的直接后果是你的全部下游结论作废。
2. **按 `06_TEAM_TASK_ASSIGNMENT.md` 认领一个主角色**：A 机械结构设计 / B 机器人仿真 / C 动力学研究 / D 具身智能。跨角色协作通过冻结接口与证据包完成，不通过多人同时改同一基线完成。
3. **跑通一条你角色相关的复现命令**（命令清单在 06 号文件各角色"第一周建议"节）：B 角色跑 `python 30_simulation/sim_05_free_floating_arm/tests/run_all.py`（22 项回归，基线 22/22 PASS）；C 角色跑 sim_10 / sim_12 / SAFE-00 的回归与 Gate 复现命令；A 角色做只读核对（21/21 锁定源哈希、母 Gate SHA-256 未被触碰），测量 HOLD 解除前不创建任何 CAD 文件；D 角色按 asm_00 胶囊 README 复现预检（本周没有任何训练类任务可跑）。

---

## 5. 绝对不能做的三件事（摘自 07 号文件六条禁令中最要害的三条）

1. **禁止修改 accepted URDF。** sim_05、sim_10、sim_11 等全部已通过的机器 Gate 都建立在该动力学参数之上——改质量 = 推翻全部仿真结论，所有 PASS 裁决立刻失去依据。
2. **禁止把仿真结果称为飞行验证。** 仿真 Gate PASS 只证明模型内、参数卡下的结论成立；SAFE-00 47/47 PASS 都未获执行授权，CTRL-02 连执行器动力学都尚未评估（`NOT_EVALUATED_NO_ACTUATOR_DYNAMICS`）。把仿真称为飞行验证属科学不端级别的夸大。
3. **禁止删除/淡化 FAIL、HOLD 记录。** 显式保留的负结果（28 项 H10 全开、8 项 `UNACCEPTABLE_COLLISION`、收拢超宽 238.3 > 226.3 mm 等）必须原样保留并明示；删除/淡化 = 篡改裁决历史。

> 其余三条禁令（禁止修改冻结 V2.2 CAD 基线、禁止把候选设计称为已完成设计、禁止用视觉 CAD 质量替代动力学质量）同样绝对禁止，全文见 `07_ENGINEERING_RULES.md`。

---

## 6. 下一步看哪个文件

按 `README_NEW_MEMBER.md` 第 2 节的阅读顺序继续：**2 → `01_PROJECT_OVERVIEW.md`（总览）→ 3 → `07_ENGINEERING_RULES.md`（规则）→ 4 → `04_B51_STATUS.md`（B5.1 状态）→ 5 → `02/03`（按角色）→ 6 → `06_TEAM_TASK_ASSIGNMENT.md`（任务分配）→ 7 → `05_NEXT_PHASE_PLAN.md`（下阶段计划）**。总预算约 30 分钟。

---

_本简报只重组并引用已冻结的真值，不产生新结论；若与任何 Gate JSON 冲突，以 Gate JSON 为准。_
