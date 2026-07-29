# 本地文献范围审计

**日期：** 2026-07-30  
**状态：** `PAPER_SYNTHESIS_COMPLETE_WITH_LIMITATIONS`  
**模式：** 只读文献盘点；未用摘要推断全文结论

## 1. 完整性与成熟度

| 项目 | 结果 | 当前解释 |
|---|---:|---|
| manifest 题录 | 45 | canonical 文献入口 |
| 本地 PDF | 44 | 仍有 1 条缺全文 |
| SHA-256 核验 | 44/44 一致 | 文件完整性通过 |
| 完整阅读卡 | 29 | 可取页级定位 |
| 待精读 PDF | 15 | 不得把 manifest 的阅读动机写成正文结论 |
| 缺全文 | 1 | `gerstmayr2013ancfreview` |
| 校验错误/警告 | 0/0 | 不代表主张已经完成证据绑定 |
| claim-evidence 账本 | 0 | 当前无文献主张正式达到 `CLAIM_BOUND` |

元数据中 33 条 DOI 为 `VERIFIED`，2 条为 `VERIFIED_AFTER_ADJUDICATION`，3 条为 `CROSSREF_NOT_FOUND` 但已由期刊官网/PDF核对，另有 7 条以 arXiv 为主标识。上述状态只说明题录和文件入口，不自动授予报告主张。

## 2. 已有全文阅读卡的核心主题

| 主题 | 优先 bibkeys |
|---|---|
| 自由漂浮动力学、GJM、RNS | `wilde2018tutorial`, `yoshida2001zrm`, `ellery2019tutorial`, `papadopoulos2021survey` |
| 非合作捕获与消旋 | `yoshida2004impedance`, `uyama2012compliantwrist`, `virgilillop2019simultaneous`, `virgilillop2019convexguidance`, `lampariello2018tracking` |
| 柔性—接触耦合 | `liu2022flexiblecapture` |
| 在轨装配 | `li2022assemblysurvey`, `hu2025ultralarge` |
| 具身智能与 VLA | `spacemind2026`, `kawaharazuka2025vlareview`, `ma2024vlasurvey`, `kim2024openvla`, `rodriguez2024lmspacecraft` |
| 地面验证与 HIL | `alali2024hiltestbed`, `alizadeh2024comprehensive`, `sst2024autonomous` |
| 中文总体脉络 | `ding2025spacerobotops`, `liu2021spacemanipulator`, `sscae2024strategy` |

`tayebi2025vibrationeditorial` 和 `ma2025latticemeta` 只可作为候选技术背景，不能承担本项目柔性模型或认证结论。

## 3. 现有文献能够支持的领域轮廓

### 3.1 自由漂浮动力学

已有阅读卡共同指向：机械臂运动、基座反作用与末端运动必须通过动量守恒及广义雅可比联立处理；Reaction Null Space 可以抑制某些基座反作用，但不能保证任意末端轨迹，对 6R 机械臂尤其受秩、奇异性和终端条件限制。

**项目映射：** `SIM05 → CTRL01`。完整报告必须保留非零初始动量、姿控介入、接触外冲量和模型误差分支，不能只给出理想零动量方程。

### 3.2 非合作目标捕获与消旋

现有全文卡支持把任务分为观测/估计、同步接近、柔顺接触、抓取闭合和捕获后镇定。速度匹配、虚拟阻抗和物理柔顺腕均可能降低冲击，但效果取决于控制带宽、目标质量、接触几何和恢复系数。

领域内值得保留的分歧包括：

- 分阶段捕获后消旋与同步捕获—消旋；
- 虚拟阻抗、物理柔顺腕与主动关节柔顺；
- 找到一条轨迹与证明任务存在可行策略之间的差异。

**项目映射：** `SIM06 → SIM11 → SIM10/SIM12 → e16 → SAFE00`。冲量、接触稳定、资源包络和策略选择必须分别建证。

### 3.3 柔性—接触耦合

现有卡可以支持“捕获冲击会激发柔性模态，偏心接触可能形成多次碰撞”的建模必要性。但 ANCF 主链未完成全文卡闭环，项目 e15 也仍为负结果。

**当前禁止：** 用文献宣布 ANCF 单元选择、跨求解器精度、柔性 RNS 或项目柔性认证已经闭合。

### 3.4 在轨装配

已有全文卡支持把装配成功定义为多判据问题：装配顺序与接口几何、位置—力柔顺、插入力、接触稳定、锁定、构型变化振动和地面验证边界需要联合评价。

**项目映射：** ASM-00 是接口和判据预检，不是自主装配实现。`lee2016modulartelescope` 尚无完整阅读卡，其 manifest 动机不能直接写成报告结论。

### 3.5 VLA 与确定性物理安全核

已有材料支持 VLA 承担视觉理解、任务分解、技能路由、工具调用和失败恢复，但没有文献可替代自由漂浮动力学、柔性求解器认证或接触安全证明。语言模型还可能出现函数调用和参数接口错误。

报告可以提出如下**项目综合架构假设**：

```text
VLA 高层意图
→ schema / 单位 / 范围校验
→ 确定性物理安全核
→ 已验证技能控制器
→ Gate 反馈
```

这是一项待评价的多源综合推断，不是某一篇论文已经证明的安全定理。

### 3.6 地面验证

气浮、重力补偿和 HIL 可验证部分相对运动与接触链路，但不能完整复现轨道自由漂浮、结构柔性和六自由度接触。后续报告必须记录每种试验未复现的自由度与补偿残差。

## 4. 已有页级定位的候选主张

下列内容已存在页面定位，但在 claim ledger 建立前只标记为 `LITERATURE_LOCATED`：

- 捕获阶段与速度匹配：`papadopoulos2021survey`, p.2、p.12–13；
- GJM 消元与末端映射：`wilde2018tutorial`, p.14，式(107)–(111)；
- RNS 投影与 6R/7R/9R 边界：`yoshida2001zrm`, p.3、p.5–6；
- 动量约束与阻抗入口：`ellery2019tutorial`, p.17、p.21、p.35；
- 虚拟惯性匹配与带宽限制：`yoshida2004impedance`, 印刷页 181–197；
- 柔顺腕、接触时间和恢复系数：`uyama2012compliantwrist`, PDF p.2–5；
- 同步捕获—消旋及“设计不等于存在性”：`virgilillop2019simultaneous`, p.5–8、p.15；
- 凸引导的保证范围：`virgilillop2019convexguidance`, 印刷页 43–59、60–68；
- 同步抓取三阶段和工况边界：`lampariello2018tracking`, p.3–7；
- 柔性捕获、Hertz 接触与偏心多碰撞：`liu2022flexiblecapture`, p.3–16；
- 装配中的位置、力和振动：`li2022assemblysurvey`, p.7–8；`hu2025ultralarge`, p.10–11、p.18；
- VLA 动作层级、时延和接口错误：`kawaharazuka2025vlareview`, p.5–6、p.13、p.16；`rodriguez2024lmspacecraft`, p.2、p.5、p.7–8；
- 模块化技能路由：`spacemind2026`, p.6；
- HIL 重力补偿与硬件边界：`alali2024hiltestbed`, p.7–8。

## 5. `DRAFT_UNLOCATED` 队列

| 缺口 | 待精读 bibkeys |
|---|---|
| 机械臂与末端横向选型 | `rybus2024manipulators`, `fujii2024gripping`, `mavrakis2021rocketstage` |
| 反作用力矩与冲量传播 | `xu2017reactiontorque`, `nenchev1999impact` |
| 抓后消旋状态机 | `uyama2016hybrid`, `vijayan2022detumbling` |
| ANCF 与柔性 RNS | `gerstmayr2008elasticline`, `gerstmayr2023exudyn`, `yoshida1999vibrationsuppression`, `nenchev1999flexiblerns` |
| 选择性柔顺关节 | `palma2022compliantjoint` |
| 模块化望远镜装配序列 | `lee2016modulartelescope` |
| 平台级仿真 | `kenneally2020basilisk` |
| 位姿在线修正 | `park2024poseestimation` |

`gerstmayr2013ancfreview` 为 `BLOCKED_NO_LOCAL_PDF`，不能进入正式主张。

## 6. 第二阶段优先级

1. 先精读 `yoshida1999vibrationsuppression`、`nenchev1999flexiblerns`、`gerstmayr2008elasticline`、`gerstmayr2023exudyn`，闭合柔性主链的文献边界；
2. 再精读 `vijayan2022detumbling`、`uyama2016hybrid`，补抓后消旋状态机；
3. 最后精读 `lee2016modulartelescope`、`palma2022compliantjoint`，补装配序列与选择性柔顺；
4. 对截至 2026-07-30 的最新一手文献和项目状态进行外部核验；
5. 建立 claim-evidence 账本后，才把页面定位候选用于完整报告结论。
