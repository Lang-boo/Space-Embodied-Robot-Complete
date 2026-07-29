# 仿真、控制、安全与数字孪生范围审计

**日期：** 2026-07-30  
**模式：** 当前磁盘机器 Gate 只读审计  
**状态：** `SCOPE_AUDIT_COMPLETE_WITH_NEGATIVE_RESULTS`  
**仓库说明：** 审计时 `HEAD=b75352c1c226c0f3e9a4bc9c469b766e06f41616`，工作树非干净；完整报告不得写“当前仓库无改动”。

## 1. 统一科学链

```text
自由漂浮基座—机械臂耦合
→ 瞬时捕获动量交换
→ 有限接触与柔性响应
→ 几何 / IK / 冲量候选预筛
→ 刚体核心与候选级柔性 fail-closed 认证
→ 速率—轮容量—推进资源联合可行域
→ binding gate 驱动的策略选择
→ 末端跟踪与基座姿态控制
→ SAFE 独立裁决与 Wave 1 治理
→ 受限 DT2 离线证据回放
→ 未来 Physics Tool、外部授权和装配迁移
```

当前可支持的核心贡献是把冲量、捕获后速率、角动量资源、柔性、控制、负结果和授权边界分开计账，并让 binding Gate 解释策略切换。它不是“自主捕获已经实现”。

## 2. 基础动力学与捕获链

| 模块 | 当前结果 | 可用结论 | 关键限制 |
|---|---|---|---|
| sim_05 | 冻结数值锚点；22/22 测试 | 29.8956 kg 数字系统中，标称扫掠基座姿态峰值约 19.20°；闭合关节循环存在 2.6168° 几何相位 | q2=+60° 超出冻结 URDF 上限；忽略柔性、摩擦、电机和外力矩；不是飞行轨迹 |
| sim_06 | Gate A 通过；21/21 验证 | 150 kg、3°/s 工况捕获后约 3.06333°/s，表明“捕获不等于消旋” | 完全塑性刚化、无滑移/柔顺/摩擦/接触时程；目标惯量低置信 |
| sim_07 | 组件侧受限证据 | 6DOF 标称翼尖 3.674 mm，包络 2.827–5.236 mm，可解释激振趋势 | 无独立总体科学 verdict；单向、平面化；不能替代 e15 认证 |
| sim_08 | 预算锚点；由 sim_10 复核 | 150 kg 锚点约 3.65099 N·m·s，远大于 0.3 N·m·s 暂定轮容量 | 执行器数字均为 placeholder class；无真实轮力矩、最小脉宽、羽流与晃动 |

反作用轮只能存储或重分配封闭系统内角动量，不能移除系统总角动量；推力器等外部执行器才可提供外部角冲量。

## 3. 候选预筛与柔性认证

| 模块 | 机器裁决 | 正确解释 |
|---|---|---|
| sim_09/E1 | 72 例；24 admissible；16 Pareto；无总体 verdict | 候选预筛 campaign，不是 formal safe |
| E1.5 | `REPEAT_E1_5`；SAFE=0、UNKNOWN=3、UNSAFE=69 | 真实负结果；功能测试通过不能翻转科学 Gate |
| e15 core | `REPEAT_CORE_NO_SAFE_CANDIDATE`；72/72 闭合，66 geometry invalid、6 core unsafe | 覆盖完整不等于安全通过；ANCF 未执行不能写成零柔性 |
| e15 ANCF | `REPEAT_ANCF_CERTIFICATION` | 历史交叉解算差 5.637349% > 5%；最终候选交叉解算不可用 |
| e16 | `PASS_WITH_GEOMETRY_AND_FLEX_LIMITATIONS`；formal safe=0 | PASS 的是覆盖、冻结政策和确定性合同，不是发现安全捕获策略；sync 只是离线参数扫掠 |

## 4. 可行域、有限接触与策略

### sim_10

机器裁决：`SIM10_GATES_PASS`

9,002 个冻结物理点中：

- 6,323 `WHEELS_ONLY_FEASIBLE`
- 730 `THRUSTER_REQUIRED_FEASIBLE`
- 1,858 `INFEASIBLE_RATE`
- 91 `INFEASIBLE_RESOURCE`

75 个杠杆边界中有 1 个出现 1.079% 浅非单调，证伪了过渡质量比窄带内的严格单调预期。区域计数是离线参数网格的分类，不是任务成功概率。`FLEX=UNKNOWN_NOT_IN_CRITERIA`，执行机构仍为 placeholder。

### sim_11

机器裁决：`SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS`

20 ms 名义接触窗下：

- 基座角速率峰值：2.471626°/s；
- 翼尖峰值：2.070705 mm；
- 模态能峰值：约 $1.27898\times10^{-5}$ J。

有限带宽使原本对理想零时宽冲量不适定的 1% 收敛门恢复可评价，但模态数、振型、刚度、阻尼和接触时间全部为 provisional。`next_stage_authorized=true` 是历史模块字段，不构成本轮新执行授权。

### sim_12

机器裁决：`SIM12_PHASE1_GATES_PASS`

4 工况 × 4 策略的 16 个单元中：

- A_low 选择 S1；
- C_transition 选择 S3a；
- B_anchor 与 D_extreme 均返回 ABORT。

B_anchor 中，S2 把接触冲量从 0.338 N·s 降到 0.194 N·s，却把所需待处置角动量从 3.651 N·m·s 增到 4.524 N·m·s。这一反例支持“策略由 binding Gate 决定”，不支持任何无条件策略排序。

## 5. 控制、安全与 Wave 1

| 模块 | 机器状态 | 当前结论上限 |
|---|---|---|
| SAFE-00 | `PASS`；47/47、16/16；UNKNOWN→ALLOW=0，绕过成功=0，provenance=1.0 | 冻结离线合同具有 fail-closed 行为；`PENDING_REVIEW`、`next_stage_authorized=false` |
| CTRL-01 | `REPEAT` | 22/22 测试不等于 Gate PASS；闭环锚差、位置改善、隔离、限位和速度/加速度仍有负结果 |
| CTRL-02 | 内部 PASS，对外 `PASS_WITH_PROVISIONAL_SCOPE` | 16 个瞬态案例仅 7 个在 provisional 模型内稳定；无执行器动力学和硬件有效性 |
| Wave 1 | `WAVE1_REPEAT` | 58/58、93/93、红队 9/9 证明实现/证据完整，不把机器 verdict 改成 PASS；下一 Wave 未授权 |

Wave 1 还保留两个关键资源风险：

- Stage-A 隐含轮力矩 0.033 N·m，是 provisional 0.01 N·m 的 3.3 倍；
- 量子残差为稳定阈值的 21.5%，最小脉宽增大约 4.6 倍可能翻转裁决。

## 6. Physics Tool 与数字孪生

规划中的协议状态流为：

```text
OBSERVATION_PENDING
→ STATE_ENVELOPE_READY
→ CANDIDATE_PROPOSED / ABSTAINED
→ SKILL_PROPOSED
→ PHYSICS_REVIEWED
→ SAFE_REVIEW_PENDING
→ EXECUTION_AUTHORIZATION_PENDING
```

OOD、过期、来源缺失、验签失败、非精确绑定和 `UNKNOWN` 必须转入 `FAIL_CLOSED_HOLD`。但该状态流目前只是协议语义，不是已实现状态机。

当前 Physics Tool 状态必须保留：

- `PROTOTYPE_CONTRACT_ONLY`
- `DRAFT_CONFLICTS_OPEN_NOT_IMPLEMENTED`
- `PHYSICS_GATED_AGENT_PLANNING_COMPLETE_NO_IMPLEMENTATION`

当前最高可证数字孪生成熟度为：

`DT2_SCOPE_LIMITED_OFFLINE_REPLAY`

没有真实遥测、统一时钟、在线估计、陈旧数据规则、双向命令或 HIL，因此未达到 DT3/DT4。

## 7. 主要未闭合缺口

1. 目标惯量、帆板质量/刚度/模态、B601 接触时间、摩擦、柔顺、夹爪和执行机构能力未实测转正；
2. e15 安全候选为 0，候选级 ANCF 认证未闭合；
3. 接触模型未覆盖滑移、摩擦、持续接触、卡滞、回退和锁紧；
4. CTRL-01 保留真实负结果，CTRL-02 缺真实执行器动力学与硬件稳定性；
5. 尚无资格化状态估计、协方差传播和在线最坏端点计算；
6. Physics Tool 无统一 SSOT、实现、签名、T1–T4 Gate 或不可绕过证明；
7. 当前全链 DT2 未形成，DT3/DT4 与 HIL 未启动；
8. H0–H3、急停联锁、B601 台架标定和自由漂浮等效试验未完成；
9. 装配接口、持续接触历史、组合体更新和九判据仍被 ASM-00 阻塞。

## 8. 报告禁止的过度声明

- sim_05 的 19.20° benchmark 是可执行飞行轨迹；
- 夹住目标即完成消旋；
- sim_07、sim_11 或低幅诊断证明柔性捕获已经认证；
- sim_09、E1.5、e15 或 e16 已找到 formal-safe 抓取策略；
- sim_10 是真实硬件可行域，或区域计数是成功概率；
- sim_12 证明某一策略普遍最优；
- 20 ms 是 B601 实测接触时间，placeholder 执行器等于实物；
- CTRL-01 已 PASS，或 CTRL-02 已证明硬件稳定；
- SAFE-00 自动授权未知目标、VLA、装配或下游执行；
- 测试计数把 `WAVE1_REPEAT` 翻转为 PASS；
- e16 的 sync 是实时数字孪生；
- Physics Tool、VLA 闭环、DT3/DT4、HIL 或自主捕获已经实现。
