# 轨道 B：仿真资产与工程组织约定

## 1. 审计边界

- 只读语料：
  - `F:/space_robotics_references/spaceros_demos`
  - `F:/space_robotics_references/space_robotics_bench`
- 两个仓库均先读取各自 `SUMMARY.md`，再用当前工作树交叉核对。
- 本文只提炼目录、坐标、单位、启动和资产治理规范；没有复制源码、URDF、配置、网格或上游数值。
- `spaceros_demos` 审计提交：`c5e4784255bc1866af15cc2bf1136ba5ef6950e3`。
- `space_robotics_bench/assets/srb_assets` 审计提交：`6b544013684996bb2649934e4a1f5a65f7a63394`。

## 2. Space ROS demos：可迁移的组织规范

### 2.1 建议采用的职责分层

| 层级 | 上游观察 | 轨道 B 的重写约定 |
|---|---|---|
| `description` | 模型拓扑、网格、控制接口分区 | `sim_assets/description/` 只保存本项目权威拓扑及其派生资源 |
| `sim/world` | 世界、场景模型、启动、控制配置分区 | `sim_assets/worlds/` 与 `sim_assets/scenes/` 不混入结构基线参数 |
| `planning` | 规划语义、关节限制、求解器配置独立 | 规划限制必须引用已冻结的关节与坐标契约 |
| `demo/task` | 业务节点通过主题、动作或服务驱动 | 竞赛流程逻辑不得嵌入几何或场景文件 |
| `external solver bridge` | 求解器工程与 ROS 适配层分离 | GJM/自由漂浮动力学求解器与可视化桥分别版本化 |

复杂机器人描述宜采用“顶层组合 + 属性/惯量 + 分组件宏 + 仿真专用控制块”的职责拆分。配置应按控制器、关节限制、初始位形、运动学、可视化和外部求解器参数分开保存；不能以一个大配置文件同时承担这些角色。

### 2.2 启动与时间契约

- 启动依赖应由事件完成关系驱动，次序为：世界与状态发布 → 实体生成 → 硬件/状态接口 → 业务控制器。
- 仿真时间必须显式桥接，并要求所有业务节点使用同一仿真时钟。
- 世界、机器人描述、控制器和任务节点必须能分别启动和诊断。
- 容器可按“仿真/GUI”和“规划/业务客户端”拆分，但镜像、ROS 发行版和外部依赖提交必须锁定。

### 2.3 必须补建的本项目测试

上游当前能证明的是静态检查和逐演示容器构建；没有证明 URDF 展开、动力学正确性、启动烟测或端到端任务回归。因此轨道 B 不能继承“测试充分”的结论，应独立增加：

1. 描述文件展开与语法检查；
2. 权威模型与派生格式的一致性检查；
3. 控制器名称、关节集合和接口一致性检查；
4. 启动烟测与仿真时钟检查；
5. 坐标、单位、质量和惯量契约检查；
6. 自由漂浮基座与固定基座场景的显式隔离；
7. 装配接触、退出路径和失败恢复的场景级回归。

### 2.4 不可迁移边界

- Canadarm/Curiosity 的几何、质量、惯量、关节限制、控制增益和场景数值不是 12U/B601 的数据源。
- 上游 Canadarm 示例为固定世界关节；零重力环境不等于自由漂浮航天器动力学。
- URDF/xacro 与 SDF 并存但未见自动一致性验证。本项目必须指定唯一权威模型，其他格式只能由它派生。
- 仓库没有提供 12U 包络、质量预算、发射锁、柔性体或捕获接触的合格证据。
- 上游包许可证存在 Apache-2.0、GPL、BSD 与未闭合项，不能按仓库根许可证整体复用。

主要证据路径：

- `spaceros_demos/README.md`
- `spaceros_demos/.github/workflows/docker-image.yml`
- `spaceros_demos/canadarm2/`
- `spaceros_demos/curiosity_rover/`
- `spaceros_demos/ros_trick/`

## 3. Space Robotics Bench：USD 资产清点

`SUMMARY.md` 所述“资产子模块未检出”已经过时；当前子模块存在且工作树干净。

### 3.1 数量与分组

| 根类别 | USD 数量 | 子类 |
|---|---:|---|
| `object/` | 59 | 通用物件、螺栓螺母、孔销、岩石、铲具 |
| `robot/` | 33 | 飞行器、夹爪、着陆器、足式、机械臂、巡视器、螺丝刀、航天器 |
| `scenery/` | 2 | LunaLab、Oberpfaffenhofen 场地 |
| **合计** | **94** | 83 个 USDZ，11 个 USDC |

轨道 B 的候选用途：

| 候选资产族 | 可用目的 | 禁止提升为 |
|---|---|---|
| `peg_in_hole` | 捕获/导向接触场景原型 | B601 接口尺寸或容差 |
| `bolt_and_nut`、螺丝刀 | AIT/在轨装配交互原型 | 飞行紧固件规格或力矩 |
| `solar_panel` | 视觉与场景组织测试 | 本平台太阳翼包络、质量或惯量 |
| 夹爪、机械臂 | USD 层级和末端工具组织参考 | B601 运动学或动力学参数 |
| Satellite Mockup、Gateway、ISS 等 | 在轨视觉背景与相机场景 | 12U 结构几何 |

仓库中的 `Cubesat` 是程序化占位资产，不是 `srb_assets` 中可复用的 12U USD。因此本地没有可直接采用的 12U 结构 USD。

### 3.2 资产组织约定

- 顶层按 `object / robot / scenery / skydome` 切分，功能分类与文件格式分离。
- 场景中的 prim 名与磁盘资产名分开管理。
- 功能帧用“相对 prim 路径 + 位姿偏置”表达。
- 多刚体/关节资产常采用主层加 `SubUSDs`、碰撞和材质子层；单体物件多为单一主层加纹理。
- USDZ 应作为一个不可拆散的发布单元加载。`scoop_custom2` 与 `scoop_custom3` 的内部主层重名但内容不同，解包到同一目录会产生覆盖风险。
- 裸 USDC 没有 USDZ 打包边界；迁移前必须解析其引用闭包。

### 3.3 坐标与单位契约

当前运行时可确认：

- stage 为 Z-up；
- `metersPerUnit = 1.0`；
- 四元数顺序为 `(w, x, y, z)`；
- RPY 顺序为 roll-pitch-yaw，辅助配置入口默认以度输入；
- 关节配置通常在运行前由度转换为弧度。

仍需保持 `UNSOURCED_BLOCKED`：

- 当前机器没有完成 OpenUSD 语义级 composed-stage 验证；
- 3 个根层未检测到显式 `metersPerUnit` token；
- 各机器人前向轴和统一 handedness 未全局声明；
- 根层未检测到 `kilogramsPerUnit`，质量/惯量可能由上层配置注入。

因此任何 SRB 资产进入轨道 B 前，必须生成独立的坐标与单位适配清单；其仿真密度、质量或惯量不得写入 `BOM_12U.yaml`、GJM 或角动量预算。

主要证据路径：

- `space_robotics_bench/.gitmodules`
- `space_robotics_bench/assets/srb_assets/`
- `space_robotics_bench/apps/srb.barebones.kit`
- `space_robotics_bench/srb/utils/math.py`
- `space_robotics_bench/srb/utils/path.py`
- `space_robotics_bench/docs/src/misc/attributions.md`

## 4. 许可证与入库规则

1. Space ROS demos 只允许重写抽象组织逻辑；不得复制源码、URDF、网格、配置或数值。
2. SRB 父仓库的软件许可证不覆盖全部第三方资产；资产必须逐文件核验原始许可证和署名要求。
3. 明确为 CC0、Apache-2.0 或 CC BY-SA 的资产仍需在资产清单中记录各自条件；来源仅列出但许可证不明确的资产不得重新分发。
4. 本轮没有向 `sim_assets/` 复制任何上游文件。

## 5. 对下游的约束

- GJM 与角动量预算只能读取本项目冻结的质量、惯量、关节和坐标契约，不能从演示资产反推结构参数。
- 固定基座演示不得作为自由漂浮耦合验证。
- USD 资产进入装配仿真前必须完成单位、前向轴、功能帧、碰撞近似和许可证五项审查。
- 在上述审查完成前，资产状态只能是“可评估候选”，不能是“可复用飞行基线”。
