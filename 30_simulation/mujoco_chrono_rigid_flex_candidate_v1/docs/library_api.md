# spacecraft_dynamics 动力学库接口

这是现有仓库内的可调用 Python 模块，版本 0.1.0。实际物理由官方 Project Chrono 求解，
MuJoCo 仅提供状态显示。实现沿用 `src/` 中同一份代码，避免复制出两套动力学。
公开导入名为 `spacecraft_dynamics`；不需要新建 Python 环境或下载另一份解释器。

## 调用

在本候选模块根目录运行 Python 时可以直接导入；从其他项目调用时，将整个
`mujoco_chrono_rigid_flex_candidate_v1` 目录加入该项目的 Python 模块搜索路径。
这是仓库内的模块，尚未发布为独立 PyPI 包；使用时保留 `spacecraft_dynamics/`、`src/`
和 `config/` 三个目录。

```python
import spacecraft_dynamics as dynamics

contract = dynamics.load_contract()
contract["demo"]["duration_s"] = 0.1
trajectory, runtime = dynamics.run(contract)
print(dynamics.diagnostics(trajectory))
dynamics.save_run("results/my_library_run", contract, trajectory, runtime)
```

本机示例：

```powershell
& 'D:\Chrono\chrono-python.cmd' examples\library_example.py
```

逐步推进，适合后续接控制器或外部程序：

```python
model = dynamics.CoupledModel(dynamics.load_contract())
model.excite()             # 初始左翼弯曲速度，移除整体 P/H
for _ in range(20):
    model.step()          # Chrono 同时求解刚体、柔性壳和连接约束
    state = model.snapshot()
    print(state["time_s"], state["body_position_m"])
```

| 接口 | 用途 |
| --- | --- |
| `load_contract` / `validate_contract` | 读取与校验模型参数、候选权限边界 |
| `CoupledModel` / `build_candidate` | 构建官方 Chrono 自由刚体与双 ANCF 帆板模型 |
| `run` | 按合同推进，返回轨迹字典和运行记录 |
| `diagnostics` | 独立积分的动量、约束和位移诊断 |
| `save_run` | 新建结果目录，保存 NPZ、CSV、合同与源码哈希；拒绝覆盖 |
| `build_visualization_model` | 创建 MuJoCo 自由刚体显示模型 |
| `apply_frame` / `append_panels` | 显示指定 Chrono 帧及动态柔性面片 |
| `display_nodes` | 仅在显示端放大局部形变，不改变真实物理轨迹 |

导入库本身不启动 Chrono 或窗口；创建 `CoupledModel` 时才加载官方 FEA 绑定。
缺少官方库会抛 `ChronoUnavailable`，不替换成伪求解结果。

16 项测试已通过，包括库导入不污染全局模块搜索路径、实际求解以及保存后重新读取轨迹。
`results/library_20261019` 为库接口加入后的完整 1.5 秒演示；状态数组与加入接口前的演示逐项一致。

## 依赖与边界

已验证 Python 3.13.7、官方 PyChrono 10.0.0、NumPy 2.4.0、MuJoCo 3.12.0、Pillow 12.0.0；
开发测试使用 pytest 9.1.1。依赖版本清单在 `requirements*.txt`。
官方 Chrono 另由 [projectchrono release 频道](https://conda.anaconda.org/projectchrono/label/release) 提供，
参考 [官方安装文档](https://api.projectchrono.org/10.0.0/pychrono_installation.html)。
不要用 PyPI 的同名包代替官方 `pychrono.fea`。当前电脑继续使用既有 `D:\Chrono` 加载器即可。

当前机械臂与舱体合并为单刚体，参数待标定；不包含活动关节、抓取、碰撞或控制器。
所有原有科学与硬件 Gate 均保持原语义，不因模块命名或 Git 提交获得认证。
本模块不单独变更目标仓库的许可范围。第三方运行库遵循各自许可证，不包含在提交中。
