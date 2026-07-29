# 04 B5.1 当前状态

## 1. 控制裁决

B5.1 机器 Gate 生成于 2026-07-28，正式裁决为：

```text
B51_REVISE_INTERFACE_COLLISION
```

这不是 `COMPLETE`、`FLIGHT_READY` 或 `MANUFACTURING_READY`。B5.1 后续出现 B5.1R1 候选，并没有覆盖或删除该父裁决。

## 2. B5.1 Gate 矩阵

| Gate | 状态 | 证据含义 | 关闭条件 |
|---|---|---|---|
| G0 基线保护 | `PASS` | V2.2/B5.0 输入锁、受控副本和来源哈希通过 | 持续保持冻结源不变 |
| G1 构型/包络裁决 | `HOLD_HUMAN_DECISION_REQUIRED` | 25° 只在 B5.1 工程候选范围内登记；外部 deployer ICD 未绑定 | 完成人工 H9/安装轨裁决 |
| G2 接口几何 | `FAIL_GEOMETRY_REDESIGN_REQUIRED` | 28 条 H10 记录全开放；8 条为不可接受碰撞；B5.1 纵梁基准相对 canonical 偏 4 mm | canonical datum 驱动重构，并逐行关闭 28/28 |
| G3 运动链 | `HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LIMIT_MATES_MISSING` | 没有可接受的完整 6R 运行；2P 与原生限位 mate 未实现 | 6R+1fixed+2P、零位、限位、复位和独立复核全部通过 |
| G4 收拢约束 | `HOLD_PHYSICAL_RESTRAINT_AND_RELEASE_INTERFACE` | 概念文档存在，但载荷路径、接触、预紧和释放接口未闭合 | 物理 restraint/HDRM/失效互锁资格化 |
| G5 连续净空 | `HOLD_NOT_RUN` | nominal、L_FAIL、R_FAIL、双侧失败均未评估 | G2/G3/G4 冻结后运行连续曲线 |
| G6 结构分析 | `HOLD_NOT_RUN` | 无批准的载荷、材料、连接、模态和屈曲证据 | 输入转正后运行并审查 |
| G7 数字线程 | `HOLD_PARTIAL_DIGITAL_THREAD` | accepted URDF 质量保留，但全拓扑 CAD↔URDF 和视觉/碰撞交付未完成 | 建立互斥表示和多格式可追踪交付 |

## 3. 关于“20 个随机位形”的证据纠正

附件要求中写了“20 随机位形未通过”。当前仓库的更精确表述是：

- T005 到达第一个随机位形后，在 mate rebuild 阶段失败；
- 单独的 T003 只读诊断验证了一组合法/非法方向规则，但只有诊断信用；
- `B51_RANDOM_POSE_VERIFICATION.csv` 明确记录 `HOLD_NO_ACCEPTED_RANDOM_POSE_SET`；
- 因此当前结论是**没有形成可接受的 20 位形验证集**，而不是已有 20 条独立失败结果。

这个区别很重要：前者表示验证链尚未建立，不能伪造不存在的 20 条样本统计。

## 4. G2 接口问题的具体含义

当前 H10 接口账本包含 28 行：

- 28 行仍开放；
- 8 行分类为 `UNACCEPTABLE_COLLISION`；
- 20 行属于 intended bolted lap 的候选语义，但尚未有精确替换几何与连接证据；
- 两个 saddle 候选距 canonical 主结构仍约 3 mm，不能获得物理连接信用；
- 原 B5.1 longitudinal datum 与 canonical datum 相差 4 mm。

局部 STEP 的零公共体积或参考面检查不能关闭 H10。必须把替换件、原记录、精确 BREP 检查和局部证据一一绑定。

## 5. B5.1R1 最新进展

### 5.1 Phase 0

2026-07-28 的 B5.1R1 Phase 0 裁决：

```text
B51R1_PHASE0_CAUSALITY_AND_CONTRACT_BASELINE_COMPLETE_WITH_MEASUREMENT_HOLD
```

已完成：

- 父 B5.1 21 项输入 21/21 锁定；
- 4 mm datum 差异与 3 mm 间隙的因果分类；
- H10 28 行闭环合同；
- 原生 6R+1fixed+2P 和 T005 A/B/C 的验证合同；
- 7 状态 × 4 接口的收拢约束矩阵；
- 三类 adapter trade 的比较框架。

未完成：

- durable named-face/occurrence 测量；
- H9 与安装轨人工裁决；
- native master skeleton v2；
- 28/28 H10 几何闭环；
- 完整原生运动链和 T005 A/B/C；
- restraint、连续净空和结构分析。

Phase 0 本身没有几何接受、载荷路径资格或制造信用。

### 5.2 Phase 1 授权与基线锁

2026-07-29，B5.1R1 Phase 1 获得：

```text
AUTHORIZED_WITH_FAIL_CLOSED_CONDITIONS
```

基线锁状态：

```text
PASS_HASH_AND_COPY_LOCK_REFERENCE_CONTAINMENT_PENDING
```

当前已锁：

- 父输入 21/21；
- V2.2 Native canonical 文件 108/108；
- 5/5 关键权威；
- 0 个哈希/副本失配。

但 `reference_containment` 仍为 `PENDING_COLD_REOPEN_AUDIT`。因此这只是**允许在隔离目录开始 Phase 1 原生返工**，不是 durable datum、native CAD、H10、T005、制造或飞行验收。

## 6. 当前下一 Gate

当前官方下一 Gate 名称是：

```text
COMP-PROT-03-A4-B5.1R1-PHASE1-MASTER-SKELETON-V2-AND-NATIVE-REWORK-AUTHORIZATION
```

授权已经存在，但执行必须在以下任一条件触发时 fail-closed 停止：

- 冻结哈希变化；
- 外部引用或未解析引用；
- durable datum 无法测量；
- 默默假设 H9 分支；
- 关节轴/符号与 accepted URDF 冲突；
- 用 imported face 作为不稳定 mate 基准；
- 只能通过隐藏失败来复位 T005；
- 没有精确替换证据却关闭 H10。

下一页：[下一阶段计划](./05_NEXT_PHASE_PLAN.md)

