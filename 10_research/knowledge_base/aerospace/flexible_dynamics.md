# 柔性动力学与接触带宽

## 零基础说明

空间机械臂任务中的柔性来源可以包括帆板、柔性臂、连接接口和接触柔顺性。刚体模型能回答动量和大尺度姿态问题，但不能自动代表柔性振铃、应变能、接触峰值力或多模态响应。

项目当前同时使用三类边界概念：

- FFR：浮动参考系柔性多体路线，适合在刚体平台上加入柔性部件；
- ANCF：绝对节点坐标路线，可描述大变形柔性体，但必须经过跨求解器和收敛认证；
- 有限接触带宽：用具有持续时间的接触窗替代理想瞬时冲量，以避免对模态能指标的不适定解释。

## 当前证据状态

| 资产 | 状态 | 含义 |
|---|---|---|
| sim_07 | `LIMITED + FROZEN` | ANCF 组件级响应已计算；不能外推到候选级认证 |
| e15 ANCF | `NEGATIVE_RESULT + FROZEN` | 跨求解器差超过冻结门槛，保持 `REPEAT_ANCF_CERTIFICATION` |
| sim_11 | `LIMITED + FROZEN` | 有限接触带宽支路通过，但帆板参数与名义接触时间仍 provisional |
| sim_10/sim_12 | `VERIFIED + FROZEN` | 当前可行域和策略 Gate 通过各自合同，但 FLEX 未入判据 |

## 文献边界

- `yoshida1999vibrationsuppression` 是当前 manifest 中 RNS 与柔性抑振的直接桥接条目。
- `nenchev1999flexiblerns` 支撑柔性结构安装机械臂的反作用零空间理论背景。
- `gerstmayr2008elasticline` 与 `gerstmayr2023exudyn` 用于 ANCF 表示和工具交叉验证背景。
- `gerstmayr2013ancfreview` 仍缺本地全文，只能登记元数据缺口，不能转述其全文结论。

## 合法重跑触发器

- 实测帆板质量、模态、刚度或阻尼转正；
- 实测 B601 夹爪接触时间替换 provisional 值；
- 新的核心安全刚体候选进入候选级柔性认证；
- 另行批准的独立求解器对拍协议。

触发器出现后仍需建立新版本、预注册和独立 Gate；不能回改冻结结果。

## 入口

- [`simulation_scenario_map.md`](../../00_project_architecture/simulation_scenario_map.md)
- [`dual_mission_literature_synthesis.md`](../../on_orbit_assembly/dual_mission_literature_synthesis.md)
- [`manifest.yaml`](../../../50_literature/references/manifest.yaml)
