# CubeSat / SmallSat 结构与集成规则卡

> `KNOWLEDGE_STATE: SOURCE_BOUND_WITH_RECORDED_CONFLICTS`  
> 本卡是设计导航，不是发射合规证书。

## 1. 结构分层

NASA SmallSat SOA 把主结构和次结构区分为不同责任：

- 主结构承担关键载荷传递，失效通常会导致任务灾难性失败；
- 次结构承载太阳板、热控覆盖物和分系统等对象，通常不承担主要结构载荷；
- 小卫星体积极度受限，某些构件可能同时承担结构、热、屏蔽或安装功能，因此必须明确 owner，不能只按外观看“主/次”。

V2.0 的对应规则：

| 分类 | 本项目对象 | 当前证据状态 |
|---|---|---|
| primary structure proposal | 端框、纵向主构件、横向框环、承载甲板、robot mount load-spreading frame | `DESIGN_PROPOSAL` |
| secondary structure proposal | 可拆外板、设备托盘、太阳翼接口、罩壳 | `DESIGN_PROPOSAL` |
| equipment placeholder | OBC/EPS/PMAD/battery/RW/IMU/propulsion/comm | `DESIGN_PROPOSAL` |
| reference only | frame、keepout、FOV、线束走廊、维护方向 | `DESIGN_PROPOSAL` 或 `UNKNOWN_BLOCKED` |

材料和截面不能因为“常见”而被自动选定。NASA SOA 明确指出材料选择取决于环境、机械载荷、热、辐照等要求；这正是当前项目未闭合的输入。

## 2. 12U 包络与当前冲突

当前项目显示 profile：

```text
COMPETITION_DISPLAY_V0
340.5 × 226.3 × 226.3 mm
NON_FLIGHT_DISPLAY_ONLY
```

NASA 2026 SOA 表中的 12U 标准结构尺寸：

```text
226.3 × 226.3 × 366 mm
```

两者不一致。处理规则：

1. 本轮不静默改变已冻结显示 profile；
2. 不把当前 profile 称为标准 12U 发射包络；
3. CDS Rev.14.1 Appendix B 图纸尺寸继续 `manual_review_required`；
4. 未来若切换标准尺寸，必须走 profile 变更、CAD 差异、frame/接口/视图和 evidence 重新封存；
5. 具体部署器/发射服务商要求优先于通用 CDS/SOA。

## 3. rail / tab / keepout

CubeSat 部署器存在 rail 和 tab 等不同约束方式，不能默认同时兼容。当前项目只保留 `rail-reference` 候选，并且：

- rail/tab 选择未闭合；
- 外部突出物、接触面和首个突出物距离等规则只能作为检查输入；
- robot mount、相机、太阳翼、天线、RBF/调试接口和线缆不得无审查地侵占接触/插入路径；
- Tuna Can/额外体积依赖具体部署器，不能默认使用。

## 4. 舱内集成

NASA SOA 和本地 OreSat 固定参考支持“模块化卡槽/背板/设备托盘”作为组织方式，但 V2.0 只迁移方法：

- 每个设备占位必须有 volume owner；
- 中舱优先布置 OBC、EPS、PMAD、电池、反作用轮和 IMU；
- 维护抽取方向、连接器/线束走廊和安装面必须可见；
- 质量、热耗散、电气接口和实际尺寸保持待填字段；
- 不复制 OreSat/PyCubed 硬件或电路，并称为项目原创。

## 5. 机制与部署件

太阳翼、天线、机械臂折叠/锁定等机制会增加集成、验证和单点失效风险。因此 V2.0 只允许：

- 定义 root/hinge/interface reference；
- 区分 `DEPLOYED_REFERENCE`、`STOWED_PROPOSAL` 和 `SAFE_DISPLAY_PROPOSAL`；
- 建立扫掠/工作空间/线束/服务 keepout owner；
- 把锁定、释放、驱动、寿命和环境资格列为 blocker。

静态外形不能替代部署、冲击、振动、热真空或寿命验证。

## 6. Agent 使用检查

在引用“12U 标准”“结构合规”“典型材料”“质量上限”前，Agent 必须回答：

1. 来源是 CDS、NASA SOA、具体部署器还是项目显示 profile？
2. 数字是否来自已人工复核的图纸？
3. 是否存在与当前 profile 的冲突？
4. 该内容是检查输入还是已经通过的资格结论？
5. 是否明确写出 `NON_FLIGHT_DISPLAY_ONLY`？

任一答案不清楚，输出 `UNKNOWN_BLOCKED`。

## Sources

- Local CDS Rev.14.1 and extraction: `20_engineering/stage1_spacecraft_layout/01_standards/`
- NASA SmallSat SOA 2026, Structures, Materials and Mechanisms: https://www.nasa.gov/smallsat-institute/sst-soa/structures-materials-and-mechanisms/
- Local source registry: [`../source_registry.yaml`](../source_registry.yaml)
