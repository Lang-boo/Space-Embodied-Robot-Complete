# B5.1R1 Phase 1 当前机械设计效果与装配证据图册

日期：2026-07-30  
任务：`COMP-PROT-03-A4-B5.1R1-PHASE1`

## 结论

当前可展示内容包括 V2.2 隔离参考整星、维护开舱参考视图、B601
`10 links / 6R + 1 fixed + 2 independent P` 的 q0 Carrier 中性见证，以及
G07/G08 鞋底 source-bound footprint 见证。

当前仍不存在通过 Gate 的
`B51R1_B601_NATIVE_ARTICULATED.SLDASM`、整星顶层原生装配或对应 B5.1R1
工程图。以下图片只能按各自证据层级使用，不能组合成“原生可运动整机已完成”
的结论。

## 1. V2.2 隔离参考整星

![V2.2 收拢态参考整星](../00_BASELINE/V2_2_NATIVE_CANONICAL_108_FILE_COPY/views/v01_iso_stowed.png)

用途：说明已验收参考整星的总体构型、主结构和上部服务载荷布局。  
边界：它是只读 donor/reference，不是 B5.1R1 原生运动闭合结果。

![V2.2 维护开舱参考视图](../00_BASELINE/V2_2_NATIVE_CANONICAL_108_FILE_COPY/views/v08_maintenance_panels_off.png)

用途：说明可拆面板、内部框架和维护通路的参考关系。  
边界：可拆面板不取得 B601 主承力路径信用。

参考工程图：

- [NATIVE01_STOWED.SLDDRW](../00_BASELINE/V2_2_NATIVE_CANONICAL_108_FILE_COPY/drawings/NATIVE01_STOWED.SLDDRW)
- [NATIVE01_MAINTENANCE.SLDDRW](../00_BASELINE/V2_2_NATIVE_CANONICAL_108_FILE_COPY/drawings/NATIVE01_MAINTENANCE.SLDDRW)

这两张图属于 V2.2 参考基线，不是 B5.1R1 新装配图。

## 2. B601 q0 Carrier 中性拓扑见证

![Carrier q0 轴测](../03_CAD/10_KINEMATIC_CARRIERS/SNAPSHOTS/carrier_q0_r2_iso_20260729T121358Z.png)

![Carrier q0 顶视](../03_CAD/10_KINEMATIC_CARRIERS/SNAPSHOTS/carrier_q0_r2_top_ortho_20260729T121358Z.png)

本轮已直接复核四张现有快照：

- 图片均可正常读取，模型未裁切；
- q0 frame chain 可追踪；
- 末端双 P 分支在轴测图中可见；
- 图片不含逐 link/joint 文字标签，也不含精细工程外形。

控制证据：

- [q0 STEP witness R2](../03_CAD/10_KINEMATIC_CARRIERS/B51R1_CARRIER_Q0_STEP_WITNESS_R2.step)
- [q0 witness Gate](../03_CAD/10_KINEMATIC_CARRIERS/B51R1_CARRIER_Q0_STEP_WITNESS_R2_GATE.json)
- [快照视觉复核](../07_VERIFICATION/B51R1_CARRIER_Q0_R2_SNAPSHOT_VISUAL_REVIEW_20260730.json)
- [Carrier register](../04_CONFIGURATION/B51R1_CARRIER_REGISTER.csv)
- [URDF–Carrier frame mapping](../04_CONFIGURATION/B51R1_URDF_CARRIER_FRAME_MAPPING.yaml)

边界：这是 q0 frame/topology/axis 的中性见证；原生 Carrier 零件仍为
`0/10`，原生 Mate、限位、同文档回 q0、冷重开和 T005 均未运行。

## 3. G07/G08 鞋底 footprint 见证

![G07 NY 鞋底见证](../01_MEASUREMENT/SHOE_WITNESS_SNAPSHOTS/B51R1_G07_SHOE_NY_SOURCE_BOUND_20260729T111748Z.png)

![G08 PY 鞋底见证](../01_MEASUREMENT/SHOE_WITNESS_SNAPSHOTS/B51R1_G08_SHOE_PY_SOURCE_BOUND_20260729T111757Z.png)

这些简化体用于证明四个鞋底 footprint 的 source-bound 几何范围和持久引用，
不是详细 G07/G08 支架、HDRM、紧固件或柔顺垫设计。它们不授予接触自由度、
预紧、连接、主承力路径或发射约束信用。

## 4. 当前原生 CAD 与图纸缺口

| 工件 | 当前状态 |
|---|---|
| Stage A Master Skeleton 原生参考几何 | 同会话只读重开 PASS |
| 最终 `B51R1_MASTER_SKELETON_V2.SLDPRT` | HOLD，不存在 |
| 10 个原生 Carrier `.SLDPRT` | `0/10` |
| Carrier 原生装配 | 不存在 |
| `B51R1_B601_NATIVE_ARTICULATED.SLDASM` | 不存在 |
| `B51R1_SPACE_EMBODIED_ROBOT_INTEGRATION.SLDASM` | 不存在 |
| B5.1R1 新工程图/PDF | 未生成 |
| H10 | `0/28` |
| T005-A/B/C | `NOT_RUN` |

因此本图册可用于“当前设计与证据进度”展示，不可用于
`COMPLETE`、`MANUFACTURING_READY`、`FLIGHT_READY` 或
`LAUNCH_QUALIFIED` 声明。
