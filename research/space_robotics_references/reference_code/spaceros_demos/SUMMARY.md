# SUMMARY — space-ros/demos（Space ROS 演示集）检索锚点

> 由只读探查生成，仅作检索用途；下列路径均已实际打开核实。
> 仓库根：`F:/space_robotics_references/spaceros_demos`（上游 `space-ros/demos`，HEAD `c5e4784`），许可 Apache-2.0。

---

## 1. 它解决什么

这是 Space ROS 官方演示集，把「大型空间机械臂 / 星表巡视器」的 **URDF 描述 → Gazebo(gz-sim) 仿真 → ros2_control 驱动 → MoveIt2 规划 → 一键 Docker 复现** 整条工程链做成了可运行的参考实现。核心资产是 SSRMS（Canadarm2）的 7 自由度 URDF 与配套 MoveIt/控制配置，其连杆质量与惯量张量出自 Nguyen, Phung Khac & Peter C. Hughes, "Teleoperation: from the space shuttle to the space station", Progress in Astronautics and Aeronautics 161 (1994): 353（见 URDF 文件头注释，坐标帧对应该论文 Fig. 13）。

第二块核心资产在 `ros_trick/`：NASA Space ROS Sim Summer Sprint Challenge 参赛作品（作者 Blazej Fiderek / xfiderek，2024），用 NASA **Trick** 仿真框架 + **RBDL** 的铰接体算法（ABA）在**零重力**下积分 SSRMS 正向动力学，并通过自研 `ros_trick_bridge` / `trick_ros2_control` 把外部求解器接进 ros2_control 与 MoveIt2。

它**不**解决：自由漂浮基座动力学、接触/捕获、柔性体。全仓库无任何柔性多体或碰撞动力学实现（详见 §7）。

---

## 2. 关键文件路径

| 相对路径 | 说明 |
|---|---|
| `canadarm2/canadarm_description/models/urdf/SSRMS_Canadarm2.urdf.xacro` | **最核心资产**。7R SSRMS 完整 URDF：8 连杆 + 7 revolute 关节（`Base_Joint`/`Shoulder_Roll`/`Shoulder_Yaw`/`Elbow_Pitch`/`Wrist_Pitch`/`Wrist_Yaw`/`Wrist_Roll`），带论文级质量惯量与力矩/速度限位。 |
| `ros_trick/ros_src/trick_canadarm_moveit_config/config/SSRMS_Canadarm2.urdf.xacro` | 同一模型的**已展开纯 URDF 版本**（仅首 4 行是 xacro 标签，其余全是硬编码数值）。离线解析惯量数据用这份，不必装 xacro。 |
| `canadarm2/canadarm_description/models/model.sdf` | 同一臂的 SDF 版本（gz-sim 原生格式），可与 URDF 互为数值对照核验。 |
| `canadarm2/canadarm_description/models/urdf/SSRMS_Canadarm2.gazebo.xacro` | ros2_control `<hardware>` 块（`gz_ros2_control/GazeboSimSystem`）+ 每关节 position/velocity/effort 接口声明；`command_interface` 由宏参数在 position/effort 间切换。 |
| `canadarm2/canadarm_description/models/config/canadarm_control.yaml` | 控制器管理器配置：`JointTrajectoryController`（位置指令）与 `effort_controllers/JointGroupPositionController`（逐关节 PID，p=50 / i=100 / d=2000），update_rate 100 Hz。 |
| `canadarm2/canadarm_gazebo/worlds/simple.world` | 轨道场景：`<gravity>0 0 0</gravity>`，`max_step_size` 0.01 s，`real_time_update_rate` 100。零重力世界的最小模板。 |
| `canadarm2/canadarm_gazebo/launch/canadarm.launch.py` | 完整启动编排：xacro 处理 → robot_state_publisher → gz spawn → 用 `RegisterEventHandler(OnProcessExit(...))` 链式加载 broadcaster/controller → ros_gz `/clock` 桥。 |
| `canadarm2/canadarm_demo/nodes/move_arm` | 最小控制节点（Python，无扩展名可执行）：三个 `std_srvs/Empty` 服务向 `/canadarm_joint_trajectory_controller/joint_trajectory` 发布 `JointTrajectory`。 |
| `canadarm2/canadarm_moveit_config/config/SSRMS_Canadarm2.srdf` | MoveIt 语义：规划组 `canadarm`、命名位形 `home`、末端 `EE_SSRMS`、虚拟关节 `world_joint`（**fixed**）、相邻连杆碰撞禁用表。 |
| `canadarm2/canadarm_moveit_config/config/joint_limits.yaml` | 逐关节 `max_velocity = 0.0698132 rad/s`（= 4.0 °/s），默认速度/加速度缩放 0.1。 |
| `canadarm2/canadarm_moveit_config/config/kinematics.yaml` | IK 求解器 = `kdl_kinematics_plugin/KDLKinematicsPlugin`（数值 IK，7-DOF 冗余臂无解析解）。 |
| `ros_trick/trick_src/SIM_trick_canadarm/models/manipulator/manipulator.cc` | **动力学参考实现**。`RigidBodyDynamics::Addons::URDFReadFromFile(..., false)` 载入 URDF → `rbdl_model.gravity = Vector3d::Zero()` → `RigidBodyDynamics::ForwardDynamics()`（ABA）；含 Stribeck 摩擦闭式实现。 |
| `ros_trick/trick_src/SIM_trick_canadarm/models/manipulator/manipulator.hh` | `Manip` 类接口：`NDOF=7`，`q/q_dot/q_dotdot/input_torque/friction_torque/applied_torque` 数组带 Trick 单位注记（rad、rad/s、N·m）。 |
| `ros_trick/trick_src/SIM_trick_canadarm/S_define` | Trick 积分回路：`IntegLoop armIntegLoop(0.01)` + `Runge_Kutta_4`，状态维数 `2*NDOF = 14`。即 100 Hz RK4。 |
| `ros_trick/ros_src/trick_canadarm_moveit_config/config/SSRMS_Canadarm2.ros2_control.xacro` | **外部求解器绑定范式**：每个关节每个 state/command interface 用 `<param name="state_interface/position/trick_variable_name">CanadarmManip.manip.q[0]</param>` 显式映射到求解器变量名。 |
| `ros_trick/ros_src/trick_ros2_control/src/trick_system.cpp` | 上述绑定的 C++ 实现（`hardware_interface::SystemInterface` 派生，TCP socket 连求解器，带重连与实时缓冲）。 |
| `ros_trick/ros_src/ros_trick_bridge/ros_trick_bridge/trick_variable_server_client.py` | Python 侧变量服务器客户端（socket + 后台线程 + `freeze_sim`/`unfreeze_sim`），任意外部仿真器接 ROS 2 的模板。 |
| `ros_trick/ros_src/ros_trick_bridge/params/ros_trick_bridge_example_params.yaml` | 桥参数模板：`sim_directory` / `sim_inputfile` / `sim_executable` / `clock_publish_period`。 |
| `curiosity_rover/curiosity_description/models/urdf/macros.xacro` | `cylinder_inertia` / `box_inertia` / `sphere_inertia` 参数化惯量宏（闭式公式直接写在 xacro 表达式里）。 |

---

## 3. 对本项目可复用什么

按缺口逐条对位，**只写确实能落地的**。

### V1 自由漂浮基座 + GJM 独立互证 —— 可用，但需一处改动
- `manipulator.cc:20` 的 `URDFReadFromFile(path, &rbdl_model, false)`，第三参数即 RBDL 的 `floating_base`。**改成 `true`，RBDL 会在根部自动插入 6-DOF 浮动关节**，`q_size` 变为 6+n。这就得到一条与我们 sim_05/sim_11 完全独立的第三方求解器路径（RBDL 走 Featherstone ABA，我们走自研树形多体），可直接对拍。
- 更保守的第一步（零改动）：把我们的自由漂浮模型基座质量/惯量置为极大以退化到固定基座极限，再与 `manipulator.cc` 现成的 `ForwardDynamics()` 逐位比对。先跑通这条，再上浮动基座。
- RBDL 本身不提供 GJM（广义雅可比）。GJM 仍须自己写，但可用 RBDL 的 `CalcPointJacobian` + 动量守恒约束数值验证。**本仓库提供的是求解器接入方式，不是 GJM 公式。**
- `S_define` 的 `IntegLoop(0.01) + Runge_Kutta_4 + 2*NDOF` 可直接抄成对拍脚本的积分器基线（100 Hz RK4），避免"两边步长不同导致差异"的伪结论。

### V2 接触捕获阻抗匹配层 —— **基本不可用**
- 全仓库无接触模型、无夹爪、无碰撞求解。`EE_SSRMS` 只是一根刚性末端连杆。
- 唯一沾边的是 `manipulator.cc` 第 65–70 行的 Stribeck 关节摩擦（关节侧耗散项的一种参数化写法），以及 `canadarm_control.yaml` 已跑通的 effort 命令链路（阻抗控制需要 effort 接口）。
- **不要**把这里的任何东西当作阻抗匹配的参考实现引用。

### V3 ANCF 柔性帆板交叉求解器 —— **完全不可用**
- 无柔性体、无 ANCF/FFR/浮动坐标法、无帆板。e15 的 `REPEAT_ANCF_CERTIFICATION`（最大差 5.64%）无法从本仓库取得任何证据。

### 12U 平台质量/惯量自底向上合成 —— 方法可用，数据不可用
- `curiosity_rover/curiosity_description/models/urdf/macros.xacro` 的三个惯量宏是标准做法：把 12U 各模块（结构板、电池、飞轮组、B601 安装座）按 box/cylinder 建模，在 xacro 里只写质量与尺寸，惯量由闭式公式自动生成，装配层再用平行轴定理求和。这是可直接照搬的**自底向上合成脚手架**，用来替换现在的拍脑袋值。
- SSRMS 自身数值（总质量约 1505 kg、臂展约 15.5 m、关节力矩上限 2332 N·m）与 12U 尺度差约两个量级，**只能作量纲合理性检查，不能作参数来源**。

### V4 VLA / Isaac Sim 数据生成脚手架 —— 不可用
- 无 Isaac Sim、无 VLA、无数据生成流程。仅能借鉴仓库分层组织方式。

### 额外可复用：工程组织范式（本仓库对位的原始理由）
- 四包分层：`*_description`（URDF/mesh/控制 yaml）/ `*_gazebo`（world + spawn launch）/ `*_moveit_config`（srdf/kinematics/joint_limits/controllers）/ `*_demo`（业务节点 + 服务接口）。我们的 `20_engineering/` 可按这个边界切分，避免 URDF 与场景耦合。
- `SSRMS_Canadarm2.ros2_control.xacro` 的 `trick_variable_name` 映射，是把**任意外部求解器**（含我们自己的 sim_11 耦合动力学）挂到 ros2_control/MoveIt2 的最小侵入方案：URDF 里声明变量名，插件负责搬运，求解器侧零改动。将来做演示（MCP-agent / 可视化）走这条路径最短。
- `canadarm.launch.py` 的 `OnProcessExit` 链式加载控制器，解决 spawn 与 controller 的竞态，可直接抄。

---

## 4. 接口与输入格式

- **模型输入**：URDF（经 xacro 预处理）。SDF 版本并行存在但非主线。RBDL 侧通过 `rbdl/addons/urdfreader` 直接吃 URDF 文本。
  - **解析入口文件**：`canadarm2/canadarm_description/models/urdf/SSRMS_Canadarm2.urdf.xacro` —— 含 `$(find ...)` 与 `$(arg ...)`，必须过 xacro；离线解析改用 `ros_trick/ros_src/trick_canadarm_moveit_config/config/SSRMS_Canadarm2.urdf.xacro`（数值已展开，任意 XML 解析器可读）。
- **单位**：全 SI，URDF 标准约定 —— 长度 m、质量 kg、角度 rad、力矩 N·m、惯量 kg·m²、角速度 rad/s。`limit effort="2332"` 为 N·m，`velocity="0.0698132"` 为 rad/s。
- **坐标系**：右手系。`<origin xyz rpy>` 为固定轴 RPY（X-Y-Z 顺序）。运动链为 `world --world_joint(fixed)--> Base_SSRMS --Base_Joint--> B1 --Shoulder_Roll--> B2 --Shoulder_Yaw--> B3 --Elbow_Pitch--> B4 --Wrist_Pitch--> B5 --Wrist_Yaw--> B6 --Wrist_Roll--> EE_SSRMS`。
  - 安装位姿由 xacro 参数 `xyz` / `rpy` 控制，URDF 默认 `0.5 0.0 1.5` / `3.1416 0.0 0.0`；`canadarm_gazebo/launch/canadarm.launch.py` 在 `xacro.process_file(..., mappings=...)` 里覆写为 `1.0 0.0 1.5`。
  - **惯量参考点必须自行核对**：URDF 文件尾注释称"连杆 CoM（相对连杆帧）设为零，因为论文中惯量张量是相对连杆帧定义的"，但文件里每个 `<inertial><origin>` 的 `xyz`/`rpy` 实际**均为非零**（例如 `B1` 为 `xyz="0.25082 0 -0.175" rpy="0 -1.5708 0"`）。注释与数据口径矛盾，**引用惯量前先确认参考点**，否则会引入静默的参考点错误。
- **配置输入**：ROS 2 参数 YAML（`canadarm_control.yaml`、`joint_limits.yaml`、`kinematics.yaml`、`ros_trick_bridge_example_params.yaml`）；MoveIt 语义用 SRDF。
- **求解器接口（Trick 链路）**：TCP 变量服务器，默认 `localhost:49765`（`SSRMS_Canadarm2.ros2_control.xacro` 与 `RUN_2DPlanar/input.py` 两侧一致），周期 100 Hz；变量以点号字符串寻址（`CanadarmManip.manip.q[0]`）；协议本质是往 socket 里发 Python 语句文本（如 `trick.var_cycle(0.1)`）。
- **ROS 契约**：轨迹命令走 `trajectory_msgs/JointTrajectory`；演示动作走 `std_srvs/srv/Empty`（`/open_arm`、`/close_arm`、`/random_arm`）；另有 `canadarm2/canadarm_demo/action/MoveJoint.action`。

---

## 5. 许可与使用边界

**判定：Apache License 2.0**（根 `LICENSE`；`ros_trick/LICENSE` 同为 Apache-2.0；源文件带标准 Apache 头，版权方含 Blazej Fiderek (xfiderek)、Stogl Robotics Consulting UG）。**可复用并保留声明。**

**允许**
- 复制、修改、合并、再分发本仓库代码与配置到我们的仓库（含以闭源方式分发衍生物）
- 商业用途、参赛作品与学位论文中使用
- 直接引用其 URDF 数值、控制配置、launch 结构、Trick/ROS 桥代码
- 基于其代码创建衍生作品并对衍生部分另行授权（原文件本身仍受 Apache-2.0 约束）

**禁止 / 强制义务**
- 禁止删除或改写原文件中的版权声明与 Apache 许可头
- 再分发时必须随附 Apache-2.0 许可证副本
- 修改过的文件必须显著标注"已修改"
- 若上游含 NOTICE 文件，须在衍生作品中传递其内容
- 禁止使用 Space ROS / NASA / Open Robotics 的名称或商标暗示背书
- 无任何担保（AS IS）；其数值不构成工程可用性保证

**本项目落地做法**：引入的文件放入独立目录、保留原始许可头并追加 `Modified from space-ros/demos (Apache-2.0)` 标注；在 `80_third_party/` 登记来源与 commit。

---

## 6. 上手最小路径

**依赖**：Docker + Docker Compose（唯一硬依赖）。ROS 2、Gazebo(gz-sim)、MoveIt2、Trick、RBDL 全部封装在 `osrf/space-ros` 系列镜像内，宿主机无需安装。需要 Linux + X11 做 GUI 透传；Windows 下需 WSL2 + X server。

**路径 A：只要 URDF / 惯量数据（零依赖，建议先做）**
1. 直接读 `ros_trick/ros_src/trick_canadarm_moveit_config/config/SSRMS_Canadarm2.urdf.xacro`（除首 4 行外是纯 URDF）。
2. 对照 `canadarm2/canadarm_description/models/model.sdf` 交叉核验质量/惯量（两份独立表述同一模型，可互校）。
3. 核对 §4 指出的 `<inertial><origin>` 口径矛盾后，再决定是否引用。

**路径 B：跑通 Gazebo 演示**
1. `cd canadarm2`
2. `./build.sh`（首次拉取 `osrf/space-ros` 基础镜像，耗时长）
3. `xhost +local:docker && ./run.sh`（起两个容器：`canadarm_gui` 跑 Gazebo，`canadarm_demo` 跑控制节点）
4. `ros2 service call /open_arm std_srvs/srv/Empty` —— 臂在零重力世界中伸展即为跑通。

**路径 C：跑通 Trick + RBDL 动力学链路（V1 互证走这条）**
1. `cd ros_trick && ./build.sh` —— 首次会 clone `space-ros/docker` 的 `humble-2024.07.0` 分支（依赖其 canadarm 资产与 rviz2）。
2. `xhost +local:docker && ./run.sh` —— 出现 Trick GUI 即 Trick 侧就绪。
3. `docker exec -it canadarm_ros_trick_demo bash`，容器内 `source install/setup.bash && ros2 launch trick_canadarm_moveit_config moveit_rviz.launch.py`（RViz 不出图时先 `export MESA_LOADER_DRIVER_OVERRIDE=softpipe`）。
4. RViz `Motion Planning → Joints` 设目标 → `Plan & Execute`，力矩箭头可见即全链路通。
5. 用 Trick View 打开 `CanadarmManip.manip` 变量树导出 `q/q_dot/q_dotdot` 时序，作为对拍数据源。

---

## 7. 已知限制（与本项目场景的差距）

**结构性缺口（决定它能否进我们的 Gate）**
1. **基座固定，不是自由漂浮**。`world --world_joint type="fixed"--> Base_SSRMS`，URDF 与 SRDF `virtual_joint` 双重固定。这与 12U 服务星「臂动 → 基座姿态被反作用扰动 19.20°」的核心物理**相反**。RBDL 侧改 `floating_base=true` 可解锁（§3），但**仓库现状就是固定基座**，不能原样引用。
2. **零接触动力学**。无夹爪、无接触模型、无碰撞求解、无捕获任务。V2 在此无参考。
3. **零柔性体**。无 ANCF / FFR / 浮动坐标法 / 帆板。V3 需求完全落空。
4. **无 GJM、无反作用零空间、无动量守恒实现或校核**。零重力只体现为 `gravity=0`，不等于自由漂浮的动量守恒公式化。

**数值与保真度限制**
5. **尺度差约两个量级**：SSRMS 总质量约 1505 kg（`Base_SSRMS` 与 `EE_SSRMS` 各 243.66 kg、`B3` 314.88 kg、`B4` 279.2 kg、其余四连杆各 105.98 kg），臂展约 15.5 m，关节力矩上限 2332 N·m，关节限速 4.0 °/s。B601 是桌面级 6R，参数不可迁移。
6. **摩擦参数是硬编码占位**。`manipulator.cc` 的 `defaultData()` 对全部 7 个关节取同值（breakaway 2.5 N·m、Coulomb 2.0 N·m、breakaway 速度 0.005 rad/s、黏滞系数 0.001），模型形式取自 MathWorks 文档，**不是 SSRMS 实测值**。
7. **PID 增益手工调参**，README 自述动力学相当敏感、可能需额外调参才能获得最优/节能轨迹 —— 不构成控制性能基线。
8. **URDF 惯量参考点口径自相矛盾**（详见 §4），是引用该数据的头号风险。
9. **7 自由度 ≠ 我们的 6 自由度**。SSRMS 是 7R 冗余臂（肩 3 + 肘 1 + 腕 3），B601 是 6R；零空间结构不同，MoveIt 配置不可直接套用。

**工程限制**
10. **强 Docker 耦合**。`manipulator.cc:20` 硬编码相对路径 `"./SSRMS_Canadarm2.urdf.xacro"`，依赖 `ros_trick/ros_trick_bridge.Dockerfile` 把展开后的 URDF 拷到运行目录同名位置；脱离该 Docker 上下文会直接加载失败。
11. **无测试、无机器裁决、无守恒量审计**。全仓库无单元测试、无守恒精度检查、无回归基线；任何数值都需我们自建 Gate 后才能采信。
12. **上游漂移风险**：`ros_trick` 依赖 `space-ros/docker` 的 `humble-2024.07.0` 分支，且 Trick 可执行文件名 `S_main_Linux_13.3_x86_64.exe` 写死在 `ros_trick_bridge_example_params.yaml` 中，上游变更会直接打断构建。
