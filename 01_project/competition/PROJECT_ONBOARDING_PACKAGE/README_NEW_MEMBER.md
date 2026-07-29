# Space Embodied Robot 新成员技术介绍包

> 快照日期：2026-07-29  
> 工作分支：`kb/track-b`  
> 快照提交：`b75352c1c226c0f3e9a4bc9c469b766e06f41616`  
> 工作树状态：`DIRTY / LOCAL EVIDENCE PRESENT`  
> 使用边界：本包用于协作入门，不替代任何机器 Gate、冻结 CAD、accepted URDF 或人工授权。

## 1. 这份包解决什么问题

本项目研究 12U 级自由漂浮服务航天器携带 B601 机械臂，对翻滚、接口不确定的非合作目标执行接近、捕获与捕获后稳定性判断。新成员需要同时理解机械结构、自由漂浮动力学、物理安全决策和具身任务规划，而不能把项目缩减成“让机械臂碰到目标”。

本包用 30 分钟建立共同语言：

1. 项目为什么做、系统由什么组成；
2. 哪些结果已经通过限定范围 Gate；
3. 哪些机械问题仍为 `HOLD / FAIL / UNKNOWN`；
4. 新成员可以从哪里开始，不应修改什么；
5. 如何沿证据链提交可验收成果。

## 2. 建议的 30 分钟阅读顺序

| 时间 | 文件 | 目的 |
|---:|---|---|
| 0–5 分钟 | [NEW_MEMBER_BRIEFING.md](./NEW_MEMBER_BRIEFING.md) | 先看项目一句话、当前裁决和红线 |
| 5–10 分钟 | [01_PROJECT_OVERVIEW.md](./01_PROJECT_OVERVIEW.md) | 理解任务链和六层系统 |
| 10–16 分钟 | [02_SPACECRAFT_ARCHITECTURE.md](./02_SPACECRAFT_ARCHITECTURE.md) | 理解 12U 三舱、太阳翼、B601 收拢与七态 |
| 16–21 分钟 | [03_B601_MANIPULATOR.md](./03_B601_MANIPULATOR.md) | 理解 URDF、vendor CAD 和三类表示 |
| 21–25 分钟 | [04_B51_STATUS.md](./04_B51_STATUS.md) | 理解当前机械主阻塞 |
| 25–28 分钟 | [05_NEXT_PHASE_PLAN.md](./05_NEXT_PHASE_PLAN.md) | 理解合法的下一 Gate |
| 28–30 分钟 | [06_TEAM_TASK_ASSIGNMENT.md](./06_TEAM_TASK_ASSIGNMENT.md) 与 [07_ENGINEERING_RULES.md](./07_ENGINEERING_RULES.md) | 选择角色并确认工作边界 |

需要核验某项结论时，直接查 [PROJECT_TRUTH_INDEX.json](./PROJECT_TRUTH_INDEX.json) 中的 SHA-256 和来源路径。

## 3. 文件清单

| 文件 | 内容 |
|---|---|
| `NEW_MEMBER_BRIEFING.md` | 新人第一份阅读文件 |
| `01_PROJECT_OVERVIEW.md` | 项目背景、系统组成、研究路线 |
| `02_SPACECRAFT_ARCHITECTURE.md` | 服务航天器机械架构与构型状态 |
| `03_B601_MANIPULATOR.md` | B601 来源、URDF、CAD 与数字线程 |
| `04_B51_STATUS.md` | B5.1 与最新 B5.1R1 裁决 |
| `05_NEXT_PHASE_PLAN.md` | 当前授权工作与拟议 B5.2 路线 |
| `06_TEAM_TASK_ASSIGNMENT.md` | 机械、仿真、动力学、具身智能四类角色 |
| `07_ENGINEERING_RULES.md` | 状态、基线、证据与命名红线 |
| `PROJECT_TIMELINE.md` | 关键里程碑和状态变化 |
| `PROJECT_ARCHITECTURE.svg` | 当前系统与证据流架构图 |
| `PROJECT_ROADMAP.svg` | 机械闭环和数字线程路线图 |
| `PROJECT_TRUTH_INDEX.json` | 权威文件、哈希、职责和可修改性 |

## 4. 真值判定规则

发生冲突时使用以下优先级：

1. **Level 0**：机器 Gate JSON、accepted URDF、冻结 CAD/SSOT；
2. **Level 1**：PDR、机械报告、接口合同和冻结架构；
3. **Level 2**：仿真结果与限定范围复核；
4. **Level 3**：候选设计、隔离 staging、未完成的原生 CAD；
5. **Level 4**：探索方案、代理模型、展示图。

同一文件可以对自己的“范围化状态”具有 Level 0 权威，但这不等于其对象已经工程验收。例如，`B51_GATE.json` 对“B5.1 仍需返工”的裁决是权威的，却不使 B5.1 成为已完成设计。

## 5. 当前一句话状态

项目已经闭合“任务可行域 → 策略选择 → fail-closed 安全判断 → 离线证据回放”的竞赛证据链；B601 机械接口、原生 6R+2P 运动化、收拢释放、连续净空、结构分析和硬件闭环仍未闭合。

## 6. 更新本包的方法

更新前必须：

1. 重读最新机器 Gate；
2. 重新计算所有被引用源文件的 SHA-256；
3. 保留旧的 `FAIL / HOLD / UNKNOWN`，除非新 Gate 明确替代；
4. 标出工作树中的 `LOCAL_ONLY_UNTRACKED` 资产；
5. 不在本包中修改 accepted URDF、冻结 CAD 或 Gate JSON。

