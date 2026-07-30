# SUMMARY —— Space Robotics Bench（SRB）检索锚点

> 本文件为外部项目（中国研究生未来飞行器创新大赛 / 12U CubeSat 服务星 + B601 六自由度机械臂）
> 的只读调研锚点，不修改本仓库任何其他文件。
> 仓库版本：`v0.0.6`（`pyproject.toml`），git HEAD `7528ff8`，上游 `https://github.com/AndrejOrsula/space_robotics_bench`。
> 对位缺口：**V4 VLA / 具身数据生成 · Isaac Sim 任务脚手架**。

---

## 1. 它解决什么

SRB 是一套建立在 **NVIDIA Isaac Sim 5.0 + Isaac Lab 2.2** 之上的空间机器人任务基准库，把"月面/火星/小行星/在轨"四类域统一抽象成同一套 Gymnasium 环境接口，支持大规模并行实例、程序化资产生成（SimForge/Blender）与域随机化。它的核心价值不是新的动力学求解器，而是**任务脚手架**：把"场景 + 机器人 + 动作组 + 观测/奖励/终止 + 事件随机化"拆成可组合的 `configclass` 配置层，换机器人、换末端执行器、换重力域只需改命令行参数。仓库内已有在轨域的完整链路：`_orbital` / `_orbital_manipulation` 模板、`debris_capture`（固定基座抓碎片）、`mobile_debris_capture`（自由飞行基座 + 臂抓翻滚碎片）、`rendezvous`、`solar_panel_assembly`。理论出处为 Orsula A., Geist M., Olivares-Mendez M., Martinez C., *"Space Robotics Bench: Robot Learning Beyond Earth"*, arXiv:2509.23328 (2025), DOI 10.48550/arXiv.2509.23328（见 `CITATION.cff`）。

---

## 2. 关键文件路径（均已实读核实）

| 相对路径 | 说明 |
| --- | --- |
| `srb/tasks/mobile_manipulation/mobile_debris_capture/task.py` | **与本项目场景最接近的任务**：自由飞行基座（VenusExpress）+ Franka 臂捕获翻滚碎片，含场景/事件/奖励全套。 |
| `srb/tasks/manipulation/debris_capture/task.py` | 固定基座版碎片捕获；`_compute_step_return()` 内写全了观测字典、抓取判据（接触力 > 5 N）、碎片速度惩罚、"碎片飞离 10 m 即终止"。 |
| `srb/tasks/manipulation/debris_capture/asset.py` | `select_debris()`：碎片资产三选一（PRIMITIVE 随机几何 / DATASET ProfilePeg / PROCEDURAL Cubesat），默认尺度 0.05 m。 |
| `srb/tasks/mobile_manipulation/_orbital_manipulation/task.py` | **在轨移动操作任务模板**，新任务应从此文件复制；观测已含 IMU、末端 FK、接触力矩阵。 |
| `srb/core/env/mobile_manipulation/orbital_manipulation/env.py` | 自由漂浮基座 + 臂的环境装配层；第 56–61 行显式声明 "Jacobian-based actions are currently not supported for free-floating manipulators" 并自动降级为关节位置增量动作。 |
| `srb/core/env/mobile/orbital/env.py` | 在轨环境基类：`Domain.ORBIT`、`env_rate=agent_rate=1/25 s`、复位时基座位姿/速度均匀随机（角速度 ±10 °/s）。 |
| `srb/core/action/term/mobile/thrust.py` | 推力器动作项：`ThrusterCfg(offset, direction, gimbal_limits, power)`，按力臂算力矩、烧燃料并实时改质量/惯量。可直接对位我方 RCS 建模。 |
| `srb/core/action/term/manipulation/differential_ik.py` 与 `srb/core/action/term/manipulation/osc.py` | 微分逆运动学与操作空间控制（OSC，含刚度/阻尼）动作项——**唯一接近阻抗控制的参考实现**，但仅对固定基座生效。 |
| `srb/assets/robot/mobile/spacecraft.py` | 航天器资产定义（ISS / Gateway / **Cubesat** / SatelliteMockup / VenusExpress / Starship / SuperHeavy），含各自 `frame_manipulator_mount`、`frame_payload_mount`、推力器阵列。 |
| `srb/assets/robot/manipulation/canadarm3.py` | 7R 空间臂资产范式：USD 路径 + 关节初值（角度制）+ `ImplicitActuatorCfg`（effort/velocity/stiffness/damping）+ IK 动作组 + 法兰/相机帧。B601 建模时按此模板照抄。 |
| `srb/core/env/common/base/env_cfg.py` | 全局环境配置基类：`seed/domain/gravity/num_envs/stack/env_rate/agent_rate`、PhysX 参数、机器人-末端-载荷的固定关节自动装配（`RobotAssemblerCfg`）。 |
| `srb/core/domain.py` | 域常数表：`ORBIT` 重力 0.0 m/s²、太阳辐照 1361 W/m²、色温 5778 K、点光源（角直径 0）。 |
| `srb/utils/math.py` | 数学约定入口：四元数 **wxyz**（`rpy_to_quat` 默认输入为**度**）、`rotmat_to_rot6d`（观测里旋转用 6D 表示）、帧变换封装。 |
| `srb/core/asset/common/frame.py` 与 `srb/core/asset/common/transform.py` | 帧定义只有两项：`prim_relpath` 与 `Transform{pos:(x,y,z), rot:(w,x,y,z)}`，默认 `rot=(1,0,0,0)`。 |
| `srb/__main__.py` | CLI 总入口（`srb agent zero/rand/teleop/ros/train/eval`），含遥操作循环、视频录制包装 `gymnasium.wrappers.RecordVideo`。 |
| `srb/interfaces/teleop/spacemouse.py` | 遥操作设备实现之一（同目录另有 `keyboard_omni.py` / `ros.py` / `haptic.py` / `combined.py` 多设备融合 + 力反馈）。 |
| `docs/src/contributing/new_tasks.md` | 官方"新增任务"四步法（复制模板 → 改场景/机器人/任务 → `srb agent zero|rand|teleop` 调试 → 接入工作流）。 |
| `docs/src/getting_started/install_native.md` | 原生安装步骤与版本锁：Isaac Sim 5.0、Isaac Lab 2.2、Blender 4.5 + SimForge、`ISAAC_SIM_PYTHON`。 |
| `hyperparams/skrl/ppo.yaml` | RL 超参样例（同级另有 `sb3/`、`sbx/`、`dreamerv3.yaml`，以及 `hyperparams/robomimic/bc.json` —— 但 robomimic 依赖在 `pyproject.toml` 中被注释为 TODO，未接线）。 |
| `tests/cli_agent_test.py` | 冒烟测试样例，可作为"环境能否跑通"的最小验证脚本参照。 |

---

## 3. 对本项目可复用什么（对位缺口）

### V4（VLA / 具身数据生成 · Isaac Sim 脚手架）—— 主要复用点，可用

1. **任务骨架直接复制**：把 `srb/tasks/mobile_manipulation/_orbital_manipulation/` 整目录复制为我方任务目录，按 `docs/src/contributing/new_tasks.md` 四步走。`mobile_debris_capture/task.py` 已把"自由飞行基座 + 6R 臂 + 翻滚目标"这套场景写完，是最省事的起点。
2. **翻滚目标初值只改一处**：`mobile_debris_capture/task.py` 的 `EventCfg.randomize_obj_state.params["velocity_range"]` 目前是 roll/pitch/yaw ∈ ±10 °/s、x ∈ (−2.0, −0.5) m/s。替换成我方锚点（碎片 3 °/s、卫星 1.39 °/s）即可复现 sim_10 / sim_12 的工况扫描口径。
3. **观测 schema 可直接当 VLA 输入契约**：`_compute_step_return()` 返回四组字典 `state / state_dyn / proprio / proprio_dyn`（末端-目标相对位姿 6D 旋转、接触力、关节归一化位置、IMU 线加速度/角速度）。`task_visual.py` 变体额外挂 RGB + 深度相机 —— 正是 VLA "视觉 + 本体感受 → 动作" 的标准输入面。
4. **抓取成功判据可直接搬**：`debris_capture/task.py` 中基于 `contact_force_matrix_end_effector` 的 `THRESHOLD_GRASP = 5.0`（N）+ `reward_grasp`，是"接触即抓住"的机器可判据，可作为我方九判据成功评估器中"接触/夹持"那一条的第三方对照实现。
5. **数据量靠并行**：`env.num_envs=N`（`srb/core/env/common/base/env_cfg.py`）+ `srb agent rand/teleop`；`srb/interfaces/teleop/` 提供键盘 / SpaceMouse / ROS 人工示教通道。注意：仓库只提供视频录制，不提供轨迹数据集落盘，示教数据写盘需自己补 wrapper（见 §7）。
6. **推力器建模可互证**：`srb/core/action/term/mobile/thrust.py` 的 `ThrustAction` 已实现"力臂 → 力矩 + 燃料消耗 → 质量/惯量在线更新"，可对位我方 sim_08「150 kg 碎片消旋需推力器」的执行器侧建模，作为独立实现旁证。

### V1（自由漂浮基座动力学 / 广义雅可比 GJM）—— **不能作为 GJM 互证源**

- 本仓库在自由漂浮基座下**明确禁用**了 Jacobian 类动作（`srb/core/env/mobile_manipulation/orbital_manipulation/env.py` L56–61），没有任何 GJM / 反作用零空间实现。
- 仅可作为**数值层面的第三方旁证**：用 PhysX 关节体求解器跑同一构型，比对"臂运动 → 基座姿态扰动"的量级（我方 sim_05 峰值 19.20°）。这是不同积分器 / 不同接触模型的定性对照，**不构成 e15 式的交叉求解器认证**，容差不能按 5% 门槛判。

### V2（接触捕获阻抗匹配层）—— 部分可参考

- `srb/core/action/term/manipulation/osc.py`（操作空间控制，含刚度/阻尼配置）是最接近阻抗控制的参考实现，但**只对固定基座生效**，自由漂浮下会被降级。
- 接触量测面可用：`ContactSensor.data.net_forces_w` 与 `force_matrix_w`（按 `filter_prim_paths_expr` 只过滤目标体），可给我方 `T_c` 接触窗口口径提供一个 PhysX 侧的对照读数。
- **仓库没有阻抗匹配 / 顺应性规划层**，V2 缺口不由本仓库填补。

### V3（ANCF 柔性帆板 / 交叉求解器）—— 无对应能力

- 全仓库无 ANCF、无浮动坐标法、无柔性多体；`solar_panel_assembly` 中的帆板是刚体装配对象（`srb/assets/object/solar_panel.py`）。e15 的 `REPEAT_ANCF_CERTIFICATION` 不可能靠本仓库解除。

### 12U 平台质量/惯量自底向上合成 —— 无对应能力

- 本仓库质量属性一律走 `MassPropertiesCfg(density=...)` 按体积估算（`Cubesat` 用 density=1000 kg/m³，ISS/Gateway/VenusExpress 用 1500 kg/m³），**纯占位量级**，不含部件级质量预算或惯量合成。不能替代 `20_engineering/stage1_spacecraft_layout/04_mass_inertia_budget/` 的自底向上工作。

---

## 4. 接口与输入格式

**它吃什么：**

- **资产格式 = USD / USDZ，不吃 URDF。** 全仓库 grep `urdf` 零命中；资产入口是 `UsdFileCfg(usd_path=...)`（见 `srb/assets/robot/manipulation/canadarm3.py`）或程序化生成 `SimforgeAssetCfg(assets=[simforge_foundry.X()])`（见 `srb/assets/robot/mobile/spacecraft.py` 的 `Cubesat`）。**若要接入我方 B601 URDF，必须先用 Isaac Sim 的 URDF Importer 离线转成 USD，仓库内没有 URDF 解析入口文件。**
- **配置格式 = Python `@configclass` 数据类 + Hydra 命令行覆盖**，不是 YAML 文件驱动。运行期覆盖写法：`srb agent teleop -e <task> env.domain=orbit env.num_envs=16 env.robot.manipulator=canadarm3+`。
- **资产二进制走 git submodule**：`.gitmodules` 指向 `assets/srb_assets`（`https://github.com/AndrejOrsula/srb_assets`）。**当前本地副本未检出该子模块**（`assets/` 下只有 `update.bash`），离线状态下 USD 资产缺失。

**坐标系与单位约定：**

- 单位：SI（m, kg, s, N, N·m）；角度在**配置层用度**（`deg_to_rad` / `rpy_to_quat(..., deg=True)`），**运行期一律弧度**。
- 姿态：四元数 **(w, x, y, z)**（`srb/core/asset/common/transform.py` 默认 `(1,0,0,0)`）；观测里旋转统一转 **6D 表示**（`rotmat_to_rot6d`，`srb/utils/math.py`）。
- 世界系：Isaac Sim 惯例 **Z 轴向上**，重力沿 −Z；`Domain.ORBIT` 时重力幅值 = 0.0（`srb/core/domain.py`）。
- 帧定义：一律"prim 相对路径 + 偏置变换"，例如 `frame_manipulator_mount = Frame(prim_relpath="cubesat", offset=Transform(pos=(0,0,0.05)))`。
- 时间：`env_rate` = 物理步长，`agent_rate` = 决策步长，`decimation = floor(agent_rate/env_rate)`。在轨移动操作默认 `1/150 s` / `1/50 s`；纯在轨任务 `1/25 s` / `1/25 s`。

---

## 5. 许可与使用边界

**判定：Apache-2.0 → 可复用并保留声明。**

补充事实（读文件所得，不改变上述判定）：本仓库为**双许可 `MIT OR Apache-2.0`**（根目录 `LICENSE-APACHE` + `LICENSE-MIT`，`pyproject.toml` 中 `license = { text = "MIT OR Apache-2.0" }`）；按本次判定走 Apache-2.0 分支即可。仓库贡献者创建的**资产**及 SimForge 程序化管线产物为 **CC0 1.0**；第三方来源资源另见 `docs/src/misc/attributions.md`。

| 允许 | 禁止 |
| --- | --- |
| 复制/修改源码进我方仓库（如 `80_third_party/` 或派生任务目录），保留 Apache-2.0 许可证全文 + 版权声明 | 删除或篡改 `LICENSE-APACHE` / 版权头 / NOTICE 类声明 |
| 基于 `_orbital_manipulation` 模板派生我方任务并发布，只需在修改文件中标注"已修改" | 使用 "Space Robotics Bench" 名称、作者姓名或商标为我方成果背书 |
| 论文中引用其方法与代码（引 arXiv:2509.23328） | 把其代码结果当作我方独立实现的"交叉验证"而不注明同源 |
| 复用 CC0 资产（贡献者创建的 + SimForge 产物） | 未核 `docs/src/misc/attributions.md` 就转发第三方资产（其许可可能更严） |
| 借鉴其奖励 / 终止 / 观测 schema 设计 | 把其占位密度质量（1000 / 1500 kg/m³）当作我方 12U 质量惯量依据 |

---

## 6. 上手最小路径（从零到跑通一个在轨捕获例子）

> 前置硬约束：**Linux（Ubuntu 22.04/24.04）+ NVIDIA RTX 显卡（驱动 >=535, <=575）+ ≥16 GB RAM / ≥12 GB VRAM / 32 GB 磁盘**（`docs/src/getting_started/requirements.md`）。Windows 未获官方支持——本机 Win11 环境**不能直接跑**，需 WSL2 / Linux 主机，或用根目录 `Dockerfile` / `.devcontainer/`。

1. **取全量代码与资产**：`git clone --recurse-submodules ...`；已克隆的补 `git submodule update --init assets/srb_assets`（当前本地副本缺此子模块）。
2. **装 Isaac Sim 5.0**：`./scripts/install_isaacsim.bash "$HOME/isaac-sim"`，并把 `ISAAC_SIM_PYTHON` 指向 `$HOME/isaac-sim/python.sh`。
3. **装 Isaac Lab 2.2**：`./scripts/install_isaaclab.bash "$HOME/isaaclab"`。
4. **装 Blender 4.5 + SimForge**（程序化资产必需）：按 `docs/src/getting_started/install_native.md` 第 4 节装 Blender，并在其内置 Python 3.11 里 `pip install simforge[assets]`。
5. **装 SRB 本体**：`"$ISAAC_SIM_PYTHON" -m pip install --editable .[all]`，再跑 `./scripts/setup_cli.bash` 让 `srb` 命令可用（Python 必须 `==3.11.*`）。
6. **跑最小例子并确认在轨场景**：

   ```bash
   srb ls                                   # 列出资产/动作组/环境，确认 _orbital_manipulation 已注册
   srb agent zero -e _orbital_manipulation env.robot.mobile_base=gateway env.robot.manipulator=canadarm3+
   srb agent rand -e mobile_debris_capture env.num_envs=4 env.debug_vis=true
   ```

   跑通后再复制模板派生我方 12U + B601 任务。

---

## 7. 已知限制（与本项目场景的差距）

1. **自由漂浮下无广义雅可比 / 无反作用零空间**：`srb/core/env/mobile_manipulation/orbital_manipulation/env.py` 显式把 IK 与 OSC 动作组降级为关节位置增量。V1 缺口无解。
2. **无柔性多体（ANCF / 浮动坐标法）**：帆板一律刚体，无法参与 e15 的交叉求解器认证。V3 缺口无解。
3. **质量惯量为密度占位**：`MassPropertiesCfg(density=1000/1500)`，非部件级预算；不可用于 12U 平台质量 / 惯量的自底向上依据。
4. **接触是 PhysX 刚体接触，非柔顺 / 阻抗层**：无接触带宽 `T_c` 半正弦冲量模型、无阻抗匹配律；只能提供接触力读数与"力超阈值即抓住"的粗判据。
5. **没有示教数据集落盘**：CLI 只有 `--video`（`gymnasium.wrappers.RecordVideo`）；`hyperparams/robomimic/*.json` 在，但 `pyproject.toml` 里 robomimic 依赖被注释成 TODO，`srb/integrations/` 下只有 dreamer / sb3 / sbx / skrl 四个 RL 后端，**无 BC / VLA 训练链、无轨迹文件写盘**。要做 VLA 数据生成必须自己补 recorder。
6. **不吃 URDF**：需离线转 USD，增加 B601 模型接入成本，且转换后关节 / 惯量是否与我方 URDF 一致需单独核验。
7. **平台限制**：官方只支持 Linux + NVIDIA RTX；Win11 本机不可直接运行。
8. **轨道力学被简化掉**：`Domain.ORBIT` 只是"重力 = 0 + 星空天穹 + 1361 W/m² 点光源"，**没有轨道动力学、没有 Clohessy–Wiltshire 相对运动、没有 J2 / 重力梯度力矩**；不能替代我方轨道级分析。
9. **本地副本资产缺失**：`assets/srb_assets` 子模块未检出，当前目录下无法离线加载 USD 资产。
10. **精度定位**：这是**学习任务基准**，不是动力学认证工具。任何从本仓库跑出的数字都不得直接写进我方 `*_gate_check.json` 作为科学结论；只能作为独立实现的定性 / 量级旁证，并须注明同源与求解器差异。