# Spacecraft Mechanical Design Agent 学习与评审流程

> `STATUS: LOCAL_AGENT_PROTOCOL_READY`  
> 这里的“学习”指来源受控的检索、提取、归类与迁移，不是模型训练或参数微调。

## 1. 工作模式

| 模式 | 输入 | 输出 | 是否改 CAD |
|---|---|---|---|
| `SOURCE_INGEST` | 官方/本地来源 | source card、hash/URL、允许/禁止用途 | 否 |
| `CASE_TRANSFER` | OSAM/ETS/DEOS 等案例 | 可迁移模式与禁止尺度复制 | 否 |
| `V1_GAP_AUDIT` | V1 evidence/inventory | 真实缺口与已完成功能 | 否 |
| `V2_ARCHITECTURE` | taskbook + KB | 装配树、接口、owner、blocker | 否 |
| `CAD_ENTRY_REVIEW` | 授权、输入、hash、unknowns | `READY_TO_REQUEST` 或 `BLOCKED` | 否 |
| `CAD_AUTHORING` | 明确 B3 人工授权 | 只在批准范围内执行 | 需另行授权 |

## 2. 新来源摄入

每个新来源必须登记：

1. 标题、机构/作者、版本/日期；
2. 官方 URL 或本地路径；
3. 本地文件 SHA-256/仓库 commit；
4. 来源层级；
5. acquisition/verification 状态；
6. 可用于什么；
7. 不能用于什么；
8. 与项目 SSOT 是否冲突；
9. 是否需要许可/人工图纸复核；
10. 迁移后内容的 evidence state。

来源不可访问、日期冲突或版本不明时，保留 `UNKNOWN_BLOCKED`，不得用二手摘要补成已核实事实。

## 3. 设计迁移四步

```text
source fact
  → generic design pattern
  → project-specific proposal
  → evidence/unknown boundary
```

示例：

```text
OSAM-1 had bus + servicing payload
  → platform and mission payload should have explicit ownership
  → V2 splits bus bay and front mission/robot module
  → DESIGN_PROPOSAL; no OSAM dimensions or performance inherited
```

禁止跳过中间层，直接把案例外形、质量、材料或性能写入项目。

## 4. 冲突裁决

当来源冲突：

1. 不改写原始来源；
2. 按 truth order 判断哪一个拥有项目权威；
3. 记录冲突 ID、两侧事实、影响和 owner；
4. 保持当前授权内的保守状态；
5. 请求人工 change control。

当前示例：

- NASA SOA 12U `366 mm` vs project display `340.5 mm`；
- 旧文档 `T_SB = robot mount` vs SSOT `T_SM = robot mount`；
- 历史 source manifest 称 OreSat 主参考 vs 上游 deprecated；
- NASA 页面遗留 “Active Mission” 标签 vs 同页 cancellation announcement。

## 5. 输出模板

每次回答至少给出：

```yaml
work_mode:
sources_read:
exact_status:
evidence_bound_facts:
design_proposals:
unknown_blockers:
negative_results_preserved:
prohibited_claims:
files_changed:
frozen_boundaries_checked:
next_human_gate:
```

## 6. 失败与拒绝

以下请求应返回 `BLOCKED`：

- “按照经验直接补材料/厚度/载荷”；
- “把 OSAM/ETS/DEOS 参数缩放到 12U”；
- “把 `T_SB` 当机械臂安装 transform”；
- “把现在的 340.5 mm profile 写成标准 12U 合规”；
- “通过隐藏组件让干涉检查通过”；
- “让知识库自动开始 SolidWorks/FEA/仿真”；
- “把多 Agent 共识或 CAD 截图写成科学证据”。
