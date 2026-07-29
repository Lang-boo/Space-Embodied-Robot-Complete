# Robot Mount Patterns

> `TRANSFER_CLASS: REACTION_PATH_AND_INTERFACE_DECOMPOSITION`

## 接口分解

```text
Spacecraft primary structure
  -> IF-RM-001 / adapter
  -> IF-RM-002 / B601 base
  -> accepted B601 reference chain
  -> virtual end frame
```

项目权威变换为：

- `T_SM`：星体 `S` 到机械臂安装面 `M`；
- `T_MA0`：安装面 `M` 到 B601 根坐标 `A0`，当前为 identity contract；
- `T_SB`：星体 `S` 到自由漂浮动力学基座 `B`，当前未知且禁用；
- `T_E_TCP`：虚拟末端到物理 TCP，当前未知且禁用。

## 可迁移模式

- 把 bus、adapter、robot base、tools 和 perception 拆成独立接口 owner；
- 从 robot mount 追踪反力到主结构，而不是终止在外壳面板；
- 对操作、收拢、维护和展开状态分别审查 keepout；
- 把 mount 力/矩、连接刚度和允许变形作为未来 loads owner 的输入，而不是 CAD 猜测值。

## 禁止迁移

- 不从 OSAM-1、ETS-VII 或 DEOS 复制尺寸、载荷或机构；
- 不把历史任务能力写成 V2 已实现能力；
- 不修改 accepted B601 URDF；
- 不创建物理 TCP、接触、抓取或主动目标 mate；
- 不由视觉 CAD 声称安装强度、模态或捕获安全。

来源：`NASA_OSAM1_CDR_ARCHITECTURE`、`JAXA_ETS_VII`、`DLR_DEOS`、`FRAME_SSOT`。
