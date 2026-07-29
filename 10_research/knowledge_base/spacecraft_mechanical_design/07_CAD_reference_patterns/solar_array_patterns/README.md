# Solar Array Patterns

> `TRANSFER_CLASS: CONFIGURATION_AND_INTERFACE_RESERVATION_ONLY`

## 可迁移模式

- 把左、右根接口与面板几何分开；
- 独立保存 `STOWED`、`DEPLOYED_REFERENCE`、`SERVICE` 和 `INTERFERENCE_REVIEW` 配置；
- 为 hinge、lock/release、harness、sensor 和 tool access 建立不同 owner；
- 让 root frame 驱动候选几何，不让面板外观反向改写 frame；
- 在配置审查中保留已知干涉，不以抑制零件的方式“消除”负结果。

## V2 应用边界

当前仅 `F_L/F_R` 根坐标和 V1 deployed reference envelope 可用。hinge、收拢位置、锁定、释放、线束、载荷和动力学均未闭合。

## 禁止迁移

- 不选用通用铰链或释放机构作为项目真值；
- 不宣称部署成功、动力学通过或碰撞安全；
- 不用展开图替代收拢包络；
- 不隐藏 `DEPLOYED_REFERENCE_Q0` 的十处静态干涉。

来源：`NASA_SMALLSAT_SOA_2026_LOCAL`、`A4_B1_V1_SEAL`。
