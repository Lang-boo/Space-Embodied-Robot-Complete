# CAD Reference Pattern Library

> `STATUS: PRE_CAD_REFERENCE_PATTERNS_ONLY`  
> `PURPOSE: SOURCE_CONTROLLED_PATTERN_TRANSFER`  
> `DIRECT_GEOMETRY_COPY_AUTHORIZED: false`  
> `PROJECT_PHYSICAL_TRUTH_AUTHORITY: false`

## 用途

本目录帮助 Mechanical Design Agent 和 Structural Review Agent 区分三件事：

1. 外部标准、官方任务或开源模型中可复用的“组织模式”；
2. 可以转换成 V2 的设计提案；
3. 绝不能从参考对象直接复制为项目真值的尺寸、材料、载荷、质量或性能。

它不是 CAD 零件库，不包含供应商模型，也不授权创建 V2 SolidWorks。

## 使用规则

每个模式必须按以下链条使用：

```text
受控来源
  -> 来源中的通用模式
  -> 项目迁移提案
  -> 项目 SSOT / 人工 Gate 检查
  -> 可抑制、可替换的 CAD 实现
```

禁止：

- 从图片估算尺寸；
- 把历史任务尺度直接缩放到 12U；
- 把 OreSat 几何直接复制或改名为项目零件；
- 把 OSAM-1、ETS-VII、DEOS 的历史任务能力写成项目已完成能力；
- 用参考结构替代 `T_SM`、frame SSOT、project profile 或 unknown register；
- 由视觉 CAD 推断强度、质量、CoM、惯量、热或碰撞安全。

## 目录

- [模式登记](./pattern_register.yaml)
- [CubeSat 主体模式](./cubesat_bus_patterns/README.md)
- [SmallSat 面板模式](./smallsat_panel_patterns/README.md)
- [载荷安装模式](./payload_mount_patterns/README.md)
- [机器人安装模式](./robot_mount_patterns/README.md)
- [太阳翼模式](./solar_array_patterns/README.md)
- [在轨服务飞行器架构模式](./service_vehicle_architecture/README.md)

权威来源与哈希仍以：

`../source_registry.yaml`

为准。
