# 机械与实体平台范围审计

**日期：** 2026-07-30  
**模式：** 当前机械 Gate 与冻结资产只读审计  
**状态：** `MECHANICAL_SCOPE_AUDIT_COMPLETE_WITH_PHYSICAL_BLOCKERS`

## 1. 最高可信结论

> 项目已经形成受保护的原生 CAD 基线、可追溯的 B601 数字模型真值和接口候选开发链，但尚未形成完成物理闭环、满足发射包络并经过结构与运动学资格验证的 12U 在轨服务实体平台。

## 2. 机械资产状态

| 对象 | 当前机器状态 | 可写入事实 | 结论上限 |
|---|---|---|---|
| V2.0 | `V2_SYSTEM_MECHANICAL_CAD_COMPLETE_WITH_PHYSICAL_LIMITATIONS`；20/20；`PENDING_HUMAN_REVIEW` | 48 SLDPRT + 9 SLDASM，共 57 个；57/57 在 V2.1 入口保持封印完整 | 历史系统机械 CAD 原型，不是物理、制造或飞行定型 |
| V2.1 | `B4_1_ACCEPTANCE_HOLD` | 51 SLDPRT + 9 SLDASM；6 PASS / 17 HOLD / 0 FAIL | 已构建但未发布的语义参考 CAD |
| 旧 V2.2 | `V2_2_L1_FUNCTIONAL_GEOMETRY_BUILT_PASS` | 91 SLDPRT + 11 SLDASM；L1 PASS、L2 PARTIAL、L3 未启动、L4 未授权 | 功能几何和状态表达，不是工程释放 |
| V2.2_NATIVE | `NATIVE01_PHASE1_BUILT_PASS`；下一阶段未授权 | 55 SLDPRT + 8 SLDASM + 2 SLDDRW；N1–N13 通过 | 当前 B5.1/B5.1R1 的只读 canonical donor |
| B5.0 | `PARTIAL_ACCEPTANCE_WITH_EXPLICIT_HOLDS` | 固定 q0 原生参考和基座参考包络被有限接受 | 只能称固定 q0 几何参考 |
| B5.1 | `B51_REVISE_INTERFACE_COLLISION` | G0 PASS；G1 HOLD；G2 FAIL；G3/G4 HOLD；G5/G6 未运行 | 接口碰撞返修候选 |
| B5.1R1 Phase 1 | `AUTHORIZED_WITH_FAIL_CLOSED_CONDITIONS` | Stage A 原生参考几何同会话回读通过 | 最终骨架、原生可动装配与运动验收仍未完成 |

当前 canonical native donor 为：

`Space_Embodied_Robot_CAD_V2_2_NATIVE/Assembly/Space_Embodied_Service_Spacecraft_V2_2.SLDASM`

- 顶装 SHA-256：`30C09B50A0D2967EC1F48050CAAC34D12A43565C44978D54E3785595202DEF7A`
- 冻结清单：108/108 匹配；
- “108”是冻结包文件总数，不是 108 个原生 CAD 文件；
- 该供体保持只读，不代表物理平台工程释放。

## 3. B601 accepted 数字真值

accepted URDF：

- SHA-256：`1BC2B7483CD8025D08BA6EADFD9E1F3B0477121714E7CF4DDC1794D9E471C164`
- 10 links / 9 joints；
- 6 revolute + 1 fixed + 2 independent prismatic；
- accepted hybrid URDF 数字模型质量：`4.6955559493429862 kg`；
- 两个夹爪 P 关节行程：各 `0–0.0715 m`；
- 三份受控 URDF 副本哈希一致。

该质量只能称为“accepted hybrid URDF 数字质量模型”。实物称重仍是待办，不能把 4.6956 kg 加入物理 BOM。

## 4. 固定 q0 参考与接口包络

B5.0 固定 q0 参考包括：

- 8 个 link-local 原生几何零件；
- 1 个零实体 Master Skeleton；
- 9 个全部固定的顶层组件；
- STEP 共 388 solids；
- 最大包围盒误差 0.004305 mm；
- 无任何保留关节自由度；
- G05、G08 仍为 `CHAIN_DERIVED_HOLD`。

基座参考包络：

- 上法兰：160 × 160 × 15 mm；
- 扩散板：160 × 160 × 12 mm；
- 中央 boss：Ø100 × 15 mm；
- 动力学模型安装轨：X=185.25 mm；
- 显示 CAD 安装轨：X=198.0 mm；
- 两轨差：12.75 mm。

这些是参考几何，不包含孔、螺栓、销、材料、公差或物理连接资格。

## 5. B5.1 与 B5.1R1 当前边界

### B5.1

三个独立 STEP 候选通过本体有效性、边界和零公共体积检查：

- `B51_BRIDGE_ADAPTER.step`
- `B51_G07_MAIN_SADDLE.step`
- `B51_G08_GRIP_SADDLE.step`

但 H10 仍有 28 条未闭合：

- 8 条不可接受碰撞；
- 20 条待证明的预期螺栓搭接。

本地 0 mm³ 公共体积不能升级为整星接口闭合。T005 未取得完整 6R 运行信用；2P、原生限位 Mate、零位标定、连续间隙和结构分析均未完成。

### B5.1R1 最新状态

机器状态：

`INTERMEDIATE_GATE_PARTIAL_PASS_STAGE_A_NATIVE_REFERENCE_GEOMETRY_PASS_FINAL_MASTER_SKELETON_HOLD`

已证实：

- 4 mm 差异来自旧截面/层基准传播，而非整体刚体平移；
- 3 mm 是可拆面板层关系，不是垫片指令，也无主承力信用；
- Stage A 参考几何具有 16/16 命名特征、3 个配置、0 实体、0 外部引用；
- 10 links / 9 joints / 6R+1F+2P 离线合同与 URDF 映射一致。

仍未完成：

- 最终 Master Skeleton 不存在；
- Stage B 为 `FAIL_CLOSED_COORDINATE_API_HANG`；
- 原生 carrier 零件 0/10；
- 原生 carrier 装配不存在；
- 原生可动 B601 装配不存在；
- B5.1R1 整星顶装不存在；
- H10 为 0/28；
- T005-A/B/C 全部 `NOT_RUN`；
- Adapter A/B/C 尚无 downselect；
- G07/G08 无原生自由度与接触实体；
- H9 为 `HUMAN_DECISION_REQUIRED`。

## 6. 收拢、包络与物理 BOM

O13 候选：

- clock=25°；
- $q=[145.572,-168.0,-57.0,-41.143,-20.954,-3.0]^\circ$；
- 横向最大绝对值 107.87 mm ≤ 113.15 mm；
- 可动结构局部间隙 15.56 mm；
- 最大 Z=359.02 mm；
- 高出当前项目母线顶面 245.87 mm；
- 状态 `CANDIDATE_HOLD`；
- 未发布连续收拢轨迹，也未完成全路径扫掠。

控制性负结果：

- 太阳翼收拢包宽 238.3 mm > 226.3 mm；
- 翼根机构宽度下界 302.3 mm；
- 收拢 Z 上限 `UNKNOWN`；
- 外部 CDS/部署器合规 `UNSOURCED_BLOCKED`。

当前 BOM：

- 20 个有效条目，跨 9 个子系统；
- 20 个物理 `mass_kg` 全部为 `PLACEHOLDER`；
- 4.6955559493429862 kg 只保存在 `model_only_reference`；
- 24.0 kg 与 29.8955559493429862 kg 是明确排除的历史/审计值；
- 总质量、余量、质心和惯量当前均不可计算；
- 反作用轮 `momentum_capacity_Nms` 与 `max_torque_Nm` 均缺产品数据。

## 7. 机械研究子问题

> 如何在严格保持几何、运动学、数字质量和物理证据权威分离的条件下，将 B601 与 12U 级服务航天器集成为同时满足发射收拢、在轨展开、接触操作和动力学耦合需求的可验证实体平台？

分解为：

1. 如何把 accepted URDF 的 10-link/9-joint 拓扑转化为可复位、可限位、可冷重开的原生 6R+1F+2P 装配？
2. 如何用命名主结构面建立接口和载荷路径，避免把可拆面板或零距离误判为连接？
3. 如何联合求解太阳翼、B601、HDRM、线束和部署器的三维收拢包络与连续释放路径？
4. 如何区分允许接触、预期螺栓搭接和不可接受碰撞，并逐条关闭 H10 的 28 项？
5. 如何从限定硬件和数据表建立可加和的物理 BOM、质量、质心、惯量和轮组资源预算？
6. 如何建立覆盖操作、急停、捕获瞬态、发射锁定和地面处理的六维根部载荷集合？
7. 哪些机械 Gate 是动力学、接触、控制和自主任务研究的正式入口条件？

## 8. 建议的机械 Gate 顺序

1. 在新授权下完成单坐标 `InsertCoordinateSystem` 诊断；
2. 建立最终 Master Skeleton 与 10 个原生 carrier；
3. 裁决 H9，并完成 Adapter A/B/C 的有证据 downselect；
4. 构建 G07/G08 接触、锁紧和释放实体；
5. 逐条关闭 H10 的 28 项；
6. 执行 T005-A/B/C；
7. 冻结 G4 接触/释放架构后运行连续间隙；
8. 获得材料、连接、预紧、六维载荷和部署器边界后，再进入 FEA、模态与物理质量闭环。

## 9. 报告禁止升级的措辞

| 禁止写法 | 允许写法 |
|---|---|
| 12U 平台已经设计完成 | 已形成 12U 级数字构型与接口研究基线，物理配置仍受包络和来源证据约束 |
| 整星满足 12U/CDS 部署器要求 | 当前母线包络存在负结果，外部部署器合规尚未绑定 |
| 机械臂质量为 4.6956 kg | accepted URDF 数字模型质量为 4.6956 kg，实物质量待称重/数据表确认 |
| B5.1 接口已消除干涉 | 三个局部候选通过自身几何检查，但 H10 仍为 0/28 |
| 原生可动机械臂已经完成 | 已完成固定 q0 参考、离线拓扑映射和 Stage A 参考几何；原生可动装配尚不存在 |
| O13 是发射收拢状态 | O13 是横向指标较好的候选向量，仍为 `CANDIDATE_HOLD` |
| 结构载荷、刚度和模态满足要求 | 载荷、刚度、首阶模态要求和 FEA 边界尚未释放 |
| 具备制造/发射/飞行资格 | 保留 `NOT_MANUFACTURING_READY / NO_LAUNCH_QUALIFICATION / NOT_FLIGHT_READY` |
