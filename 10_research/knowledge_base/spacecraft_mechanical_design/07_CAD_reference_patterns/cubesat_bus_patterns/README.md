# CubeSat Bus Patterns

> `TRANSFER_CLASS: STRUCTURAL_ORGANIZATION_ONLY`

## 可迁移模式

- 用 Master Skeleton 管理外包络、基准面、舱段和接口坐标；
- 把主承力框架、舱段甲板、可拆面板和设备托盘拆成不同职责；
- 让所有设备占位引用稳定的安装平面，而不是面板临时几何；
- 为发射边界、任务面和机器人反力入口保留不同的 load-path owner；
- 用配置区分 envelope、service、deployed 和 review 状态。

## V2 转换

V2 可以把四纵梁、框环和两舱段边界甲板建为 `DESIGN_PROPOSAL` 拓扑，但材料、截面、壁厚和连接必须保持 null，直到相应 owner 提供来源并经人工 Gate 接受。

## 禁止迁移

- 不复制 OreSat 零件或尺寸；
- 不从 CDS/NASA 参考直接声明项目 profile 合规；
- 不从几何外观推断载荷、刚度、强度、模态或制造方式；
- 不把发射 rail/tab 或 deployer 接口补成“常见值”。

来源：`CDS_REV14_1_LOCAL`、`NASA_CUBESAT101_LOCAL`、`NASA_SMALLSAT_SOA_2026_LOCAL`、`ORESAT_STRUCTURE_FIXED`。
