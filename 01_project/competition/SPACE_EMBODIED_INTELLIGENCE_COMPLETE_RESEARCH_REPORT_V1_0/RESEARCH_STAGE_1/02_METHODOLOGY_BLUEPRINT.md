# 方法学蓝图

**阶段：** Academic Pipeline Stage 1  
**版本：** V1.0  
**日期：** 2026-07-30  
**状态：** `METHODOLOGY_BLUEPRINT_COMPLETE`

## 1. 方法定位

本研究采用**实用主义范式下的工程设计科学方法**，结合：

1. 结构化研究现状综述；
2. 项目机器证据审计；
3. 版本化工程案例研究；
4. 双任务跨案例模式匹配；
5. 失效闭合与可追溯性评价。

本研究不是人体研究，不需要 IRB；也不会在未形成完整检索记录时自称“PRISMA 系统综述”。文献部分在第二阶段按结构化综述执行，项目部分按证据门控工程案例研究执行。

## 2. 研究设计

### 2.1 分层案例设计

| 案例 | 角色 | 当前证据边界 |
|---|---|---|
| 案例 A：非合作目标捕获及捕获后处置 | 主验证案例 | 可使用 sim_05–sim_12、SAFE-00、CTRL 和 Wave 1 的既有证据；不能声称完整碎片清除 |
| 案例 B：预制接口模块在轨装配 | 迁移/反事实压力测试案例 | 只评价框架迁移、缺口和重新资格化需求；ASM-00 仍为 BLOCKED |

双案例不是两个同成熟度的“成功示范”。案例 A 用于重建并评价当前物理证据链；案例 B 用于检验该链条的可迁移边界和防止 PASS 误继承。

### 2.2 分析单元

最小分析单元定义为一个版本化决策包：

```text
D = {
  state x,
  candidate action a,
  parameter set theta,
  model version and applicability domain,
  evidence set and provenance,
  gate vector g,
  binding gate,
  SAFE / UNSAFE / UNKNOWN,
  ALLOW / MODIFY / WAIT / BACKOFF / ABORT,
  reason code,
  validity and authorization state
}
```

只有当这些字段能够共同回溯到同一候选和同一证据版本时，才认为该裁决具有可追溯性。

## 3. 数据与证据来源

### 3.1 项目证据

证据权威顺序如下：

1. 机器 Gate JSON、原始结果、绑定哈希和授权字段；
2. 冻结配置、合同、参数来源和适用域；
3. 当前项目状态报告与模块卡；
4. 既有章节草稿和演示材料；
5. 历史总结与记忆。

关键机器入口包括但不限于：

- `30_simulation/sim_10_mission_feasibility/results/sim_10_gate_check.json`
- `30_simulation/sim_11_coupled_dynamics/results/sim_11_gate_check.json`
- `30_simulation/sim_12_strategy_feasibility/results/sim_12_gate_check.json`
- `30_simulation/safety_00_runtime_gate/results/safety_00_gate_check.json`
- `30_simulation/control_01_end_effector_tracking/results/control_01_gate_check.json`
- `30_simulation/control_02_base_attitude/results/control_02_gate_check.json`
- `10_research/partner_requirement_closure/wave1_results/wave1_gate_check.json`
- `30_simulation/asm_00_interface_preflight/results/asm_00_gate_check.json`
- B601 接口与原生运动候选目录中的当前 Gate。

### 3.2 文献证据

第一阶段本地知识库完整性审计结果：

| 项目 | 数量 | 使用规则 |
|---|---:|---|
| 唯一题录 | 45 | 作为 canonical 检索入口 |
| 本地 PDF | 44 | 文件存在不等于已经逐页精读 |
| PDF SHA-256 | 44/44 一致 | 本次完整性核验通过，不等于内容主张已经绑定 |
| 完整阅读卡 | 29 | 可在核验页面定位后绑定主张 |
| PDF 待精读 | 15 | 第二阶段补核心阅读卡或逐页定位 |
| 缺全文 | 1 | `gerstmayr2013ancfreview`，不得假装已读全文 |
| claim-evidence 账本 | 0 | 当前没有文献主张正式晋升为 `CLAIM_BOUND` |

文献权威顺序为：

`PDF + manifest SHA → manifest / refs.bib → 官方题录或 DOI 页面 → 页面定位阅读卡 → 派生综述 → 历史总结`

文献用于解释领域现状、理论和方法，不用于替换项目 Gate 或硬件证据。

## 4. 第二阶段检索方案

### 4.1 主题簇

1. 自由漂浮空间机器人动力学、广义雅可比与动量耦合；
2. 非合作目标抓捕、碎片清除和捕获后稳定；
3. 有限持续接触、柔顺抓取、柔性附件与耦合动力学；
4. 在轨服务、装配与制造，模块化接口和柔顺插接；
5. 运行时保障、安全过滤、失效闭合决策和证据可追溯；
6. 具身智能、VLA/LLM Agent 在高风险机器人操作中的角色边界；
7. 数字线程、数字孪生和模型有效性治理。

### 4.2 核心查询式

查询将按数据库语法适配，主干包括：

```text
("free-floating space robot" OR "free-flying space robot")
AND (manipulation OR capture OR momentum)

("active debris removal" OR "non-cooperative target")
AND (robotic capture OR detumbling OR post-capture)

("on-orbit assembly" OR "in-space assembly" OR ISAM)
AND (robotic OR modular OR "compliant insertion")

("runtime assurance" OR "safety filter" OR "fail-safe")
AND ("robot manipulation" OR autonomous robotics)

("embodied AI" OR "vision-language-action" OR "LLM agent")
AND robotics AND (safety OR physics OR verification)
```

### 4.3 来源优先级

1. 同行评议论文和综述的 DOI/出版社页面；
2. NASA NTRS、NASA ISAM、ESA 等机构一手技术资料；
3. IEEE、AIAA、ASME、Elsevier、Springer、MDPI 等正式出版入口；
4. Crossref 等题录核验入口；
5. 项目官方页面仅用于任务状态和项目事实，不替代学术方法证据。

### 4.4 时间与纳排标准

- 经典理论不设起始年份；
- 研究现状重点覆盖 2018-07-30 至 2026-07-30，并补入奠基文献；
- 纳入与研究问题直接相关、可核验题录、方法或结论边界明确的来源；
- 排除无法确认出处的二次转载、无方法细节的宣传稿、把地面固定基座实验直接外推为微重力等效的材料；
- 对取消、结束或状态发生变化的飞行项目，使用当前官方页面核验，不沿用过时叙述。

### 4.5 检索记录

第二阶段将保存：

- 数据库/网站、查询式、查询日期；
- 命中数、去重数、纳入/排除理由；
- PDF/题录/阅读卡状态；
- 页面定位、主张、限制和项目映射；
- 冲突来源和最终裁决。

在记录未完整前，只称“结构化现状综述”，不称“系统综述”。

## 5. 项目证据分析流程

### 步骤 1：状态审计

对每个候选主张确认：

- 原始 Gate verdict；
- `next_stage_authorized` 或同等授权字段；
- 输入与模型哈希；
- 参数来源与有效期；
- 适用域；
- 负结果、`UNKNOWN` 和 provisional 条件。

### 步骤 2：声明—证据绑定

为报告中的每个重要结论建立：

```text
claim_id
claim_text
evidence_source
evidence_state
applicability_domain
forbidden_extension
downstream_impact
```

裁决使用：

- `CONFIRMED`
- `CORRECTED`
- `UNSOURCED_BLOCKED`

### 步骤 3：Gate 向量重建

对碎片捕获案例至少分析：

```text
g = [
  geometry / kinematics,
  post-capture rate,
  momentum capacity,
  propulsion resource,
  contact,
  flexibility,
  control,
  provenance / authorization
]
```

不得用一个综合分数掩盖哪个 Gate 绑定。FLEX 不在判据中时保持 `UNKNOWN_NOT_IN_CRITERIA`。

### 步骤 4：策略—约束模式匹配

对 S1、S2、S3a、推力器辅助和 ABORT 等候选，比较：

- 当前 binding Gate；
- 候选对接触冲量、捕获后角动量、姿态速率和资源账本的影响；
- 被拒绝候选的 reason code；
- 结果对冻结参数与适用域的依赖。

### 步骤 5：失效闭合评价

主要评价指标：

| 指标 | 含义 |
|---|---|
| `unknown_allow_count` | 关键 UNKNOWN 是否被错误转为 ALLOW |
| bypass success count | 是否存在绕过物理 Gate 或安全核的成功路径 |
| provenance completeness | 决策证据是否可完整回溯 |
| deterministic replay consistency | 相同证据包是否产生相同裁决 |
| negative-result retention | CTRL-01、Wave 1 等负结果是否在上层报告中被保留 |
| cross-task PASS leakage | 碎片捕获 PASS 是否被错误继承到装配 |

这些指标只评价当前冻结合同和案例，不外推为飞行认证。

### 步骤 6：装配迁移压力测试

使用 Q6 与 ASM-00 检查主框架在以下新问题上是否需要扩展：

- 接口几何、公差、导向和摩擦；
- 连续多点接触、楔紧和卡滞；
- 5D 接近到 6D 锁紧的状态切换；
- 锁紧后的质量、惯量、拓扑和柔性更新；
- 九项成功判据和同一运行证据绑定；
- HAG/AG 授权语义。

输出是“可迁移/需重资格化/当前阻塞”的矩阵，不是装配成功率。

## 6. 分析方法

### 6.1 证据状态综合

按 `VERIFIED / LIMITED / PROVISIONAL / UNKNOWN / NEGATIVE_RESULT / BLOCKED` 分类，不将数量通过率替代机器 verdict。

### 6.2 跨案例模式匹配

比较两条任务线：

- 共享：自由漂浮耦合、状态/动作合同、资源账本、候选层、安全核、证据回放；
- 特定：目标合作性、末端工具、接触模型、终态、成功定义和任务 Gate。

### 6.3 反例与矛盾分析

负结果和不符合直觉的案例作为主要证据，而非附录异常：

- 低接触冲量未必降低捕获后姿控负担；
- 刚体 Gate PASS 不覆盖柔性；
- 测试计数通过不覆盖 Wave 1 的原始 `REPEAT`；
- 局部 CAD/URDF 一致不等于机械接口闭合；
- 规划完成不等于装配科学执行授权。

### 6.4 叙事综合

最终报告以“研究问题—理论—项目证据—反证—边界—下一 Gate”组织，不按文件夹顺序堆叠材料。

## 7. 有效性与可靠性

| 威胁 | 风险 | 控制措施 |
|---|---|---|
| 构念有效性 | “安全”“智能”“数字孪生”含义漂移 | 给出操作性定义、成熟度和授权边界 |
| 内部有效性 | 框架用自己的 Gate 循环证明自己 | 把结果限定为设计科学案例评价；保留独立负例、反例和未通过项 |
| 外部有效性 | 冻结数字案例被外推到真实航天器 | 明确模型域、参数状态和硬件缺口 |
| 迁移有效性 | 碎片捕获结论直接迁移到装配 | 框架复用与 PASS 继承分离，装配独立 Gate |
| 文献有效性 | 二手综述或旧项目状态被当作当前事实 | 优先 DOI、正式论文和官方当前页面 |
| 可靠性 | 同一结论无法重现 | 使用版本、哈希、原始 Gate 和确定性回放 |
| 报告偏差 | 只展示 PASS | 强制纳入 `REPEAT / BLOCKED / UNKNOWN / ABORT` |

## 8. 伦理、安全与开放科学

- 不涉及人体或可识别个人数据；
- 空间目标抓捕与自主操作具有潜在双重用途，报告不提供规避授权或部署攻击性任务的操作细节；
- 具身模型不得直接输出执行机构命令或安全授权；
- AI 辅助写作、检索和图表生成在报告方法附录披露；
- 建议将最终研究协议、查询记录、claim ledger 和报告版本进行哈希封存；
- 若未来新增仿真或实验，应另立预注册合同并明确冻结输入、门限和停止规则。

## 9. 完整报告结构

| 章 | 内容 | 研究功能 |
|---|---|---|
| 1 | 绪论与研究现状 | 建立问题、缺口、RQ 和贡献边界 |
| 2 | 理论基础与总体方法 | 定义自由漂浮耦合、证据 Gate 和失效闭合 |
| 3 | 系统架构与双任务合同 | 建立候选—评估—授权—执行链 |
| 4 | 平台与机械数字线程 | 对齐 URDF、CAD、仿真与物理未知项 |
| 5 | 碎片捕获主验证案例 | 可行域、有限接触、策略和 binding Gate |
| 6 | 控制、安全核与负结果 | SAFE、CTRL、Wave 1 和错误放行分析 |
| 7 | 在轨模块装配迁移案例 | Q6、ASM-00、接口与重新资格化 |
| 8 | 具身智能与数字孪生边界 | 候选层、Physics Tool、DT2–DT4 |
| 9 | 综合讨论与研究贡献 | 回答 RQ、反例、有效性和迁移边界 |
| 10 | 结论、局限与下一 Gate | 结论上限、阻塞项和研究路线 |

## 10. 第二阶段完成判据

1. 所有关键项目主张可回溯到当前机器证据或明确标记为规划；
2. 所有研究现状结论具有核验过的正式来源；
3. 文献证据和项目 Gate 不相互替代；
4. 负结果和 `UNKNOWN` 不被摘要或结论翻转；
5. 装配章节不出现未经授权的成功声明；
6. 具身智能章节不出现“端到端控制已经实现”的暗示；
7. 参考文献、图表、公式和 LaTeX 编译通过；
8. PDF 逐页检查无乱码、越界、断图、空白页或引用错位。
