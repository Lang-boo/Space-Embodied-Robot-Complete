# SmallSat Panel Patterns

> `TRANSFER_CLASS: SERVICEABILITY_AND_SECONDARY_STRUCTURE_ONLY`

## 可迁移模式

- 面板和主承力结构分离；
- 每块面板有唯一名称、配置状态、拆卸方向和工具接近 owner；
- 面板开口、设备托盘和线束通道由独立 keepout 管理；
- 面板属性中记录来源、设计状态和禁止升级的物理结论；
- 在装配树中保留“关闭、拆除、维护”视图。

## V2 转换

六面 panel set 仅作为可拆卸结构提案。B3 可先建立外形和拆卸方向，不可在没有来源时选择厚度、材料、紧固件、锁闩和公差。

## 审查问题

1. 面板是否错误承担了主反力路径？
2. 拆卸方向是否与机械臂、太阳翼或设备 keepout 冲突？
3. 是否存在必须先拆多个无关部件才能接近的维护链？
4. 面板质量是否有唯一 owner，还是仍应保持 null？

来源：`NASA_SMALLSAT_SOA_2026_LOCAL`、`ORESAT_STRUCTURE_FIXED`。
