# 08_RESEARCH_LIBRARY — 研究知识库使用指南(新人)

> 位置:`research/space_robotics_references/`(2026-07-30 合并,源自本地 `F:\space_robotics_references`,原样保留未删改)。
> 性质:**知识库**,支撑文献调研/标准资料/技术参考/论文准备;不是工程代码,数值与几何不得直接进入工程交付。

## 新人怎么用

1. 先读知识库 `README.md`(目录结构 + 许可证红线);
2. 按主题查索引:
   - **空间机械臂资料** → `robotic_manipulator/`(spaceros_demos 已合并;机构案例待补充)
   - **在轨服务案例** → `on_orbit_servicing/`(MATLAB_space_debri_capturing_sim, MIT,碎片捕获仿真,关联 sim_06/sim_10)
   - **具身智能论文/基准** → `embodied_ai/` + `datasets/space_robotics_bench`(VLA/Isaac Sim 基准)
   - **动力学控制** → `dynamics_control/`(EXUDYN/SpaceDyn/SPART 引用入口,关联 sim_05/sim_07/e15)
   - **航天器结构** → `spacecraft_structure/`(oresat 12U 实践)
3. 项目模块对照:查 `REFERENCE_PROJECT_MAPPING.md`;
4. 文件级检索:`REPORT/SPACE_ROBOTICS_REFERENCE_INVENTORY.csv`(4,795 条,含 sha256);
5. 文献条目:`research/literature_database.csv`。

## 三条许可红线(违反=拒收)

1. SPART(LGPL-3)与无 LICENSE 条目(SpaceDyn/oresat/spacedyn_demo)只许阅读与外部调用,**禁止把源码/几何并入交付**;
2. 数值进入参数卡(`20_engineering/config/`)必须带 provenance 标签;
3. 第三方几何不参与质量/惯量权威(唯一权威:accepted URDF + V2.2 冻结 CAD)。
