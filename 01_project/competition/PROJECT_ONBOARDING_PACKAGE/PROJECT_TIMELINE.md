# 项目关键时间线

> 本时间线只列出当前介绍包需要的主要节点。状态以对应机器 Gate 为准，日期不表示所有历史工作在当天首次开始。

| 日期 | 里程碑 | 裁决/状态 | 对新成员的意义 |
|---|---|---|---|
| 2026-07-18 | sim_10 任务可行域 | `SIM10_GATES_PASS` | 冻结刚体/资源假设下的四门 fail-closed 可行域建立；FLEX 未入判据 |
| 2026-07-18 | sim_11 v1.1 有限接触带宽 | `SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS` | 理想冲量问题改为有限接触窗；帆板与 20 ms 接触时间仍待转正 |
| 2026-07-18 | sim_12 Phase 1 | `SIM12_PHASE1_GATES_PASS` | 16 个策略证明单元通过，策略取决于 binding gate |
| 2026-07-20 | SAFE/CTRL/Wave 1 收口 | SAFE `PASS/PENDING_REVIEW`；CTRL-01/Wave 1 `REPEAT` | 安全核可用但不授权下游；负结果保留 |
| 2026-07-20 | 比赛离线交付链 | `COMPETITION_DEMO_READY` 17/17 | 三场景离线回放、PPTX 和视频形成；不发设备命令 |
| 2026-07-22 | 系统架构冻结 | `ARCHITECTURE_FROZEN_WITH_INTERFACE_AND_VALIDATION_BLOCKERS` | 六层架构和停止边界统一，装配/VLA 不自动启动 |
| 2026-07-24 | V2 机械 PDR | `COMP-PROT-03-A4-B2.8-PDR-COMPLETE` | 三舱、载荷路径和接口责任完成 PDR；物理设计资格未开始 |
| 2026-07-25 | V2.0/V2.1 原生 CAD | V2.0 物理限制下完成；V2.1 `B4_1_ACCEPTANCE_HOLD` | V2.0 封存，V2.1 参考深化；均非制造/飞行设计 |
| 2026-07-26 | V2.2 隔离布局与 B601 PoseMap | `ACCEPT_ISOLATED_STAGING_WITH_ENGINEERING_HOLDS` | 书页翼、顶部收拢区和状态入口建立；连续净空/结构仍 HOLD |
| 2026-07-27 | vendor B601 直接集成 | `ACCEPT_WITH_ENGINEERING_HOLDS` 建议；V14 `FAIL_RECORDED` | 真实 vendor 几何替代 LOD2 外观；暴露 28 处主结构接口记录 |
| 2026-07-27 | V2.2 Native Phase 1 | `NATIVE01_PHASE1_BUILT_PASS / PENDING_HUMAN_REVIEW` | 原生主结构、安装、支承和翼根可冷启动复核；不授权下一阶段 |
| 2026-07-27/28 | V2.3 B601 三表示 Stage 2 | `STAGE2_PARTIAL_HOLD` | kinematic proxy 与 mass surrogate 建立；HIFI、wrapper 和顶层集成 HOLD |
| 2026-07-28 | B5.0 | `PARTIAL_ACCEPTANCE_WITH_EXPLICIT_HOLDS` | 固定 q0 vendor 参考与 adapter 参考包络被限定接受 |
| 2026-07-28 | B5.1 | `B51_REVISE_INTERFACE_COLLISION` | G2 失败；G3–G7 未闭合，不能称完成 |
| 2026-07-28 | B5.1R1 Phase 0 | `...BASELINE_COMPLETE_WITH_MEASUREMENT_HOLD` | 因果、测量、H10、运动链和收拢合同完成；几何执行未授权 |
| 2026-07-29 | B5.1R1 Phase 1 | `AUTHORIZED_WITH_FAIL_CLOSED_CONDITIONS` | 允许在隔离目录进行 native rework；baseline lock 通过，cold-reopen containment 待审 |

## 当前点

```text
已完成：任务可行域、策略、安全合同、离线演示、机械问题定位
正在进行：B5.1R1 隔离原生接口与运动链返工
仍阻塞：H10、6R+2P、收拢释放、连续净空、结构分析、硬件闭环
```

