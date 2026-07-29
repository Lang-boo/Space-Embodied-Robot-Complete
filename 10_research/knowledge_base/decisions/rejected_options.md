# 已拒绝或暂不采用的路线

| 选项 | 当前裁决 | 原因 | 何时可重新审议 |
|---|---|---|---|
| 让 VLA/大模型直接输出关节力矩或推进器命令 | `REJECTED` | 绕过确定性求值、SAFE 和人工授权 | 不作为当前架构选项；未来也必须保留不可绕过的安全链 |
| 把测试 PASS 当作 scientific Gate PASS | `REJECTED` | 软件合同与科学适用域不是同一层级 | 不重新审议 |
| 为获得 PASS 而放宽阈值、删除 FAIL 或隐藏 REPEAT | `REJECTED` | 破坏冻结证据和可审计性 | 不重新审议 |
| 把离线 DT2 展示称为实时数字孪生 | `REJECTED` | 没有实时状态流、双向设备命令或 HIL Gate | DT3/DT4 资格链完成后另立裁决 |
| 把 `30_simulation/asm_00_interface_preflight/` 当作正式 SSOT | `REJECTED` | 当前只是缺接口与授权的 fail-closed preflight | HAG-A/B、RF 与正式 SSOT v1 闭合后重新命名和资格化 |
| 竞争期迁移 sim_09、e15/e16 或 ASM-00 历史胶囊 | `DEFERRED` | 路径已进入 Gate、测试、manifest 或冻结合同 | 比赛冻结解除、完整 path manifest 和 Gate 哈希复验获批后 |
| 创建第二份 `project_status_latest.md` 作为平行真值 | `REJECTED` | 会与现行 `research_state_v4.md` 形成职责冲突 | 只有正式治理任务明确替换 canonical 指针时 |
| 把 44 份 PDF 写成 44 篇已精读 | `REJECTED` | 归档完整性不等于阅读成熟度 | 补齐阅读卡后按新统计更新 |
| 依赖未授权装配结果支撑当前竞赛主线 | `REJECTED` | ASM-00/01/02 尚未形成正式科学结果 | Wave A 通过独立 Gate 后再评估是否进入后续版本 |
| 在根目录新建 `physics_agent/` 并复制动力学、论文和 Gate | `REJECTED` | 破坏根目录治理并制造平行 SSOT | 使用 `10_research/knowledge_base/physics_agent/` 薄路由 |
| 把 Physics Tool 草案称为 “Physics Foundation Model” | `REJECTED_AS_PREMATURE_LABEL` | 当前无正式 SSOT、实现、训练对象、泛化协议或独立评价 | 若未来另有模型研究合同与证据，再独立裁决术语 |
| 立即并行搭建 MuJoCo、PyBullet、ROS 2 和 Isaac Sim | `DEFERRED_TOOL_EVALUATION` | 当前禁止新仿真，多栈先行会扩大验证面且不回答已冻结科学问题 | 明确单一可证伪问题、工具缺口、锚点与实施授权后选最小工具 |
| 用新的“博士 Q1–Q3”覆盖现有 Q1–Q6 | `REJECTED` | 会破坏既有问题编号、证据和论文映射 | 作为 RT-A/RT-B/RT-C 长期主题保留，不重编号 |

来源见 [`system_architecture.md`](../../00_project_architecture/system_architecture.md)、[`competition_storyline.md`](../../00_project_architecture/competition_storyline.md) 和 [`simulation_scenario_map.md`](../../00_project_architecture/simulation_scenario_map.md)。
