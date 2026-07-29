# B5.1R1 Phase 1 中间 Gate 进度报告

日期：2026-07-30（第二轮状态同步）  
任务：`COMP-PROT-03-A4-B5.1R1-PHASE1`

## 当前结论

当前机器状态为：

`INTERMEDIATE_GATE_PARTIAL_PASS_STAGE_A_NATIVE_REFERENCE_GEOMETRY_PASS_FINAL_MASTER_SKELETON_HOLD`

已通过的是耐久测量、Master Skeleton V2 中性 STEP 见证、10-carrier q0 中性拓扑见证，以及原生 Master Skeleton **Stage A 参考几何在同一可见会话内只读重开回读**。Stage B 原生坐标系建立在 API 调用处卡死，已经失效闭合；最终 `B51R1_MASTER_SKELETON_V2.SLDPRT` 仍不存在。

新的单坐标 `InsertCoordinateSystem` 诊断工具只完成离线编译、API 反射和静态附着约束检查，状态是 `PASS_OFFLINE`；SolidWorks 运行时诊断为 `NOT_RUN`。

Carrier 离线配置一致性 Gate 已通过：10 links、9 joints、6R + 1 fixed + 2 independent P 的合同、register、URDF frame mapping 和计划写入的原生自定义属性均已登记并交叉核验。但 `.SLDPRT` 仍为 0/10、`.SLDASM` 不存在，因此上述离线 PASS 不能获得原生运动、Mate、限位、H10 或 T005 信用。

当前可展示的参考整星、维护开舱、Carrier q0 与 G07/G08 footprint 图像已经汇总到：

[B51R1 Phase 1 当前机械设计效果与装配证据图册](B51R1_PHASE1_CURRENT_MECHANICAL_VISUAL_GALLERY_20260730.md)

图册只汇总并分层标注现有证据；它不代表新的 B5.1R1 原生装配或工程图已经生成。

## 已闭合的证据

### 1. 耐久测量因果

控制 Gate：

`01_MEASUREMENT/B51R1_DURABLE_DATUM_MEASUREMENT_FINAL.json`

SHA-256：

`94400C1E282A9B35084E68B7A1B53DCC41BF33113D908C7895D0B73C672904FB`

必须区分“测量因果闭合”和“几何修复完成”：

- `4 mm` 的**测量根因已经闭合**：它来自旧截面与层基准传播，不是应整体平移的刚体误差；本轮**没有修复或替换几何**，禁止把旧桥接件或鞍座平移 4 mm。
- `3 mm` 是鞋底、可拆面板层与主结构面之间的**面板层关系**，不是可以脱离具体命名面泛化的“面板厚度”；本轮**没有修复或替换几何**，禁止添加 3 mm 垫片，也不能把可拆面板计作主承力路径。
- 鞋与纵梁仅有投影重叠证据，没有接触、紧固或载荷路径信用。
- 该 Gate 允许 Master Skeleton 基准与 carrier 运动载体 authoring，不允许直接绘制详细适配器、G07/G08。

### 2. Stage A 原生参考几何

原生零件：

`02_MASTER_SKELETON/B51R1_MASTER_SKELETON_V2_STAGE_A_RECOVERY.SLDPRT`

SHA-256：

`5DEBE5AF52A896CDC3818ADD645725A8E758DB4E5D76F46E3067F9FAA7B5C76B`

回读记录：

`02_MASTER_SKELETON/B51R1_MASTER_SKELETON_V2_STAGE_A_READBACK.json`

SHA-256：

`7537D17F87EA55911160B63615F590AB235ACB04F51AA797B72F8F2C891D4967`

回读状态：

`PASS_STAGE_A_NATIVE_REFERENCE_GEOMETRY_SAME_SESSION_REOPEN`

已核验：

- 16/16 必需命名特征存在；
- `COMMON_CANONICAL`、`MODE_A_EVALUATION`、`MODE_B_EVALUATION` 三个配置存在；
- 关键自定义属性通过；
- 实体数量为 0；
- 外部文件引用数量为 0；
- 回读关闭后文档数为 0。

该回读发生在同一可见 SolidWorks 会话内，不是真正的冷进程重开。Stage A 尚缺正式坐标系、G07/G08 接触窗草图、太阳翼扫掠禁入体和机械臂释放禁入体；因此它只能记为“原生参考几何”，不能称为最终 Master Skeleton。

### 3. 中性见证边界

Master Skeleton 中性 STEP：

`02_MASTER_SKELETON/B51R1_MASTER_SKELETON_V2_STEP_WITNESS_R2.step`

SHA-256：

`4AA03505AA5F3AB73ADFD091E7DFA77382234152D11CD32916783B11FA56F1BC`

10-carrier q0 中性拓扑 STEP：

`03_CAD/10_KINEMATIC_CARRIERS/B51R1_CARRIER_Q0_STEP_WITNESS_R2.step`

SHA-256：

`9A411E3DA94774C230BA9A7FBAC5F832E99333233E2193CE383998A0C3BE7602`

这些见证保留了基准轨、160 × 160 安装面、Ø100 中央禁入区、10 links、6R + 1 fixed + 2 independent P 的 q0 frame/topology/axis 信息，但不是原生 carrier 零件、Mate、限位、driver 或 T005 结果。

### 4. q0 R2 快照视觉可读性复核

独立复核记录：

`07_VERIFICATION/B51R1_CARRIER_Q0_R2_SNAPSHOT_VISUAL_REVIEW_20260730.json`

SHA-256：

`C2FCBB9962E13C545484BC1423F071292E63E3BD3E827BC55EB4AF4D13C06F51`

状态：

`PASS_RENDER_LEGIBILITY_WITH_ENGINEERING_CREDIT_HOLD`

四张现有 1800 × 1200 PNG 均已成功直接读取。复核确认：

- 模型均完整位于画面内，没有裁切；
- q0 frame chain 可追踪；
- ISO 与反向 ISO 中可见末端双分支；
- 视图标签可读。

这只关闭旧 viewer-error 引起的“渲染包可读性 HOLD”。快照没有 link/joint 文字标签，也没有精细工程几何；它不授予原生 carrier、Mate、limit、motion、干涉/间隙、尺寸精度、H10、T005 或物理信用。

### 5. Carrier 离线配置一致性

控制 Gate：

`04_CONFIGURATION/B51R1_CARRIER_CONFIGURATION_OFFLINE_CONSISTENCY_GATE.json`

SHA-256：

`2A82C41D2E49121D374B496FEEB34FA03E7C57BA85B8EF6782B95AC5D4B4F736`

Gate 状态：

`PASS_OFFLINE_CONFIGURATION_CONSISTENCY_NATIVE_CAD_NOT_CREATED`

输入合同：

`03_CAD/10_KINEMATIC_CARRIERS/B51R1_CARRIER_ARCHITECTURE_CONTRACT.md`

SHA-256：

`3998412F0FEF3DD6E0305877A4D72831A176DF6538764576608A8510B8D29112`

输出登记：

- `04_CONFIGURATION/B51R1_CARRIER_REGISTER.csv`  
  SHA-256：`D3FD0BA28BAD9F4E0819DCDABD157903921126485BE7BAEA4ACA2B781C41D8FC`
- `04_CONFIGURATION/B51R1_URDF_CARRIER_FRAME_MAPPING.yaml`  
  SHA-256：`4D5488A1A95F0CF052194908C6D8F3C79417F4FFA6EC3D06CB598D19AA19EB43`

离线交叉核验结果：

- accepted link 顺序精确匹配 10/10；
- joint 名称、类型、父子关系精确匹配 9/9；
- URDF joint origin、axis 和有效运动关节 limit 与 register/mapping 一致；
- 拓扑为 10 links、9 joints、6 revolute、1 fixed、2 independent prismatic；
- `gripper_link` 是两个独立 P 分支的共同父节点，不是单一 width 或 mimic 参数；
- 10 行 planned native custom properties 已登记，包括 `MODEL_ROLE=KINEMATIC_CARRIER`、`DYNAMIC_AUTHORITY=ACCEPTED_URDF`、`CAD_MASS_CONTRIBUTION=ZERO` 和 `BOM_EXCLUDE=TRUE`；
- 这些属性尚未写入任何 `.SLDPRT`。

信用边界：

- 原生 carrier `.SLDPRT`：0/10；
- 原生 carrier 或 articulated `.SLDASM`：不存在；
- native motion、native Mate、native limit、同文档 q0 reset、冷重开持久化：均无信用；
- H10 和 T005 信用：均为 0。

### 6. 合同与 Trade 工件当前边界

已经更新并纳入索引的 Master Skeleton 合同与 datum register：

- `02_MASTER_SKELETON/B51R1_MASTER_SKELETON_V2_BUILD_CONTRACT.md`  
  SHA-256：`45185EE239A07016849798700A2B672BA1ADFF2842CAEC7DD919977C6C45F42F`
- `02_MASTER_SKELETON/B51R1_MASTER_SKELETON_V2_DATUM_REGISTER.yaml`  
  SHA-256：`41A769163D7FE9066DDAC0A6E36E33A22AC9D33823F8CC47151515E8AC0FBC6E`

Adapter trade 工件：

- `03_CAD/30_INTERFACE_ADAPTER/B51R1_INTERFACE_TRADE_DECISION.json`  
  SHA-256：`03D8C9826673CD4B05D1C603EA439E58826996FCDE0F057C0BBF8E062F9C2DDE`
- `03_CAD/30_INTERFACE_ADAPTER/B51R1_INTERFACE_CONCEPT_TRADE_MATRIX.csv`  
  SHA-256：`FCBCFFB9B8DC2BEF6A776957A8C0356F83CAF9250DFDA16109568506A4D5A6E3`

Adapter trade 当前仅为 `TRADE_FRAME_READY_WEIGHTED_SCORE_DISABLED_NO_DOWNSELECT`。A/B/C 三个概念没有权威评分、排序或 downselect，详细 adapter、G07/G08 authoring 仍未释放。

## Stage B 失效闭合

事故记录：

`07_VERIFICATION/B51R1_MASTER_SKELETON_V2_STAGE_B_COORDINATE_API_HANG_INCIDENT_20260729.json`

SHA-256：

`4655C1F553BAD4CF4CA8D568330EC97F462274D3572938063B1CE865C07ACB71`

事实：

- 使用的是实体驱动 `IFeatureManager.CreateCoordinateSystem`，没有使用数值坐标系 API；
- 进度日志停在 `BEGIN | ADD_CS_SPACECRAFT_BODY`，没有匹配的结束记录；
- SolidWorks PID 59616 变为无响应，15 秒 CPU 增量 0.203125 秒；
- 在确认只打开 Stage A 脏副本后，按精确 PID 终止该进程；
- Stage A 保存文件终止前后 SHA-256 均为 `5DEBE5...C76B`，保持不变；
- 没有生成 Stage B receipt、CS01/CS02/CS03/CS04 检查点或最终 Master Skeleton；
- 当前 `SLDWORKS.exe` 进程数为 0。

所以 Stage B 和最终 Master Skeleton 均为 `HOLD`，没有原生坐标系信用。

## 下一次运行的离线准备

离线验证：

`02_MASTER_SKELETON/B51R1_INSERT_COORDINATE_SYSTEM_DIAGNOSTIC_OFFLINE_VERIFICATION.json`

SHA-256：

`3DD17CBC176D70C7BE8B5F73F7B5DE8866C57CB8343EB49821D4F045A5E71671`

状态：

- 离线编译、API 反射、选择标记与附着约束检查：`PASS`；
- SolidWorks 运行时操作：`NOT_RUN`；
- 诊断范围：只在 Stage A 一次性副本上建立一个坐标系；
- 选择策略：原点标记 1、X 轴标记 2、Y 轴标记 4，调用 `InsertCoordinateSystem`；
- 工具不启动 SolidWorks，只允许附着到恰好一个、可响应且空文档的可见会话；
- 工具自超时不得终止 SolidWorks；受保护 Stage A 必须在关闭副本后重新取哈希。

这只是下一次运行所需的离线工具链准备，不是运行结果。

## 当前未完成

- 最终 `B51R1_MASTER_SKELETON_V2.SLDPRT`：不存在；
- 原生 carrier `.SLDPRT`：0/10；
- carrier 原生装配：不存在；
- `B51R1_B601_NATIVE_ARTICULATED.SLDASM`：不存在；
- `B51R1_SPACE_EMBODIED_ROBOT_INTEGRATION.SLDASM`：不存在；
- H10：`0/28`，`UNRESOLVED=28`；
- T005-A/B/C：全部 `NOT_RUN`；
- Adapter A/B/C：没有 downselect；
- G07/G08：没有原生自由度分配和接触实体；
- H9：`UNRESOLVED_HUMAN_DECISION_REQUIRED`，Mode A/B 都保留；
- 太阳翼扫掠与机械臂释放禁入几何：TBD；
- 物理质量、惯量、刚度、载荷路径、连接、公差、制造和鉴定：无信用。

## 授权状态与下一 Gate

Continuation 授权包 SHA-256：

`AB2D6EAC2C508F2D192E05263E6256AC7FB343A3E3F43BD224BEF28FF42497A4`

其中一次可见启动额度为 1，已经消耗 1，剩余 0。当前未获得再次可见启动授权，因此不能运行单坐标诊断。

若继续运行，需要用户重新明确授权：

`允许再次可见启动 SolidWorks 2024 一次，用于执行 B5.1R1 单坐标系 InsertCoordinateSystem 诊断；仅在一次性副本上测试，不修改已验证 Stage A。`

获得授权后的下一 Gate 仅限：

1. 启动一个可见 SolidWorks 2024 空会话；
2. 在 Stage A 一次性副本上运行一个 `InsertCoordinateSystem` 诊断；
3. 保存、关闭副本后取哈希，并复核受保护 Stage A 哈希不变；
4. 只有单坐标诊断通过，才允许另行规划最终 Master Skeleton 与 10 个原生 carrier；
5. H9、Adapter trade、G07/G08 与 keep-out 未闭合前，不进入详细接口结构。

## 当前允许的结论上限

`PHASE1_STAGE_A_NATIVE_REFERENCE_GEOMETRY_VERIFIED_FINAL_MASTER_SKELETON_AND_NATIVE_ARTICULATION_NOT_ACCEPTED`

禁止使用：

- `B51R1_PHASE1_NATIVE_INTERFACE_AND_ARTICULATION_CANDIDATE_ACCEPTED`
- `COMPLETE`
- `MANUFACTURING_READY`
- `FLIGHT_READY`
- `LAUNCH_QUALIFIED`
