# REFERENCE_PROJECT_MAPPING — 知识库 ↔ 项目模块映射

> 生成: 2026-07-30 · 每条映射注明知识库条目状态(已合并 / 索引-only / 主仓已有)。

## 动力学控制(free-floating / spacecraft-manipulator dynamics / momentum)

| 知识库条目 | 状态 | 关联项目模块 |
|---|---|---|
| EXUDYN(Gerstmayr, BSD) | 主仓已有 `80_third_party/vendor/EXUDYN` | **sim_07** ANCF 柔性帆板、**e15** ANCF 交叉求解器认证(第二求解器)、V3 全耦合新模型 |
| SpaceDyn(SRL, 无 LICENSE) | 索引-only | **sim_05** 自由漂浮 6R 臂扰动(19.20°)方法对照、GJM 推导互证、杨恒动力学线 |
| SpaceDyn_python(MIT) | 已合并 `reference_code/SpaceDyn_python` | 同上(英文阅读配套) |
| SPART(NPS-SRL, LGPL-3) | 索引-only(独立工具外部调用) | GJM 互证、RNS(Reaction Null Space)基线参考 |

## 在轨服务(OSAM / RSGS / MRV / ClearSpace / ADR)

| 知识库条目 | 状态 | 关联项目模块 |
|---|---|---|
| MATLAB_space_debri_capturing_sim(MIT) | 已合并 `reference_code/` | **sim_06** 捕获冲量(3.06°/s)、**sim_10** 任务可行域、**sim_12** 策略证明集、V2 接触建模(sim_11 接触带宽参照) |

## 在轨建造(truss assembly / robotic construction)

| 知识库条目 | 状态 | 关联项目模块 |
|---|---|---|
| (待补充) | — | On-Orbit Assembly Wave A(`10_research/on_orbit_assembly/`, PLANNED_NOT_AUTHORIZED) |

## 空间机械臂(Canadarm / ERA / Dextre / JEM RMS / ROS)

| 知识库条目 | 状态 | 关联项目模块 |
|---|---|---|
| spaceros_demos(Apache-2.0) | 已合并 `reference_code/` | **Role B** ROS2 组织方式参考、Isaac/ROS 桥接惯例 |
| (机构案例文献待补充) | — | **B601** 机械臂设计参考 |

## 航天器结构

| 知识库条目 | 状态 | 关联项目模块 |
|---|---|---|
| oresat_structure(无 LICENSE) | 索引-only(主仓已有 `80_third_party/external/spacecraft_layout_refs/oresat/`) | **12U 三舱布局**、`structure/`(LOAD_PATH/MASS_BUDGET)、B5.x 接口设计 |

## 具身智能(VLA / robotics foundation model / manipulation learning)

| 知识库条目 | 状态 | 关联项目模块 |
|---|---|---|
| space_robotics_bench(Apache-2.0) | 已合并 `datasets/` | **Role D** VLA/Isaac Sim 基准、V4 VLA 数据引擎(PLANNED)、Physics-Gated Agent |

## 使用纪律

- 索引-only 条目:本地路径 `F:\space_robotics_references\<name>`,阅读/调用可用,**不得复制进交付**;
- 任何数值进入 `20_engineering/config/` 参数卡:带 provenance 标签 + 本知识库 HEAD;
- 与 Gate 结论冲突时,以机器 Gate JSON 为准,知识库只作方法/背景支撑。
