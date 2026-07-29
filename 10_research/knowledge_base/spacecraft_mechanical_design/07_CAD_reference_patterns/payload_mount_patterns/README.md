# Payload Mount Patterns

> `TRANSFER_CLASS: INTERFACE_VOLUME_KEEPOUT_PATTERN`

## 三对象法

每个尚未选型的载荷或设备必须拆成：

1. `volume owner`：谁拥有这块空间；
2. `interface plane`：将来从哪里安装；
3. `keepout/service path`：哪些空间不能被其他对象占用。

三者不能自动生成实际硬件、质量或热设计。

## V2 应用

- 感知载荷只建立 `IF-PL-001` 及 reservation；
- avionics/EPS/ADCS/通信/推进/热控只建立舱段 owner；
- 未知 `T_SC` 保持 disabled；
- 设备换型只能替换其自身 reservation，不应改变 Master Skeleton 或其他 owner；
- 每个新增占位必须关联 mass owner，即使质量仍为 null。

## 禁止迁移

- 不用通用盒体冒充已选硬件；
- 不把视觉布局称为热闭合、线束闭合或 EMC 合格；
- 不从参考任务复制设备规格、位置或质量；
- 不把维护方向提案称为可制造性验证。

来源：`NASA_CUBESAT101_LOCAL`、`NASA_SMALLSAT_SOA_2026_LOCAL`。
