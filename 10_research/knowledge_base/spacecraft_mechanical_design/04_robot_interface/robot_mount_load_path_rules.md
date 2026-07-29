# Robot–Spacecraft Interface 与反力链规则

> `STATUS: INTERFACE_DESIGN_CONTRACT`  
> `LOADS / MATERIAL / STIFFNESS / STRENGTH: UNKNOWN_BLOCKED`

## 1. 接口身份

```text
S  = servicer geometry/body frame
M  = arm mounting-face / B601 URDF base reference
A0 = B601 insertion/first-chain reference
```

当前有效的 mount transform：

```text
T_SM
t_SM = [185.25, 0, 0] mm
R_SM = R_y(+90°)
```

`T_SB` 不得用于机械臂安装面。它当前表示 `S → B`，其中 `B` 是自由漂浮动力学基座，数值仍依赖聚合质心和动力学参考。

## 2. 最小反力链

```mermaid
flowchart LR
    A["B601 base / A0"] --> M["M interface face"]
    M --> AD["adapter plate + boss"]
    AD --> LR["local reinforcement proposal"]
    LR --> TF["task-face load-spreading frame"]
    TF --> PM["longitudinal members / transverse ring"]
    PM --> BS["bus primary structure"]
```

每一条边都必须有：

- 两侧 object ID；
- interface ID；
- frame；
-连接类型状态；
-载荷输入/输出 owner；
-来源；
- evidence state；
- blocked physical fields。

## 3. 未来接口数据最小集

```yaml
interface_id:
parent_object:
child_object:
frame_id: M
transform_ref: T_SM
contact_or_mating_surface:
fastener_pattern:
locating_features:
cable_and_data_passage:
tool_access_volume:
allowable_force_moment:
stiffness:
strength_margin:
modal_requirement:
material:
surface_finish:
thermal_path:
source:
confidence:
evidence_state:
```

除 `frame_id/T_SM` 和当前来源绑定的 plate/boss 身份外，其余物理字段在本阶段应为 null 或 `UNKNOWN_BLOCKED`。

## 4. 设计审查问题

### Geometry

- mount 法向和 B601 zero-pose 是否与 `M/A0` 一致？
- adapter 是否与服务星主结构有清楚的相交/连接面？
- 工具、紧固和线缆是否可达？
- 是否侵占 rail/tab、外板拆卸或太阳翼/机械臂 keepout？

### Loads

- `F_M`、`M_M` 来自哪一任务/配置/动力学工况？
- 反力是否通过任务面板就结束，还是进入框环/纵梁？
- 局部结构、连接和整星边界条件是否分开？
- 捕获冲击、机械臂运动和发射载荷是否被混为一个工况？

### Evidence

- 视觉加强件是否被错误写成 verified reinforcement？
- CAD 默认材料/质量是否被当成物性？
- 是否保留 V1.0 10 处静态干涉负结果？
- 是否把 `T_SM` 与 `T_SB` 混用？

## 5. 下一步资格链

```text
interface contract
  → load cases from authorized dynamics/launch inputs
  → material/joint selection
  → static/stiffness/modal analysis
  → manufacturing detail
  → test correlation
```

本知识库只关闭第一步。后续每一步都需要独立授权和证据。
