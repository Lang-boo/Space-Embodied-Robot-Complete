# 03 B601 机械臂专项

## 1. 来源与权威分层

项目使用真实 reBot B601 vendor STEP 作为高保真几何来源，不把简化方块模型冒充 vendor 外形。与此同时，几何、运动学和质量属于不同权威：

| 层 | 权威对象 | 作用 | 禁止替代 |
|---|---|---|---|
| 运动学/动力学 | accepted `arm_b601_v1.urdf` | 连杆、关节、轴、限位、质量、CoM、惯量 | 不得由 CAD 装配或截图覆盖 |
| 外观几何 | reBot B601 vendor STEP | 真实壳体和零部件几何参考 | 不得提供动力学质量权威 |
| 原生 CAD | B5.0/B5.1/B5.1R1 隔离候选 | q0、接口、支承和未来运动化 | 未通过 Gate 前不是释放设计 |
| proxy | V2.3 kinematic proxy | 保守几何、格式和装配链验证 | 不得称为 vendor shell |
| mass surrogate | V2.3 mass surrogate | 复现质量数值并携带 URDF 属性 | 立方体几何不复现真实 CoM/惯量 |

vendor 几何登记为内部研究用途并带不再分发限制；新成员不得把源 STEP 直接外发。

## 2. accepted URDF

当前 accepted URDF 的现场复核结果：

- 10 links；
- 9 joints；
- 6 revolute；
- 1 fixed；
- 2 prismatic；
- 质量源小数：`4.6955559493429862 kg`；
- SHA-256：`1bc2b7483cd8025d08ba6eadfd9e1f3b0477121714e7cf4ddc1794d9e471c164`。

两处受控副本的哈希一致。该 URDF 是 B601 动力学质量和拓扑的唯一权威。它不等于实体称重，也不得与平台 BOM 质量重复相加。

## 3. 已完成的机械与数字资产

### 3.1 vendor 几何解析

- vendor STEP 已锁定版本和哈希；
- 顶层解析为 `Base / Link1..Link6 / Gripper` 八个语义组；
- 6 组完成直接配准，G05/G08 保留链推导精度限制；
- vendor 几何只作为几何参考，accepted URDF 继续控制运动学和质量。

### 3.2 q0 固定参考

B5.0 已生成并冷启动复核固定 q0 的原生 SolidWorks 参考装配、STEP、图纸和预览：

- 固定 q0 的几何与 URDF 登记变换一致；
- 8 个 link-local 几何件加 1 个零实体 skeleton；
- 顶层全部固定，没有保留关节自由度；
- Gate 只接受“固定 q0 工程几何参考”，不接受完整可动机构。

### 3.3 STOW 候选与航天器集成

- 真实 vendor 几何已经用于候选收拢族和支承设计；
- 候选时钟角、收拢向量和支承站位有机器证据；
- 这些向量仍为 `CANDIDATE_HOLD`；
- V2.2/V2.3 已建立航天器侧安装、支承和代理集成资产；
- 静态 staging 和局部检查不能替代完整原生运动装配。

### 3.4 V2.3 两类代理

V2.3 Stage 2 已建立：

- `B601_KINEMATIC_PROXY`：10 个保守 proxy 件及装配；
- `B601_MASS_SURROGATE`：10 个质量代理件及装配，质量和与 URDF 一致到数值容差。

但 HIFI 导入、三表示互斥装配、顶层集成和关闭重开验证均为 `HOLD`，Stage 2 总裁决为 `STAGE2_PARTIAL_HOLD`。

## 4. 尚未完成

### 4.1 完整原生运动装配

当前没有通过 Gate 的：

- 6R 原生驱动链；
- 唯一、可复位的关节驱动；
- 1 fixed 关节的具名原生对象；
- 原生角度限位 mate；
- 独立 2P 夹爪；
- 2P 零位和行程限位；
- q0、STOW、DEPLOY 间的可重复运动序列。

### 4.2 连续运动验证

B5.1 的 T005 在第一随机位形后的 mate rebuild 阶段失效。只读 reopen 恢复是诊断结果，没有工程验收信用。当前没有形成可接受的 20 位形验证集，也没有连续净空曲线。

### 4.3 收拢与结构

以下仍未资格化：

- elbow/main/gripper/wrist cradle 的最终物理定义；
- 接触材料、预紧、锁紧和释放；
- HDRM 型号与界面；
- 失效互锁与回收逻辑；
- 鞍座、适配器、连接和平台的结构响应；
- 发射载荷和在轨操作载荷。

## 5. 数字线程目标

目标数字线程是：

```text
原生 CAD
  → STEP 交换几何
  → accepted URDF 对拍 / candidate URDF 派生
  → MJCF
  → USD
  → MuJoCo / Isaac Sim / ROS 2 场景
```

规则：

1. accepted URDF 始终只读；
2. 新格式必须带来源哈希和坐标系映射；
3. candidate URDF 必须与 accepted URDF 分名、分目录；
4. proxy、collision、visual、mass 表示必须互斥且用途明确；
5. 格式导出成功不等于动力学、碰撞或控制 Gate 通过。

## 6. 新成员的首个可验收任务

机器人/CAD 新成员应优先复现：

1. accepted URDF 哈希和 6R+1fixed+2P 拓扑；
2. B5.1R1 基线锁和授权状态；
3. 一个可复位的单关节原生 mate 最小样例；
4. 与 URDF FK 的同一坐标/单位对拍；
5. 失败时保留原始日志和 `HOLD`，不扩展到整条链。

下一页：[B5.1 当前状态](./04_B51_STATUS.md)

