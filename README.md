# Space Embodied Robot — Complete Engineering Mirror

**自由漂浮空间服务航天器具身智能机械臂系统 · 完整工程镜像仓库(Private)**

中国研究生未来飞行器创新大赛(第十二届) 

本仓库是本地工程 `F:\China Graduate Future Flight Vehicle Innovation Competition\` 的**完整镜像**:CAD、仿真、文档、图片、验证记录、数据、文献与项目工件全部保留,目录结构与本地一致。大文件经 **Git LFS** 管理。

## 项目一句话

用 12U 自由漂浮服务星 + reBot B601 六自由度机械臂,自主捕获翻滚非合作目标(150 kg 碎片 / 22 kg 目标星)——并且"抓住之后还能稳得住"。

## 当前工程裁决(2026-07-28)

`B51_REVISE_INTERFACE_COLLISION` —— 未授权任何 COMPLETE / FLIGHT_READY / MANUFACTURING_READY 声明。
科学结论只认各胶囊机器裁决 JSON(`*gate*.json`);测试 PASS ≠ Gate PASS。

## 顶层目录

新增动力学库：**[spacecraft_dynamics — Chrono 刚柔耦合与 MuJoCo 回放](30_simulation/mujoco_chrono_rigid_flex_candidate_v1/README.md)**。
提供自由漂浮舱体/简化机械臂、双 ANCF 帆板、Python 接口、测试与示例结果。
当前为参数待标定的候选模块，16 项测试通过，不替代既有科学或硬件 Gate。

| 目录 | 内容 |
|---|---|
| `01_project/` | 治理、比赛材料、人工输入 |
| `10_research/` | 研究状态、架构、论文与专题规划 |
| `20_engineering/` | 参数卡、CAD(SolidWorks/STEP)、接口与系统设计 |
| `30_simulation/` | sim_01–sim_12、控制、SAFE-00、机器 Gate 胶囊 |
| `40_evidence/` | 图、表、视频、证据快照 |
| `50_literature/` | 题录、阅读卡、文献 PDF |
| `70_tools/` | 研究看板与可视化工具 |
| `80_third_party/` | 第三方源码(Basilisk/EXUDYN/Chrono 等, 保持其原许可证) |
| `PROJECT_ONBOARDING_PACKAGE/` | 新成员入驻文档包(13 件) |
| `PROJECT_ONBOARDING_VISUAL_PACKAGE/` | 入驻手册 PDF/DOCX + 图集 + 构建脚本 |
| `B51R1_PHASE1_START_PACKAGE/` | B5.1R1 Phase 1 授权启动包 |

## 克隆与使用

> **克隆后必做(Windows 真值复验场景)**:`git config core.autocrlf false` 与 `git config core.longpaths true`。
> 本仓所有受保护文件字节与本地真值一致;Windows 全局 autocrlf=true 会把 LF 文件转出 CRLF,导致哈希复验误判。
> 个别文件(如 `30_simulation/e15_ancf_certification/results/gate_summary.json`)依赖其自带 `.gitattributes` 的 `eol=crlf` 合同,完整克隆(含 .gitattributes)会自动还原正确字节。


```bash
git lfs install
git clone <this-repo-url>
```

- 新人请先读 `PROJECT_ONBOARDING_PACKAGE/NEW_MEMBER_BRIEFING.md`
- 团队协作见 `TEAM_COLLABORATION_GUIDE.md`,跨平台环境见 `CROSS_PLATFORM_SETUP.md`
- CAD 索引见 `CAD_INDEX.md`;真值保护规则见 `07_ENGINEERING_RULES.md`(在入驻包内)

## 重要合规说明

- **本仓库必须保持 Private**:含 vendor B601 CAD(内部研究用途,不可重新分发)与未公开比赛工程内容。
- `80_third_party/` 内第三方代码各自保留其原始许可证;本镜像仅作工程归档。
- 嵌套的第三方 `.git` 历史未包含在本镜像中(以纯文件形式保留内容);其完整历史见上游原仓库。

## Research Knowledge Base

`research/` 为空间机器人研究知识库(2026-07-30 合并):

- `research/space_robotics_references/` — 文献调研 / 标准资料 / 技术参考 / 论文准备
  - `reference_code/` MIT/Apache 参考实现(MATLAB 碎片捕获仿真 · Space ROS demos · SpaceDyn_python)
  - `datasets/` space_robotics_bench(VLA/Isaac Sim 基准, Apache-2.0)
  - 主题索引:dynamics_control · on_orbit_servicing · on_orbit_assembly · robotic_manipulator · embodied_ai · spacecraft_structure
  - `index/` 策展元数据(REFERENCE_INDEX.json / PDF_METADATA.json / 许可说明)
- `research/literature_database.csv` — 文献与仓库条目数据库(95 条)
- 项目关联:`research/space_robotics_references/REFERENCE_PROJECT_MAPPING.md`
- 许可证红线:SPART(LGPL)与无 LICENSE 条目仅索引不入仓;详见知识库 README
