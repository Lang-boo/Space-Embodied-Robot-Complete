# 服务航天器结构与舱段模式

> `STATUS: DESIGN_PATTERN_LIBRARY`  
> 所有模式均需在本项目中重新设计和验证。

## 1. 主结构闭合

推荐的概念性闭合路径：

```text
front task-face frame
  ↔ longitudinal members
  ↔ mid transverse rings / equipment decks
  ↔ rear frame
  ↔ dispenser interface candidate
```

该图只说明 owner 和拓扑。材料、截面、连接、边界条件与载荷缺失时，不具有强度、刚度或模态含义。

## 2. 三类结构对象

| 类别 | 典型对象 | 审查问题 |
|---|---|---|
| 主结构提案 | 端框、纵梁、框环、承载甲板、mount load-spreader | 是否形成连续载荷路径？接口和边界条件是谁？ |
| 次结构提案 | 可拆板、设备托盘、罩壳、太阳翼安装支架 | 是否误承担关键载荷？能否拆装？ |
| 非物理 reference | keepout、frame、维护方向、线束走廊、FOV | 是否被误写入 BOM/质量/材料？ |

## 3. 舱段职责

### Front Mission Module

- robot mount；
- sensor/perception reserve；
- end-effector/target approach interface reserve；
- 工具访问和前面板拆卸；
- 与机械臂工作空间、太阳翼和相机遮挡相关的 keepout。

### Avionics / EPS / ADCS Bay

- OBC/C&DH；
- EPS/PMAD 和电池；
- reaction-wheel/IMU；
- 板卡/设备托盘；
- 线束和热路径 reference；
- 质量配平 owner。

### Rear Service Module

- propulsion reserve；
- communication reserve；
- thermal/radiator reserve；
- debug/ground service reserve；
- plume、antenna 和 thermal keepout。

## 4. 设备包装规则

每个设备占位至少记录：

```yaml
object_id:
subsystem_owner:
bay:
mount_plane:
service_direction:
harness_entry:
thermal_interface:
mass_owner:
source_state:
evidence_state:
blocked_fields:
```

在没有硬件来源时：

- geometry = generic volume owner；
- mass/material/thermal/power/interface = null；
- `NO_DYNAMICS_USE = true`；
- `CLAIM_LIMIT = packaging_reservation_only`。

## 5. 维护与装配

V2.0 必须把“装得进去”升级为“可装、可接、可检查、可拆”：

1. 外板拆卸方向不穿过机械臂、太阳翼或关键接口；
2. 设备托盘有明确抽取方向和工具空间；
3. 线束走廊不穿越运动包络、锐边或潜在热区；
4. robot mount 的紧固/定位/线缆接口可被工具访问；
5. 装配顺序不依赖穿透实体或删除结构件；
6. 维护动作只是机械可达提案，不等于在轨维修能力。

## 6. 评审失败信号

- 舱段只有颜色，没有独立 owner、边界和接口；
- 外板、设备托盘和主框混成一个零件；
- mount 反力在 task face 处中断；
- 推进/天线/散热与机械臂工作区没有隔离 owner；
- 为了让模型“完整”而猜硬件尺寸和物性；
- 用 visual shell、蜂窝纹理或加强筋外观替代结构分析。
