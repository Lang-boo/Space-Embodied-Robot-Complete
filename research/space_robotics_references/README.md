# Space Robotics References — 空间机器人研究知识库

> 用途:文献调研 · 标准资料 · 技术参考 · 论文准备。本目录是**知识库**,不是工程代码库;
> 任何数值/几何/代码若进入工程交付,必须带 provenance 标签并遵守各源许可证。
> 来源:`F:\space_robotics_references`(本地原样保留,未删改);策展索引 2026-07-27,合并 2026-07-30。

## 检索方式

1. 先查 `index/REFERENCE_INDEX.json`(8 个上游仓库的策展元数据:remote/HEAD/许可证/允许用法);
2. 按主题查各主题目录的 `README.md`(动力学控制/在轨服务/具身智能等);
3. 全量文件级检索:`REPORT/SPACE_ROBOTICS_REFERENCE_INVENTORY.csv`(4,795 条 sha256);
4. 项目关联查 `REFERENCE_PROJECT_MAPPING.md`。

## 目录说明

| 目录 | 内容 | 状态 |
|---|---|---|
| `reference_code/` | MIT/Apache 许可的参考实现:MATLAB_space_debri_capturing_sim · spaceros_demos · SpaceDyn_python · _tools | 已合并,各含 PROVENANCE.md |
| `datasets/` | space_robotics_bench(Apache-2.0, VLA/Isaac Sim 基准, 含 USDZ 资产) | 已合并,含 PROVENANCE.md |
| `dynamics_control/` | 动力学控制主题索引(EXUDYN/SpaceDyn/SPART 的引用入口) | 索引 |
| `on_orbit_servicing/` | 在轨服务主题索引(碎片捕获/OSAM/RSGS 等) | 索引 |
| `on_orbit_assembly/` | 在轨建造主题索引 | 索引(待补充) |
| `robotic_manipulator/` | 空间机械臂主题索引(Canadarm/ERA/Dextre/JEM 等,待补充) | 索引 |
| `embodied_ai/` | 具身智能主题索引(VLA/foundation model) | 索引 |
| `spacecraft_structure/` | 航天器结构主题索引(oresat 12U 实践) | 索引 |
| `papers/` `standards/` `nasa/` `esa/` | 论文/标准/机构资料 | 待补充(当前语料中无此类散装资料) |
| `index/` | REFERENCE_INDEX.json · LICENSE_NOTES · PDF_METADATA.json · MATLAB_MCP 状态 | 已合并 |

## 许可证红线(摘自 index/LICENSE_NOTES_FOR_STUDENT_USE.md)

- 学习/阅读/运行/交叉验证:全部无限制;
- **SPART = LGPL-3:禁止把 `.m` 源码并入项目交付**,只准作为独立工具外部调用;
- **SpaceDyn / oresat_structure / spacedyn_freefloating_demo = 无 LICENSE 文件**(默认保留全部权利):仅文字与方法参考,**不入仓**,条目见主题索引;
- **EXUDYN / oresat**:主仓 `80_third_party/` 已有,不重复合并(见 DUPLICATE_REPORT 与映射表)。

## 引用规范

- 论文/报告引用:注明上游仓库 + HEAD SHA(见各 PROVENANCE.md 或 REFERENCE_INDEX.json);
- 数值进入项目参数表:必须带 provenance 标签并注明本知识库 HEAD;
- 第三方几何一律不参与项目质量/惯量权威(唯一权威 = accepted URDF + V2.2 冻结 CAD)。
