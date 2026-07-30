# README · 新成员入驻文档包使用说明（README_NEW_MEMBER）

> 所属包：`PROJECT_ONBOARDING_PACKAGE/`（新研究人员入驻文档包）
> 生成日期：2026-07-29
> 适用读者：新加入的机械 / 航天 / 机器人方向研究人员
> 路径约定：文中 `<ROOT>` = `F:\China Graduate Future Flight Vehicle Innovation Competition\`。

---

## 1. 本包是什么

本包是 **Space Embodied Robot 自由漂浮空间服务航天器具身智能机械臂系统**项目（中国研究生未来飞行器创新大赛·第十二届，提交硬截止 **2026-09-01**）的**新成员入驻导航层**：把仓库中分散在各域的冻结裁决、状态文件与计划文件，按新人入职所需的顺序重组为一套可顺序阅读的文档。

**生成依据**：本包全部内容严格基于本地仓库既有真值（各模块机器裁决 JSON、状态文件、SSOT 合同与 git/文件时间戳）**重组与引用**，未重新设计项目、未产生任何新仿真或新科研结论。包内每个关键结论均标注状态词（`PASS` / `HOLD` / `FAIL` / `REPEAT` / `PLANNED`），并保留英文裁决字符串原文。

**为谁写**：刚加入团队、需要在最短时间内建立"项目全貌 + 工程纪律 + 自己该干什么"三类认知的机械 / 航天 / 机器人方向研究人员。

---

## 2. 文件清单与建议阅读顺序

按"先建立全局与纪律，再按角色深入"的顺序阅读。第 5 步两份文件按角色选读（机械/结构方向先读 02，机器人/动力学方向先读 03），另一份作查阅件。

| 顺序 | 文件 | 内容（一句话） | 阅读预算 |
|---|---|---|---|
| 1 | `NEW_MEMBER_BRIEFING.md` | 新人第一份阅读文件：我们在做什么、为什么难、项目现在在哪、第一周做什么、绝对不能做什么 | 约 8 分钟 |
| 2 | `01_PROJECT_OVERVIEW.md` | 项目总览：背景、系统组成（L-1~L-5）、研究链与已验证核心证据速览 | 约 4 分钟 |
| 3 | `07_ENGINEERING_RULES.md` | 工程纪律：六条绝对禁止、真值等级制度、B5.1R1 工程处置细则、REORG04 八域规则 | 约 5 分钟 |
| 4 | `04_B51_STATUS.md` | 当前机械主线裁决：`B51_REVISE_INTERFACE_COLLISION` 逐项 Gate 表、问题清单与 B5.1R1 返工线现状 | 约 4 分钟 |
| 5 | `02_SPACECRAFT_ARCHITECTURE.md`（机械/结构方向）/ `03_B601_MANIPULATOR.md`（机器人/动力学方向） | 02 = 12U 航天器机械系统（三舱布局、太阳翼、六态构型机全 HOLD）；03 = B601 机械臂专项（vendor CAD、accepted URDF、CAD/仿真现状） | 约 3 分钟 |
| 6 | `06_TEAM_TASK_ASSIGNMENT.md` | 角色 A 机械 / B 仿真 / C 动力学 / D 具身智能的任务分配、入口路径与第一周复现命令 | 约 3 分钟 |
| 7 | `05_NEXT_PHASE_PLAN.md` | 下一阶段计划 B5.2（B601 Structural Integration & Articulation Closure）四 Task，含与仓库 B5.1R1 授权线的命名映射说明 | 约 3 分钟 |
| 查阅件 | `PROJECT_TIMELINE.md` | 项目时间线：2026-06-16 → 2026-07-29 里程碑与三条主线演进 | 不计入预算 |
| 查阅件 | `PROJECT_TRUTH_INDEX.json` | 69 个真值文件的 sha256 索引与 Level 0–4 权威分级 | 不计入预算 |
| 查阅件 | `PROJECT_ARCHITECTURE.svg` | 系统架构图（入驻导航，不升级任何 Gate 裁决） | 不计入预算 |
| 查阅件 | `PROJECT_ROADMAP.svg` | 项目路线图（状态快照，当前节点 B5.1R1 Phase 1） | 不计入预算 |
| — | `README_NEW_MEMBER.md` | 本文件：包索引与使用说明 | — |

---

## 3. 阅读时间预算

- **总计约 30 分钟**：第 1–7 步依次约 8 / 4 / 5 / 4 / 3 / 3 / 3 分钟。
- 查阅件（TIMELINE / TRUTH_INDEX / 两张 SVG）不计入预算，按需翻阅。
- 预算只保证"建立正确全局认知"；各文件末尾的真值源头清单（Gate JSON、状态文件）才是深入工作的入口，深入阅读不设预算。

---

## 4. 权威声明

1. 本包是**导航层**，不是裁决层：包内任何文件**不升级任何机器 Gate 裁决**；测试 PASS ≠ Gate PASS；文档、图示、摘要均不得覆盖原始 Gate。
2. 科学结论以 `PROJECT_TRUTH_INDEX.json` 中 **Level 0** 文件为准（accepted URDF / 冻结 CAD 证据 / 机器 Gate 裁决 JSON）。
3. 包内任何表述如与 Gate JSON 冲突，**以 Gate JSON 为准**，并应修订本包。
4. 数值引用纪律：包内出现的数字（如 `4.6955559493429862 kg`、`3.06°/s`、`≈92×`、`12×`、`47/47`、28 项 H10、8 项 `UNACCEPTABLE_COLLISION`）与源文件逐字一致；转引时不得改数字、不得省略限定语。

---

## 5. 本包位置的纪律说明（先读，避免找错版本）

- 按目录裁决 `REORG04_ROOT_COLLAPSE`，根目录业务资产只允许进入八个域（`01_project/`、`10_research/`、`20_engineering/`、`30_simulation/`、`40_evidence/`、`50_literature/`、`70_tools/`、`80_third_party/`）。**本包经项目负责人明确指示置于根级 `PROJECT_ONBOARDING_PACKAGE\`，属例外安排**，不构成其他人新建根级目录的先例。
- 仓库中另存在旧版 `01_project/competition/PROJECT_ONBOARDING_PACKAGE/`（历史快照）。**一切以根级本包为准**；旧版快照只读保留，不得修改、不得作为当前状态引用。
- 本包自身同样遵守引用纪律：只读引用仓库真值，不替代、不覆盖任何 Gate JSON 与 SSOT 文件。

---

_本文件只说明本包的使用方式，不产生任何新结论；若本文件与任何 Gate JSON 冲突，以 Gate JSON 为准。_

## 补充:研究知识库(2026-07-30)

新增 `08_RESEARCH_LIBRARY.md`:空间机器人研究知识库使用指南(文献/参考实现/基准数据集的位置与许可红线)。
仓库 `research/space_robotics_references/` 为主题知识库,先读其 README 再按主题索引查阅。
