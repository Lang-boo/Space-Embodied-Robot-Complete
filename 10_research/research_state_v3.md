# Research State v3.0 — Phase 0 科研状态审计（PI: Fable 5）— 2026-07-18

> 状态来源：git 12df268 + 各 `*_gate_check.json` 当日核验（不信任对话记忆）。
> 总目标 v3.0：面向非合作旋转航天器服务任务的物理约束空间具身智能框架
> （Physics-Grounded Embodied Mission Intelligence）——任务可行性判断 →
> 捕获策略选择 → 安全执行决策闭环。硬截止 **2026-09-01**。

## 1. 冻结资产注册表（Frozen Assets Registry）

| 资产 | 状态 | 裁决 | 用途 |
|---|---|---|---|
| sim_01–08 | FROZEN | 各自 gate | 动力学基础（19.20°/3.06°/s/92×/3.65 N·m·s） |
| sim_09 | FROZEN | e15 链 | 抓取后稳定评价器（操纵度退化证据：69 例同值、结局 2×散布） |
| e15 | FROZEN | `REPEAT_ANCF_CERTIFICATION` | 交叉认证口径（5% 门槛教训） |
| e16 | FROZEN | `PASS_WITH_GEOMETRY_AND_FLEX_LIMITATIONS` | 216 例刚体同步；⚠ 引用其数字前先查其 gate 限制条款 |
| sim_10 | FROZEN | `SIM10_GATES_PASS` | 任务可行域（F1 主图 + 72k 行 gates CSV = Agent 工具数据源） |
| sim_11 v1.1 | FROZEN+EXTENSION | `SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS` | 全耦合 + 接触带宽；只允许参数转正触发的重跑，禁止无限改模型 |

## 2. 科学问题树

```
Space Mission Intelligence
├── Mission Feasibility      [已闭环: sim_10 四门四区域]
├── Capture Dynamics         [已闭环: sim_06 矢量冲量 + sim_11 耦合]
├── Flexible Interaction     [已闭环(占位参数): sim_07/11; 待参数转正]
├── Strategy Selection       [P0 在研: sim_12]
└── Embodied Decision        [P3 待启: Physics Agent MCP]
```

## 3. 论文矩阵

| 问题 | 状态 | 归属 |
|---|---|---|
| 捕获是否可行（存在性边界） | 完成（sim_10） | **Paper 1 主线** |
| 柔性是否移动边界 | 完成（占位参数下不敏感；待真实参数复核） | Paper 1 增强 |
| 接触带宽与保真度选择 | 完成（sim_11 v1.1 + 不适定诊断） | Paper 1 方法节 + **Paper 2 核心** |
| 抓点几何 ≠ 稳定性 | 完成（sim_09） | Paper 1 动机 / Paper 3 候选 |
| 策略选择（动量约束下） | **未完成 = P0** | Paper 1 核心缺口 |
| 物理接地具身决策 | 架构定义完成，未实现 | 比赛 Demo + 展望 |

## 4. 风险登记（按杀伤力）

1. **帆板 0.348 kg 占位（差真实 5–10×）**——"柔性可忽略"结论可能翻转。
   缓解：panel-param-qualification 文献工作流已启动（wf_08f5d04f）产候选注册表；
   杨恒参数卡仍是正式替换来源；两者到位即触发全 Gate 重跑。
2. **T_c=20 ms 占位**——G4' 结论依赖未测参数。缓解：5–100 ms 扫掠包络已入档；
   B601 夹爪实测列入 H1。
3. **e16 限制条款**——sim_12 引用 S2 数字前必须复述其 flex/geometry 限制。
4. **文献审计 5/6 覆盖**——投稿前补 contact-impulse 专线 + 存在性独立核查。
5. **用量限制反复杀死子代理**——多 agent 任务全部要求可断点续跑（journal 收割已验证可行）。

## 5. 执行日历（至 9/1）

7/18–7/25 sim_12（Codex 实施，工单 `.codex/agents/sim12-strategy-agent.md`，
本计划 `10_research/sim_12/research_plan.md` 为批准依据）｜7/25–8/05 Physics Agent
MCP + 数字孪生｜8/05–8/20 B601 H0/H1（含 T_c 实测）+ 参数转正重跑｜
8/15–8/25 比赛材料｜8/25–9/01 冻结彩排。周报格式：Research Status /
Completed Gates / Scientific Findings / Risks / Next Experiments / Paper Impact。
