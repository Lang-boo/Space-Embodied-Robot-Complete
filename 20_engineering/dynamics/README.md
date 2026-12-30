# 自由漂浮双臂系统的模型与参考工况

统一使用 S29-R 交付中的 `01_model`（可直接从 [动力学数据包发布页 `s29-r-dynamics-r1`](https://github.com/vehiclewaxberry/dual-arm-servicing-spacecraft/releases/tag/s29-r-dynamics-r1) 下载完整压缩包）。先核对[35 份输入的相对路径和校验值](../../01_project/model_inputs/research_inputs.json)。连同 `meshes` 和姿态质量文件保留原来相对目录。

| 用途 | 质量口径 | 整星质量 | MuJoCo | URDF |
|---|---|---:|---|---|
| 名义任务基线 | `PREDICTED`，含设计增长 | 68.413695 kg | `B2_S29.xml` | `B2_S29.urdf` |
| 质量敏感性对照 | `BASIC`，基础设计值 | 59.502783 kg | `B2_S29_BASIC.xml` | `B2_S29_BASIC.urdf` |

这两套质量取自设计账。使用同后缀的 `*_props.json`，并按姿态读取 `REFERENCE_29.json` 的质心和惯量。主分支已在 [01_project/model_inputs/parameters/](../../01_project/model_inputs/parameters/README.md) 直接内置全部 13 份文本参数与 URDF/MJCF 模型文件（`SHA-256` 与清单完全一致），并配套整理了 [质量与惯量工程速查单](../../01_project/model_inputs/MASS_INERTIA_DATASHEET_CN.md)、[扁平化参数总表 CSV](../../01_project/model_inputs/spacecraft_dynamics_summary.csv) 及 [任意姿态惯量求解器](../../70_tools/mass_inertia_calculator.py)。关节限位、执行器限制与关节零点分别核对。装配界面的配合读数包含偏置。

## 从原始记录转入控制研究

1. 在 `ARM_FRAMES.json` 和 `ARM_JOINTS.csv` 查两套臂根变换、关节次序和轴向。共用六轴局部运动学，两侧独立取角度和惯性。两臂根相对机体 Y = 200 mm 平面对称。基座相对惯性系的位姿随时间变化。
2. 读取 `TRAJ_CYCLE1.csv` 和 `TRAJ_CYCLE2.csv`，先按[回放方法](../../10_research/validation/README.md)复核姿态参考与采样。比较两轮时，注明相对共同参考姿态或相对本轮首帧。
3. 要研究瞬态接触载荷，使用同轮的完整状态和插装时程，核对采样时间、接触对与参考系。回放采样峰值只能说明对应采样点。
4. 在独立的研究目录生成控制算例，保留本版原始输入。记录模型摘要、初态、控制周期和任务阶段。按[控制研究方案](../../10_research/control/README.md)选择比较量。

对比不同控制策略或质量口径时，应固定相同的初始状态、采样周期与参考姿态定义，并保持名义口径与基础口径结果分列统计。

[返回工程目录](../README.md) · [动力学定义](../../10_research/dynamics/README.md)
