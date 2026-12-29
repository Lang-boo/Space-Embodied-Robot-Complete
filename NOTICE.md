# 第三方来源与使用说明

[第三方来源表](80_third_party/sources.csv)按项目登记上游地址、研究用途、版本依据和许可文件。表中的提交号用于定位参考版本。未能从原始资料确认版本的来源保留空值。请结合具体版本、文件和上游说明核实适用条件。

## 动力学、控制和仿真软件

| 来源 | 许可文件线索 | 研究用途 |
|---|---|---|
| Basilisk | ISC，Autonomous Vehicle Systems Lab, University of Colorado at Boulder | 轨道、姿态与执行机构对照 |
| SPART | `LICENSE.md`，GNU Lesser General Public License v3 | 空间机器人运动学和惯量矩阵 |
| SpaceDyn、SPOT | 对应工作树根目录未见独立许可文件，需向上游核实 | 空间机器人动力学、地面试验方法 |
| Chrono | `LICENSE` 中的 BSD 类条款 | 多体动力学和接触 |
| EXUDYN | `LICENSE.txt` 中的 EXUDYN General License v1.0 及组件条款 | 柔性多体和绝对节点坐标法 |
| Astrobee | Apache-2.0，另查 `NOTICE` 与 `licenses.csv` | 自由飞行机器人架构 |
| Space Robotics Bench、SpaceRobotEnv | 前者列 Apache-2.0 与 MIT，后者列 Apache-2.0 | 任务定义与运动规划参考 |
| OpenVLA、openpi | 前者列 MIT，后者列 Apache-2.0 及单列的 Gemma 条款 | 学习策略参考，模型权重与数据另核 |

本次目录更新新增来源登记，第三方代码库、权重和厂商手册由各自上游提供。参考库的登记不表示本项目运行过全部工具。

## 机械与电气来源

- **Seeed Studio reBot-DevArm** 的硬件许可文件标明 CERN-OHL-W-2.0，软件按其 README 标明 Apache-2.0。B601 臂体、夹爪和安装接口的来源与改动应按具体零件核对。
- **OreSat** 的结构、背板和太阳能组件各有硬件许可说明。原有研究记录将结构用于尺寸与面密度对照。**BIRDSX-CAD、LibreCube LC2102、AlbertaSat、PyCubed** 的许可线索分别见[来源表](80_third_party/sources.csv)。核对硬件、软件和文档时应区分具体目录。
- **DAMIAO DM-J4340P-2EC** 的外形候选来自 step.parts。早期入库记录见 `80_third_party/external/step_parts/damiao_dm_j4340p_2ec/SOURCE_RECEIPT.json`。电机系列相同不足以证明型号、接口和惯性参数一致。

## 本项目资料

本项目原创部分的使用条件见 [LICENSE](LICENSE)。第三方资料和设计仍按对应来源的适用条款处理。本说明及索引提供出处和许可线索，不能代替具体组件要求的许可原文、署名、设计源和变更记录。
