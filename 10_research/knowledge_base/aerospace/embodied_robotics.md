# 空间具身智能的当前边界

## 项目中的含义

当前“具身智能”不是端到端模型直接控制机械臂，而是一个受物理模型、证据状态和安全门约束的候选生成层。

允许的 L4 输出：

- 任务语义和目标解释；
- 候选技能或动作序列；
- 需要调用的确定性物理工具；
- 证据缺口、失败原因和恢复建议。

禁止的 L4 输出：

- 直接关节力矩、速度或位置命令；
- 推进器点火命令；
- 绕过 SAFE 的执行授权；
- 把 UNKNOWN、缺失值或 provisional 参数伪装为已知安全值。

## 安全数据流

`候选生成 → 任务可行性/世界模型求值 → SAFE fail-closed 裁决 → 已授权确定性控制`

当前只完成候选层的架构规划。VLA 实体、工具闭环、对照实验、硬件执行和飞行资格均不存在。

## 文献与开源资产的正确解释

- SpaceMind、VLA 综述、OpenVLA 和 OpenPI 用于理解任务分解、动作表示与工具编排候选。
- 外部仓库已经克隆或固定提交，只表示方法参考入口存在，不表示已经集成、训练、复现或通过项目 Gate。
- SPEED/SPEED+ 只登记为未来位姿估计域差评估资源，当前未按项目协议下载和执行。

## 重新考虑实现的前置条件

1. 候选动作 schema、工具合同与来源追踪完成；
2. 所有候选必须经过现有 L0/L3 求值与 L1 SAFE；
3. UNKNOWN 默认拒绝，禁止模型直接拥有执行权限；
4. 建立离线对照、故障注入和人工授权 Gate；
5. 若进入硬件，先完成 H0–H3 资格链。

本阶段禁止实现 VLA。

## 入口

- [`system_architecture.md`](../../00_project_architecture/system_architecture.md)
- [`digital_twin_plan.md`](../../00_project_architecture/digital_twin_plan.md)
- [`agent_management_plan.md`](../../00_project_architecture/agent_management_plan.md)
- [`manifest.yaml`](../../../50_literature/references/manifest.yaml)
