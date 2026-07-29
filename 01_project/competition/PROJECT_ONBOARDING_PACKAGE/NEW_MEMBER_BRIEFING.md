# 新成员首读简报

## 一句话理解项目

**Space Embodied Robot** 是一个面向非合作旋转目标捕获的自由漂浮空间服务机器人项目：具身智能层提出候选任务，动力学与资源模型判断可行性，`SAFE-00` 在证据不足时拒绝放行，机械系统负责把这些约束落实为可追踪的 12U+B601 工程数字样机。

## 你首先要知道的六项事实

1. **这不是单纯机械臂 CAD 项目。** 研究链覆盖目标状态、任务规划、自由漂浮动力学、接触捕获、捕获后组合体稳定和安全裁决。
2. **比赛离线演示链已通过。** `COMPETITION_DEMO_READY` 为 17/17，但演示是确定性离线证据回放，`NO COMMAND OUTPUT`。
3. **动力学结果有范围。** sim_10 和 sim_12 Phase 1 通过；sim_11 通过但包含帆板与 20 ms 接触窗等 `PROVISIONAL` 参数。
4. **SAFE-00 通过但未授权下一阶段。** 当前为 `PASS + PENDING_REVIEW + next_stage_authorized=false`。
5. **机械系统没有完成。** B5.1 的正式裁决仍是 `B51_REVISE_INTERFACE_COLLISION`；B5.1R1 只完成 Phase 0 合同基线，并在 2026-07-29 获得带 fail-closed 条件的 Phase 1 授权。
6. **任何 CAD 质量都不能覆盖 accepted URDF。** B601 动力学权威质量为 `4.6955559493429862 kg`；整星实体质量、质心和惯量仍未物理闭合。

## 当前状态速览

| 对象 | 当前裁决 | 新成员可如何理解 |
|---|---|---|
| 竞赛证据链 | `COMPETITION_DEMO_READY` | 离线叙事和媒体工件可用，不是实时控制或飞行演示 |
| sim_10 | `SIM10_GATES_PASS` | 冻结刚体/资源假设下的任务可行域通过，`FLEX=UNKNOWN` |
| sim_11 | `SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS` | 有限接触带宽模型可复核，关键物理参数仍待实测 |
| sim_12 Phase 1 | `SIM12_PHASE1_GATES_PASS` | 策略取决于 binding gate，不存在无条件最优策略 |
| SAFE-00 | `PASS / PENDING_REVIEW` | fail-closed 合同通过，不授权设备动作 |
| V2.2 Native | `NATIVE01_PHASE1_BUILT_PASS / PENDING_HUMAN_REVIEW` | 原生结构基线存在；物理资格、质量、FEA 和连续运动未完成 |
| B5.0 | `PARTIAL_ACCEPTANCE_WITH_EXPLICIT_HOLDS` | vendor 几何固定 q0 参考与适配器参考包络可用 |
| B5.1 | `B51_REVISE_INTERFACE_COLLISION` | G2 失败，G3–G7 未闭合 |
| B5.1R1 | Phase 1 带条件授权，baseline lock `PASS` | 允许在隔离候选区继续原生返工；尚无新几何验收 |
| H0–H2 / 硬件 | `NOT_STARTED / BLOCKED` | 不得移动 B601，不得声称地面闭环或飞行验证 |

## 当前机械主阻塞

- 28 条 H10 接口记录仍开放，其中 8 条为不可接受碰撞；
- B5.1 没有形成可接受的 20 位形验证集，2P 和原生限位 mate 未实现；
- 物理收拢接触、预紧、HDRM 和释放接口未资格化；
- 连续 `STOWED → DEPLOYED` 净空未运行；
- 结构载荷、模态、局部屈曲和连接刚度未运行；
- `STOW_Z_LIMIT` 仍为 `UNKNOWN`；
- 12U 部署器/CDS 外部合规、实体整星质量与惯量仍为 `UNSOURCED_BLOCKED`。

## 你加入后的第一步

1. 选择 [角色 A–D](./06_TEAM_TASK_ASSIGNMENT.md)；
2. 从 [PROJECT_TRUTH_INDEX.json](./PROJECT_TRUTH_INDEX.json) 找到输入文件并核对哈希；
3. 写清楚你负责关闭的 Gate、输出目录和不可修改路径；
4. 只在授权的隔离候选目录工作；
5. 用 `PASS / HOLD / FAIL / UNKNOWN` 报告结果，不用“看起来完成”替代验收。

## 三条绝对红线

- 不改 accepted URDF、冻结 V2.0/V2.1/V2.2、仿真 Gate 和历史负结果；
- 不把候选 CAD、代理质量或静态截图写成制造、发射、飞行或连续运动证明；
- 不让具身智能、RL 或 VLA 绕过动力学求值和 `SAFE-00`。

下一页：[项目总览](./01_PROJECT_OVERVIEW.md)

