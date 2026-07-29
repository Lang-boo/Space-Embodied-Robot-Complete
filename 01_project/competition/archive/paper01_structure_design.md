# Paper 1 结构设计（IEEE T-RO / Acta Astronautica 风格）— 2026-07-15

> 状态：v2。§Related Work 与 §创新定位 已由文献战略扫描回填（2026-07-17，61篇核查，
> 见 paper01_literature_landscape.md + tables/paper01_literature_scan.csv）。
> 证据纪律：正文每个 claim 必须能在 `tables/paper_claim_evidence_matrix.csv` 找到 VERIFIED/PARTIAL 行；
> UNSUPPORTED（CL08 ANCF候选级可信）与 FUTURE_WORK（CL15/CL17）**禁止进入主张**。

## 0. 题目

- 中文：**非合作航天器捕获—消旋任务的动力学可行域分析与物理约束智能决策方法**
- EN: *Dynamic Feasibility Boundary Analysis and Physics-Grounded Decision Framework for
  Non-Cooperative Spacecraft Capture and Detumbling*

## 1. Abstract 骨架（150–200词）

背景1句（ADR/OOS 中"能抓住"≠"能稳定"）→ 问题1句（缺少任务级可行性判据：多数抓取规划止步于夹爪闭合）→
方法3句（①对组合体质心取矩的六维塑性冲量模型，含 Steiner 与 r×mv 耦合，量化简化模型 2.9–12.3% 低估；
②无量纲任务可行域 Ω(μ, ω̂, h*, j*)，含执行机构容量四门链；③抓取后可稳定裕度 M_PCS 驱动的
fail-closed 决策框架）→ 结果2句（216 例含速度匹配同步捕获的扫掠证明 μ=6.25/2°/s 预算下无安全候选；
可行域地图给出使任务可行的设计条件）→ 意义1句（从"怎么抓"转向"该不该抓、抓哪里、抓完怎么办"）。

## 2. 章节结构与内容要点

**I. Introduction**
- 钩子：捕获 ≠ 消旋（CL01）——引 ADRAS-J 仅逼近未抓捕、ClearSpace 尚未飞行的现实。
- 三个递进问题：Q1 捕获瞬间动量到底怎么重分配（模型保真度）；Q2 给定平台/执行机构，哪些目标根本不可行
  （任务可行域）；Q3 可行时抓哪里（可稳定性感知选点）。
- 贡献清单（≤3条，待文献回填后定稿措辞，草案见 §5）。

**II. Related Work**（四段式，61篇清单见 tables/paper01_literature_scan.csv；强制对话清单见 landscape §5）
- II-A 捕获冲量与冲击动力学（A类）：Wee-Walker 1993 标量冲击度量 → Nenchev-Yoshida 1999 RNS →
  Dimitrov-Yoshida 2004 动量分配 → Raina 2021 DeNOC 高保真 → 零冲量 MPC 2025。定位句：谱系把冲量当
  "要压小的量/控制初条件"，无人做任务级 ω⁺ 筛选与简化式误差量化（绳系域有模型对比先例 Aleksander 2022，须引）。
- II-B 捕获后稳定与动量管理（B/C类）：偏置动量、最短时间消旋(Zong AST 2021)、未知惯量消旋(ASR 2019/2022)、
  接管控制(黄攀峰系专著2025)、轮组饱和补偿。定位句：容量只作控制器内约束，从不前馈为捕获前判据；
  "先捕获后应对"范式反证任务级可行域缺位（引 Fallahiarezoodar & Zhu 2025 综述作 gap 权威出处）。
- II-C 任务级目标选择与工程准则：环境侧排序(Liou 2010→McKnight 2021→TOPSIS 2021→debris index 2025)
  vs 工程点值阈值(e.Deorbit ≤5°/s Jaekel 2018、CAT-IOD ≤1°/s、ClearSpace-1 换目标事件)。
  定位句："值不值得移"与"抓不抓得住"之间的方法学断层 = 本文位置；Virgili-Llop & Romano 2019 是唯一
  可行性-角动量系统报告(单质量比)——本文的直接对照基线。**Aghili 2024 必须显式划界：existence proof
  vs. feasibility boundary**；Sternberg 2018 + Aghili "同步⇒安全"隐含假设被本文 216 例定量反驳。
- II-D 抓取点选择与学习型方法（D类）：几何/可操作度选点、**西工大 MSD 2022 任务相容度选构型(最近亲，
  须逐条划界：雅可比椭球代理 vs 本文组合体冲量+容量+fail-closed)**、Das 2025 耦合SVD(轨迹层)、
  DRL 制导/消旋(可行性隐式化为成功率)、LLM-agent 无物理校验层(LLMSat/KSP 作者自陈需约束)。

**III. Problem Formulation**
- 系统定义：自由漂浮服务星(24 kg 12U)+6R 臂(4.70 kg B601)+非合作目标(22/150 kg)；SSOT 坐标系 S/M/E/T；
- 假设声明表（学 sim_07a A1–A7 风格）：瞬时完全非弹性刚化、恒角速目标、刚体主线（柔性=单向诊断）；
- 任务可行性定义：四门链（转速/轮组/推力器冲量/时间），M_PCS = min(五项归一化裕度)（CL06，注明项目定义）。

**IV. Methodology**
- IV-A 六维捕获冲量（式 3.3 组：r_com/H_pre/I_comb/ω⁺/ΔT + 3DOF 点捕获 Delassus 变体）；
  验证小节：25 项守恒/极限工况/独立 6×6 空间惯量交叉（CL16 方法学卖点：机器裁决+哈希+锚定回归）。
- IV-B 自由漂浮基座耦合（H_bb/H_bm/广义雅可比；19.20° 基线 CL09；3/5/6DOF 零空间结构 CL10）。
- IV-C 任务可行域构造（sim10 设计书 §1–4：无量纲化、几何类映射、四区域标签、解析 vs 精确双边界）。
- IV-D 可稳定性感知抓取评价（评价器契约、硬约束→单项→Pareto 三级、无加权总分；fail-closed 语义 CL12）。

**V. Simulation Setup**
环境（Python 3.13/numpy/scipy，确定性、种子、单线程钉扎）；对象参数表（SSOT）；阈值 registry（PROVISIONAL 声明+出处）；
实验矩阵：E-A sim_06 40例冲量、E-B sim_09 72例 G0/G1/G2、E-C E16 216例同步捕获、E-D sim_10 可行域扫描。

**VI. Results**（图表见 §4）
- VI-A 简化模型误差（CL02）→ VI-B 捕获≠消旋 + 章动（CL01/CL18）→ VI-C 几何最优≠系统最优（CL05）
- VI-D 执行机构架构分叉（CL04）→ VI-E 可行域主图与 216 例投影（CL03/CL13）→ VI-F 柔性激振时机效应
  （CL07，PARTIAL：单向模型限定词全文随行）。

**VII. Discussion**：可行域对任务设计的含义（服务星增重/预算放宽/低翻滚窗口三条可行化路径）；
fail-closed 决策哲学（UNKNOWN≠UNSAFE≠SAFE）；与学习型方法的关系（物理工具在前、学习在上层排序=展望）。

**VIII. Limitations**（直接从证据矩阵限定词列生成）：刚体主线（ANCF 候选级未认证 CL08 禁用）；
恒角速目标；阈值 PROVISIONAL；单向柔性；确定性设计点非随机样本（E16 统计解释受限）；未含视觉/接触柔顺。

**IX. Future Work**：E2 不确定性分位 M_PCS^robust；P0-B ANCF 认证后的刚柔可行域；
physics-grounded mission agent（CL15，仅此处出现）；B601 地面数字孪生（CL17 措辞纪律）。

## 3. 防过度声称检查表（写作时逐条过）

禁：ANCF已收敛/柔性排序可信｜已找到最优抓取点（fail-closed 下 Top-3 为空是正确行为）｜
"72/216 个方案物理不可行"（66/198 例是 IK 几何不可达）｜RNS/零空间轨迹（未逐轨迹验证，只说反作用最小化）｜
具身智能已实现｜HIL/微重力验证｜首次使用ANCF。
必带限定：可行域结论限"冻结 PROVISIONAL 阈值+当前候选空间"；19.20° 限"动力学基准机动（超限位）"；
92× 限"单向模型、面外下界"。

## 4. Figure 1–8 设计

| # | 图 | 科学目的 | 数据来源 | 预期结论 |
|---|---|---|---|---|
| Fig.1 | **任务可行域主图**（μ–ω̂ 四区域+双边界+两任务星标+216例投影） | 一图回答"什么目标值得抓" | sim_10 X1 + e16 CSV | 碎片深处不可行楔形区；卫星在轮组可行区 |
| Fig.2 | 系统总装+坐标系（fig_v01 精修） | 平台/接口/坐标系可信性 | VIZ-Gate 0 | 真实 B601+SSOT 链 |
| Fig.3 | 捕获前后动量分配+章动（CL01/CL18） | 捕获≠消旋的动力学证据 | sim_06 before_after_momentum | ω 3.0→3.06→峰值3.13°/s |
| Fig.4 | 标量 vs 矢量冲量误差场（CL02）+ 任务级放大（sim10 X4 δ_analytic） | 模型保真度为什么重要 | sim_06 CSV + sim_10 | 简化式在大杠杆处给出错误可行性判定 |
| Fig.5 | G1 vs G2 逐指标对比 + M_PCS 翻转（CL05） | 几何最优≠系统最优 | sim_09 fig_e1_g1_vs_g2 | 可操作度并列时 ω⁺ 减半 |
| Fig.6 | 执行机构预算图（CL04） | 架构分叉设计结论 | sim_08 budget_H_vs_wheels | 3.65 N·m·s=12×轮组 |
| Fig.7 | 柔性激振：锁定 vs 点捕获 ×f₁ 包络（CL07） | 锁定时机=控制变量 | sim_07a tip_response_matrix | ≈92×（限定词随行） |
| Fig.8 | 证据状态四类瓦片+门禁流水（CL12/CL16） | fail-closed 方法学与可复现性 | fig_v07 + gate JSONs | 科学门禁如何防止过度声称 |

## 5. 三条贡献定稿（2026-07-17 文献扫描后，61篇核查；诚实收窄见 landscape §5）

C1: *A six-dimensional plastic capture-impulse model — taking moments about the combined
center of mass with Steiner and r×mv coupling terms — is applied to task-level candidate
screening, and the systematic error of the widely used scalar shortcut ω=H/ΣI is
quantified at −2.9% to −12.3% (always optimistic).* 〔收窄：力学本身教科书级；新颖性=任务级
接入+误差量化用途。对标：D-Y 2004 / Raina 2021 / Zhang 2022(被批判对象)〕

C2: *To the best of our knowledge, the first dimensionless mission-feasibility map for
capture-and-detumbling under mass-ratio, angular-momentum, and actuator-capacity
constraints; a 216-case campaign including velocity-matched synchronized capture shows
the entire strategy family is systematically infeasible at μ=6.25 under a 2°/s budget —
refuting the implicit "synchronization ⇒ safe capture" assumption, since the Steiner and
r×mv terms do not vanish when the centers of mass are offset.* 〔强制划界：Aghili 2024 =
existence proof，本文 = boundary characterization；对照基线 Virgili-Llop & Romano 2019〕

C3: *A post-capture-stabilizability-aware candidate evaluation with fail-closed
semantics: candidates are ranked by combined-body quantities (ω⁺, wheel capacity,
propellant, flexible excitation) rather than kinematic proxies, exposing cases where
geometrically indistinguishable grasp points differ by 2× in post-capture rate; when no
candidate satisfies all frozen thresholds the framework reports infeasibility instead of
forcing a "best" choice.* 〔收窄：M_PCS 公式本身平凡，卖点="评价对象错位"发现+证据纪律；
须与西工大 MSD 2022 逐条划界〕

## 6. 三篇论文分工（战略确认）

P1（本文）=可行域主线（sim_06/08/10 + E16）｜P2 = stabilizability-aware grasping（sim_09/E1.5，
主打 CL05/CL06/CL10/CL11）｜P3 = physics-grounded embodied agent（未来，G3 之后）。竞赛作品合并展示。
