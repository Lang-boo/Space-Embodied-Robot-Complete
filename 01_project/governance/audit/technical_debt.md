# REORG05-A 技术债与认知债登记

> 审计起始基线：`1c9183dc113860d3dabf76f9ebad3c7b638c5cf9`；最终核验基线：`b75352c1c226c0f3e9a4bc9c469b766e06f41616`  
> 范围：项目入口、目录职责、状态传播、模块契约、配置可读性与依赖治理。  
> 边界：本文件只登记，不修复；负结果、科学限制和缺失实验不会被伪装成“代码债”。

## 1. 优先级定义

| 级别 | 含义 | 处理规则 |
| --- | --- | --- |
| P0 | 会破坏冻结证据、Gate 或可恢复性的立即风险 | 立即停止相关变更并处理 |
| P1 | 会让人或 Agent 得出错误当前状态的高风险认知债 | 下一次 docs-only 任务优先处理 |
| P2 | 可维护性、可发现性或配置治理问题 | 在不触碰科学结果的前提下分批处理 |
| P3 | 低风险一致性问题 | 比赛冻结后再统一 |

本次未发现新的 P0：Gate 文件、PDF、链接、主仓库与第三方仓库均保持完整。当前最高优先级是 P1 认知层同步。

## 2. P1：高优先级认知债

### TD-01：架构快照仍停留在 GIT-0 之前

- 类型：状态新鲜度 / provenance
- 影响：Agent 可能把已提交资产当作本地草稿，或把旧分支当作当前基线。
- 证据：
  - [system_architecture.md](../../../10_research/00_project_architecture/system_architecture.md) 仍写 HEAD `b4dd48a` 和分支 `feat/sim09-grasp-evaluator`；
  - competition、ASM-00、人工输入和七份架构文档仍被标为 `LOCAL_ONLY_UNTRACKED`；
  - 当前 HEAD 已是 `b75352c`，上述资产均已由 GIT-0 及其后继提交跟踪。
- 修复范围：只更新 Git provenance、tracking tier 和“当前数量”；不改科学 verdict、数值、Gate 或成熟度。
- 验收：当前资产不再被错误标成 local-only；一般性 local-only 治理规则继续保留。

### TD-02：仿真域 README 描述已不存在的旧路径

- 类型：入口错误 / path drift
- 影响：新人和 Agent 会去根目录寻找 sim_09 的 `src/tests/results/figures/tables`，并误认为 e15/e16 仍在根目录。
- 证据：[30_simulation/README.md](../../../30_simulation/README.md) 的“竞争期路径锁定例外”与 REORG04 后磁盘结构相反。
- 修复范围：仅改 README；不移动模块，不重写任何结果中的历史路径。
- 验收：README 指向 `30_simulation/sim_09_grasp_evaluator/`、`e15_*`、`e16_sync_capture/` 的当前位置，并说明历史证据已完成 path-only refreeze。

### TD-03：缺少唯一、机器可读且只引用 Gate 的 CURRENT_STATE

- 类型：SSOT / 状态传播
- 影响：状态分别出现在架构快照、知识库、比赛汇报和 Gate 中，手写数字会随提交漂移。
- 当前相关文件：
  - [research_state_v4.md](../../../10_research/research_state_v4.md)；
  - [knowledge_base current_state.md](../../../10_research/knowledge_base/project_context/current_state.md)；
  - [simulation_scenario_map.md](../../../10_research/00_project_architecture/simulation_scenario_map.md)。
- 原则：Gate JSON 继续是科学 verdict 权威；新 `module_status.yaml` 只能保存 Gate 路径、机器字段镜像、证据类别、授权位和最后核验 HEAD，不能发明第二套判定。
- 修复前置：先由项目负责人批准 CURRENT_STATE 的所有权和更新规则，避免新增平行 SSOT。

### TD-04：重组完整性 PASS 与科学 Gate PASS 的语义易混淆

- 类型：claim governance
- 影响：把“15 份 Gate 文件迁移完整”误报为“15 个科学 Gate 全通过”，造成比赛汇报夸大和下游越权。
- 证据：[reorg04_validation.json](../reorg04_validation.json) 的 Gate 检查是 `path_only_verified=true`、`non_path_difference_count=0`；当前科学 Gate 明确包含 `REPEAT` 和 `BLOCKED`。
- 修复范围：所有状态页并列展示：
  1. 证据完整性；
  2. 机器 verdict；
  3. 证据分类；
  4. 授权位。
- 验收：任何页面都不能只用一个绿色“PASS”覆盖四层含义。

## 3. P2：中优先级工程债

### TD-05：模块入口契约不一致

- 类型：可发现性 / Agent 上下文成本
- 现状：`30_simulation/` 下 20 个子目录中：
  - 7 个有标准 `README.md`；
  - 6 个有 `README_sim_*.md` 等历史入口；
  - 7 个没有模块 README（`common`、sim_01–04、sim_09、sim_12）。
- 风险：需要打开源码和多个结果文件才能判断模块目的、权威 Gate 和限制。
- 建议：增加薄 `README.md`，字段固定为：科学问题、输入、输出、依赖、权威 Gate、当前 verdict、限制、允许动作、禁止动作。
- 禁止：为追求形式统一而移动、重命名或合并模块。

### TD-06：provisional 参数与冻结锚点分散

- 类型：配置治理 / 可复现性
- 已确认例子：
  - `20_engineering/config/coupled_scene/scene_A2_capture.yaml` 的接触时间参数仍 provisional；
  - `20_engineering/config/coupled_scene/coupled_model_v0.yaml` 的面板参数仍 provisional；
  - `20_engineering/config/attitude_stab/attitude_stab_v0.yaml` 的执行器参数仍 provisional；
  - `30_simulation/e15_core_coverage/config/threshold_registry_core_v1.yaml` 明示 registry status 为 provisional；
  - 150 kg 等冻结锚点在若干脚本和配置中重复出现。
- 风险：将来“转正”时可能只修改一处，导致 Gate、报告和代码静默分叉。
- 建议顺序：先生成参数来源/消费者清单，再设计一致性测试；不要在冻结期强行集中配置。
- 重要边界：重复出现不自动意味着错误，一部分是有意保留的冻结锚点。

### TD-07：一个首方 YAML 当前无法被通用解析器读取

- 类型：配置语法
- 文件：`20_engineering/config/visualization/scene_manifest_v1.yaml`
- 位置：第 142 行；纯文本中的冒号未加引号。
- 当前状态：REORG04 已登记为迁移前存在的已知例外，当前内容与 path-transformed baseline 一致。
- 影响：严格 YAML 工具无法读取整个 scene manifest。
- 建议：另立 docs/config-only 修复任务；修复前记录原 SHA-256，并证明没有改变语义字段。
- 本次处理：不改。

### TD-08：当前汇报文档的版本来源已过期

- 类型：报告 provenance
- 文件：[航天工程与空间具身智能机械臂_研究进度与文献综合汇报_20260722.md](../../../01_project/competition/航天工程与空间具身智能机械臂_研究进度与文献综合汇报_20260722.md)
- 现状：文档写 HEAD `b4dd48a` 并列出“未跟踪本地材料”，但文档和这些材料现已在 GIT-0 中提交。
- 建议：不要悄悄覆盖历史叙述。二选一：
  1. 在顶部明确写成“GIT-0 前快照”；或
  2. 生成新的 current report，并让旧文档进入 archive。
- 前置：项目负责人选择报告的历史快照策略。

### TD-09：长耗时审计期间的并行提交需要双端基线核验

- 类型：并行工作区写入 / provenance
- 现状：本审计从 `1c9183d` 开始；期间外部任务提交 `b75352c`，只新增 6 张阅读卡并更新 `INDEX.md`，committed 卡片数由 23 变为 29。
- 本次处置：复核父子提交关系与变更范围；确认没有 Gate、仿真、配置或目录结构变化；最终报告以新 HEAD 为核验基线。
- 建议：所有超过数分钟的审计都同时记录 start HEAD 和 end HEAD；若两者不同，必须检查 intervening commits 后才能发布报告。
- 边界：本审计只确认并行提交的路径范围和版本状态，不对 6 张卡片的学术内容重新裁决。

## 4. P3：低优先级一致性债

### TD-10：第三方仓库数量存在两种合法口径

- 全部嵌套 Git 仓库：17（9 vendor + 8 external）；
- 文献 manifest 的研究仓库登记：10（9 vendor + 1 个复用的 SpaceRobotEnv）。

两者都可用，但必须在数字旁写清口径。建议在 `80_third_party/README.md` 增加固定说明。

### TD-11：多个胶囊使用通用 runner 名称

- 现状：首方范围内有 15 个 `run_all.py` 和 1 个 `run_tests.py`。
- 风险：在日志、终端历史或 Agent 指令中只说“运行 run_all.py”时存在歧义。
- 当前核验：按字节哈希检查，没有发现完全相同的 Python 文件，也没有发现完全相同的 YAML 文件。
- 结论：这是命名/调用可读性债，**不是已证实的重复代码债**。
- 建议：文档与命令始终使用完整模块路径；冻结期不改 runner 文件名。

## 5. 不应误列为技术债的科学状态

以下项目是已知科学边界或外部阻塞，不应通过“重构”消除：

| 项目 | 正确分类 | 当前事实 | 合法解锁方式 |
| --- | --- | --- | --- |
| sim_09 E1.5 | `NEGATIVE_RESULT` | `REPEAT_E1_5`、SAFE=0 | 新预注册实验或新证据，不是改文案 |
| e15 core | `NEGATIVE_RESULT` | 覆盖 PASS、科学 REPEAT、安全候选 0 | 新候选/阈值来源必须先注册 |
| e15 ANCF | `NEGATIVE_RESULT` | `REPEAT_ANCF_CERTIFICATION` | 补齐跨解算器与理论证据合同 |
| CTRL-01 / Wave 1 | `NEGATIVE_RESULT` | `REPEAT` / `WAVE1_REPEAT` | PI CP6 或新 Wave 合同 |
| ASM-00 | `BLOCKED` | 缺接口与参数，科学执行未授权 | HAG-A、RF/SSOT 参数和接口资格审查 |
| VLA | `PLANNED` | 未实现、未授权 | 独立立项，不在整理任务中实现 |
| H0–H3 硬件链 | `BLOCKED` | 未启动，B601 运动未授权 | 真实硬件、场地和安全合同 |
| `gerstmayr2013ancfreview` | `BLOCKED` | 缺本地全文 | 合法获取 DOI `10.1115/1.4023487` 全文 |

## 6. 已被明确拒绝的“修复”

- 不恢复根级 `sim/`、`config/`、`docs/`、`results/`、`pdf/` 等旧目录。
- 不移动或合并 sim_09、e15、e16 等冻结模块。
- 不以代码清理为由重算 Gate。
- 不把 `REPEAT`、`LIMITED` 或 `BLOCKED` 改写成 PASS。
- 不创建与 Gate JSON 竞争的第二套科学判定。
- 不因为任务中曾引用不存在的 `project_status_latest.md` 就创建平行 SSOT；应继续使用既有状态入口，直到 CURRENT_STATE 所有权正式冻结。
- 不实现 VLA，不实现装配，不发出硬件命令。

## 7. 建议处理顺序

1. TD-01、TD-02、TD-04：同步当前文档与术语，零科学文件改动。
2. TD-03：冻结 CURRENT_STATE schema 和所有权。
3. TD-05：为缺入口模块增加薄 README。
4. TD-06、TD-07：仅做配置审计和独立修复提案。
5. TD-08、TD-09、TD-10、TD-11：统一报告与统计口径。

执行门槛和验收条件见 [next_reorg_plan.md](./next_reorg_plan.md)。
