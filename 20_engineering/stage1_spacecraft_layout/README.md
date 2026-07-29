# Stage 1 Spacecraft Layout Library

## 阶段目标

第一阶段目标是建立“卫星基座 + 空间机械臂”布局设计资料库，为 2026 年未来飞行器大赛方案中的 300-500 kg 级空间服务微卫星、空间机械臂、自由漂浮基座动力学、GJM/RNS 反作用抑制、VLA 高层任务决策和 reBot 地面样机验证提供统一资料入口。

当前阶段只做资料下载、目录建立、manifest 记录和说明文档，不修改已有仿真代码，不修改 `30_simulation/verify_model.py`，不修改已有 URDF。

动力学相关工作以后必须使用 `urdf/reBot-DevArm_fixend.urdf`，不要使用 `urdf/reBot_B601_DM_with_gripper.urdf` 做动力学。

## 资料路线

- 使用 OreSat 作为开源机械结构主参考，重点关注 6U/12U 结构、板卡堆叠、太阳板布置和结构接口。
- 使用 CubeSat Design Specification、NASA CubeSat 101、NASA Small Spacecraft Technology State-of-the-Art 作为标准与系统工程依据。
- 使用 SpaceRobotEnv 作为自由漂浮空间机械臂动力学参考。
- 使用 SPOT 作为地面低摩擦/气浮平台验证参考。
- 使用 BIRDSX-CAD、PyCubed 和 LibreCube 作为辅助开源 CubeSat/COTS/模块接口参考，不作为主设计依据。

## 第一阶段预期输出

- 6U 服务星布局草案：`20_engineering/cad/spacecraft_layout/servicer_6U_v0/`
- 12U 服务星布局草案：`20_engineering/cad/spacecraft_layout/servicer_12U_v0/`
- 目标星模型：`20_engineering/cad/spacecraft_layout/target_satellite_v0/`
- 目标碎片模型：`20_engineering/cad/spacecraft_layout/target_debris_v0/`
- 机械臂安装适配器：`20_engineering/cad/spacecraft_layout/robot_mount_adapter_v0/`
- 质量、质心和惯量预算：`20_engineering/stage1_spacecraft_layout/04_mass_inertia_budget/`
- 机械臂工作空间与避让图：`20_engineering/stage1_spacecraft_layout/05_workspace_and_clearance/`
- 比赛汇报图：`20_engineering/stage1_spacecraft_layout/06_competition_figures/`

## 下一步人工 PDF 下载清单

请人工下载并放入 `20_engineering/stage1_spacecraft_layout/01_standards/`：

1. CubeSat Design Specification Rev. 14.1：`https://www.cubesat.org/s/CDS-REV14_1-2022-02-09.pdf`
2. NASA CubeSat 101: Basic Concepts and Processes for First-Time CubeSat Developers：`https://www3.nasa.gov/sites/default/files/atoms/files/nasa_csli_cubesat_101_508.pdf`
3. NASA Small Spacecraft Technology State-of-the-Art 2026：`https://www.nasa.gov/smallsat-institute/sst-soa/`

下载后请在 `20_engineering/stage1_spacecraft_layout/00_source_manifest/source_manifest.md` 中把对应状态从 `manual_download_needed` 更新为本地文件状态。