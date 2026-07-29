# 05 下一阶段计划

## 1. 阶段命名说明

附件提出的工作标题为：

```text
B5.2 — B601 Structural Integration & Articulation Closure
```

截至 2026-07-29，仓库正式授权的近期 Gate 仍是 **B5.1R1 Phase 1**，不是 B5.2。为避免升级状态，本页采用两层命名：

- **立即执行层**：B5.1R1 Phase 1，按现有授权在隔离候选区完成 master skeleton 与 native rework；
- **后续路线层**：将 `B5.2` 作为工作包标题保留，只有 B5.1R1 退出条件满足并获得新人工授权后才能成为正式阶段。

## 2. 总体目标

不重新设计任务架构，而是关闭现有证据明确指出的四类缺口：

1. canonical datum 与主结构接口；
2. B601 原生 6R+1fixed+2P 运动链；
3. 收拢、锁紧、释放和失效互锁；
4. CAD→STEP→URDF→MJCF→USD 的数字线程。

## 3. Task 1：主结构接口重构

### 输入

- V2.2 Native canonical 108 文件只读副本；
- accepted URDF；
- B5.1 父 Gate；
- B5.1R1 Phase 0 测量与 H10 合同；
- 28 行接口 disposition ledger。

### 工作内容

- 建立 `MASTER_SKELETON_V2`；
- 使用 durable named planes/faces 和 occurrence transforms；
- 统一 canonical longitudinal datum；
- 重构 adapter、load spreader 与 saddle 安装链；
- 将 intended bolted lap、clearance、contact 和 unacceptable collision 分开；
- 为每一条 H10 记录生成原几何、替换几何、精确 BREP 和处置证据。

### 退出条件

- 父基线哈希零变化；
- reference containment 冷启动复核通过；
- 28/28 行都有唯一 replacement evidence；
- `UNACCEPTABLE_COLLISION=0`；
- 未经 H9 裁决的分支不被默认为已批准；
- 不产生材料、螺栓、载荷或强度的臆测值。

## 4. Task 2：B601 运动化

目标装配名：

```text
B601_ARTICULATED_ENGINEERING_ARM
```

### 要实现的对象

- 6 个 revolute 关节；
- 1 个 fixed 关节的具名对象；
- 2 个独立 prismatic 夹爪关节；
- 每个关节唯一 driver；
- 原生角度/行程 limit mate；
- q0、STOW、DEPLOY 和复位序列；
- 与 accepted URDF 的轴、符号、单位、零位和 FK 对拍。

### 验证顺序

1. 单关节可重复 mate smoke；
2. 2R 最小链；
3. 6R 全链；
4. 2P 零位与对称/独立运动；
5. T005-A：同一进程复位；
6. T005-B：关闭重开复位；
7. T005-C：独立进程复核；
8. 冻结的 20 位形集合与边界/非法位形；
9. q0→lift-off→deploy 连续序列。

### 退出条件

- 20 位形集合预先登记且逐项有 FK 误差；
- 非法限位和离轴输入被拒绝；
- reopen 不依赖隐藏、抑制或重新固定失败组件；
- 2P 与 6R 同时存在且互不覆盖；
- accepted URDF 字节不变。

## 5. Task 3：收拢机构闭环

### 对象

- elbow/main cradle；
- gripper/wrist cradle；
- 接触 pad；
- axial/lateral restraint；
- HDRM；
- release clearance；
- 失败互锁和地面维护回收路径。

### 必须先有的输入

- 批准的 STOW joint vector；
- `STOW_Z_LIMIT` 或明确的外部包络裁决；
- 接触材料、预紧、摩擦和允许载荷的来源；
- 发射与在轨操作载荷；
- adapter 和主结构的冻结几何。

### 退出条件

- 每个支承点明确约束的自由度和释放方向；
- 载荷不通过谐波/QDD 减速器作为发射主路径；
- nominal、单侧失效、双侧失效和维护状态都有互锁逻辑；
- 几何接触与物理资格分开报告；
- 无有效载荷输入时保持 `HOLD`，不运行装饰性 FEA。

## 6. Task 4：数字线程

```text
Native CAD
   ↓
STEP
   ↓
accepted URDF 对拍 + candidate URDF
   ↓
MJCF
   ↓
USD
```

### 交付要求

| 环节 | 必须携带 |
|---|---|
| CAD→STEP | 原生文件哈希、配置名、单位、坐标系、表示类型 |
| STEP→candidate URDF | accepted URDF 来源哈希、差异清单、visual/collision 分离 |
| URDF→MJCF | joint 类型、轴、限位、惯量、mesh 映射和转换日志 |
| MJCF→USD | frame convention、scale、articulation、碰撞层和材质层 |
| 仿真接入 | 复现命令、版本、场景哈希、失败记录和 Gate 边界 |

任何转换通过都只证明格式和合同，不证明全系统动力学或控制通过。

## 7. 推荐阶段序列

| 阶段 | 工作 | 允许进入的前提 | 退出状态 |
|---|---|---|---|
| P1 | B5.1R1 baseline containment | 已授权 | `PASS` 或 fail-closed `HOLD` |
| P2 | canonical skeleton + H10 重构 | P1 通过 | G2 可申请复审 |
| P3 | 6R+1fixed+2P 原生运动化 | durable datum 可用 | G3 可申请复审 |
| P4 | 收拢 restraint/HDRM | H9、STOW、物理输入齐备 | G4 可申请复审 |
| P5 | 连续净空 | G2/G3/G4 冻结 | G5 可申请复审 |
| P6 | 结构分析 | 载荷/材料/连接来源齐备 | G6 可申请复审 |
| P7 | 多格式数字线程 | 几何与运动链稳定 | G7 可申请复审 |
| P8 | 拟议 B5.2 终审 | G2–G7 证据齐备且获批 | 仍不得自动升级为制造/飞行 |

![项目路线图](./PROJECT_ROADMAP.svg)

下一页：[团队任务分配](./06_TEAM_TASK_ASSIGNMENT.md)

