# Service Vehicle Architecture Patterns

> `TRANSFER_CLASS: HISTORICAL_ARCHITECTURE_CONTEXT_ONLY`

## 通用分解

历史在轨服务项目可以支持以下功能分解：

```text
servicer bus
  + rendezvous/navigation
  + perception
  + robotic manipulation
  + tool/end-effector interface
  + target interface
  + ground/mission operations
```

任务状态应继续拆成接近、对准、捕获、稳定、操作和转移；自由飞行与自由漂浮也必须分别建模和表述。

## V2 转换

- 将 bus、B601、perception、end-effector、target 和 ground-system 作为不同职责域；
- 让 CAD 只表达接口、空间和可维护性，不替代感知、控制或任务成功证据；
- 将任务技能层和物理 primitive 层保持在研究合同中，不把它们硬编码为机械结构；
- 目标对象当前仅作 excluded/reference，不进入主动装配。

## 历史状态限制

- OSAM-1 仅作取消项目的历史架构案例，不能声称其完成飞行演示；
- ETS-VII 用于理解 chaser/target、交会对接和空间机器人角色，不提供 V2 尺寸或性能；
- DEOS 用于任务阶段、捕获稳定和 free-flying/free-floating 区分，不提供 V2 物理真值。

来源：`NASA_OSAM1_CURRENT_STATUS`、`NASA_OSAM1_CDR_ARCHITECTURE`、`JAXA_ETS_VII`、`DLR_DEOS`。
