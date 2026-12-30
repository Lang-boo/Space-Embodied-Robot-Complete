# S29-R 主分支内置刚体质量、惯量与运动学参数文件

本目录直接收录 `S29-R` 动力学研究输入包（`s29-r-dynamics-r1`）中的 **13 份轻量文本参数与模型定义文件**（以及双臂运动学核查脚本 [check_arms.py](check_arms.py)），使研究者克隆 `main` 分支后无需下载大型网格或轨迹压缩包，即可直接读取全部 21 个刚体的质量、质心、惯量张量、关节限位与安装矩阵，并直接运行任意姿态整星惯量求解器 [mass_inertia_calculator.py](../../../70_tools/mass_inertia_calculator.py)。

> **字节级 SHA-256 一致性**：本目录通过仓库根目录 `.gitattributes`（`-text`）保留原始冻结字节，其中 13 份核心文件的字节数与 `SHA-256` 校验值与 [research_inputs.json](../research_inputs.json) 中 `01_model/` 对应条目逐字节一致；[check_arms.py](check_arms.py) 的 `SHA-256` 与 [ARM_FRAMES.json](ARM_FRAMES.json) 中的 `source_check` 字段逐字节一致。其余 20 份显示用 `STL` 网格与两轮轨迹 `TRAJ_CYCLE1/2.csv` 请从 [动力学数据包发布页 `s29-r-dynamics-r1`](https://github.com/vehiclewaxberry/dual-arm-servicing-spacecraft/releases/tag/s29-r-dynamics-r1) 获取。

## 文件清单与用途

| 文件 | 对应 `01_model/` 条目 | 核心内容 |
|---|---|---|
| [B2_S29_props.json](B2_S29_props.json) | `01_model/B2_S29_props.json` | **名义口径 `PREDICTED`（68.413695 kg）** 全部 21 个刚体（星体平台 + 双臂各 10 体）的质量 `m_kg`、连杆系质心 `com_m` 与连杆质心惯量矩阵 `I_com_kgm2` |
| [B2_S29_BASIC_props.json](B2_S29_BASIC_props.json) | `01_model/B2_S29_BASIC_props.json` | **基础口径 `BASIC`（59.502783 kg）** 全部 21 个刚体的质量、质心与质心惯量矩阵（用于质量不确定性与鲁棒控制对照） |
| [REFERENCE_29.json](REFERENCE_29.json) | `01_model/REFERENCE_29.json` | 官方冻结的停放态 `O01` 与作业起始态 `SVC00` 整星总质量、质心坐标 `com_mm`、3×3 整星质心惯量张量 `I_com_kgm2` 与三主惯量 `principal_kgm2` |
| [B2_S29.urdf](B2_S29.urdf) / [B2_S29.xml](B2_S29.xml) | `01_model/B2_S29.{urdf,xml}` | 名义口径 URDF 与自由漂浮 MuJoCo MJCF 模型定义（含 `PARK_O01`、`SERVICE_START` 关键帧与执行器限幅） |
| [B2_S29_BASIC.urdf](B2_S29_BASIC.urdf) / [B2_S29_BASIC.xml](B2_S29_BASIC.xml) | `01_model/B2_S29_BASIC.{urdf,xml}` | 基础口径 URDF 与自由漂浮 MuJoCo MJCF 模型定义 |
| [ARM_FRAMES.json](ARM_FRAMES.json) / [ARMS_CN.md](ARMS_CN.md) | `01_model/ARM_FRAMES.json` / `ARMS_CN.md` | 双臂根部相对星体 `CUBE_WORLD / CUBE_R2` 的安装齐次变换矩阵 $T_{CA}, T_{CB}$ 与局部零位链及运动学复核说明 |
| [ARM_JOINTS.csv](ARM_JOINTS.csv) / [JOINT_RANGES.csv](JOINT_RANGES.csv) | `01_model/ARM_JOINTS.csv` / `JOINT_RANGES.csv` | 双臂 6 旋转关节轴向、弧度硬限位、线束核验角域与名义任务实际角域对照 |
| [ACTUATOR_LIMITS.csv](ACTUATOR_LIMITS.csv) | `01_model/ACTUATOR_LIMITS.csv` | 16 路关节/夹爪执行器的仿真力矩与夹持力上限（`J1..J3: 27 N·m`，`J4..J6: 7 N·m`，夹爪滑块 `160 N`） |
| [POSES.csv](POSES.csv) | `01_model/POSES.csv` | 10 组典型任务姿态（停放上锁、预锁、摆臂途经点 1–3、作业起始 `SVC00`、`S00`、存放座锁定点、插到底 `ST16`、发射收拢）的 12 关节角定义 |
| [check_arms.py](check_arms.py) | 运动学交叉核查脚本 | 复核 URDF 与 MJCF 双臂安装对称性、正解与腕部几何雅可比（需可选的 `mujoco` + `numpy`） |

[返回模型输入说明](../README.md) · [查看整星质量与惯量速查表](../MASS_INERTIA_DATASHEET_CN.md) · [下载扁平化参数总表 CSV](../spacecraft_dynamics_summary.csv)
