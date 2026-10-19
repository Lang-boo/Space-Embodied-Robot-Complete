# MuJoCo + Chrono 刚柔耦合候选 V1

本目录同时提供仓库内的 **`spacecraft_dynamics` 动力学库 0.1.0**：
[接口说明与示例](docs/library_api.md)。可通过 Python 调用模型构建、逐步求解、轨迹记录、
动量诊断及 MuJoCo 状态显示；命令行工具与库接口使用同一份实现。
依赖版本见 `requirements.txt` / `requirements-dev.txt`，无需复制 Python 环境或运行库。

已实现并运行：一个自由漂浮刚体（中心舱体 + 简化机械臂）与两侧真正的 ANCF 壳帆板，
在同一个官方 Project Chrono 系统内通过根部约束耦合。MuJoCo 只显示 Chrono 位姿与
帆板节点，不调用 `mj_step`，不使用第二套动力学求解器。

2026-10-19 完成 1.5 秒自由响应演示、16 项测试（含库接口）、0.25 秒诊断窗内的步长与展向网格检查。
候选保持 `CANDIDATE_NOT_VALIDATED`：这表示尚未完成项目级物理认证，不表示代码不能运行。
测试通过不升级 sim_11、E23、机械发布或硬件 Gate。

## 直接打开

双击 `D:\MuJoCo\open_chrono_spacecraft.cmd`。鼠标旋转/缩放；空格暂停，R 重播，
1 切换真实形变比例，2 恢复 20 倍显示。默认以 0.25 倍速度循环播放。
放大只作用于显示，原始数据始终是实际求解值，单位为米。

- [库版本演示记录](results/library_20261019/run.json)
- [动画](results/library_20261019/replay.gif)、[预览](results/library_20261019/preview.png)
- [原始状态](results/library_20261019/trajectory.npz)、[响应数据](results/library_20261019/response.csv)
- [原简化模型演示记录](results/demo_20261019_final/run.json)
- [数值检查](results/validation_20261019/validation.json)
- [建模与验证说明](docs/implementation_and_validation.md)

## 复现

不安装第二套 Python。Chrono 运行库位于 `D:\Chrono\runtime`；
`D:\Chrono\chrono-python.cmd` 复用 `D:\PythonProject2\.venv\Scripts\python.exe`，
按进程设置 DLL 和模块搜索路径。实际安装为官方 Project Chrono 10.0.0 / Python 3.13，
显示使用 MuJoCo 3.12.0。

在此候选目录运行：

```powershell
# 依赖预检
& 'D:\Chrono\chrono-python.cmd' tools\run_preflight.py

# 新求解：默认输出到新的带时间戳目录，拒绝覆盖现存结果
& 'D:\Chrono\chrono-python.cmd' tools\run_simulation.py

# 指定输出、网格和步长
& 'D:\Chrono\chrono-python.cmd' tools\run_simulation.py --output results\my_run --span-elements 12 --dt 0.00025

# 默认回放本次最终演示；用 --run 替换成新结果目录
& 'D:\PythonProject2\.venv\Scripts\python.exe' tools\replay.py
& 'D:\PythonProject2\.venv\Scripts\python.exe' tools\replay.py --run results\my_run --scale 1

# 导出 PNG 与 GIF；仅渲染，不重新求解
& 'D:\PythonProject2\.venv\Scripts\python.exe' tools\replay.py --render

# 测试与诊断（诊断必须使用新的输出目录）
& 'D:\Chrono\chrono-python.cmd' -m pytest tests -q
& 'D:\Chrono\chrono-python.cmd' tools\validate_candidate.py --output results\my_validation
```

也可执行 `D:\Chrono\run_spacecraft.cmd` 重新求解。完成后将它打印的结果目录传给回放入口。
回放不需要加载 Chrono；重算才需要 Chrono 启动器。

## 模型与结果边界

所有参数集中在 [model_contract_v1.json](config/model_contract_v1.json)，均为 PROVISIONAL。
舱体与机械臂合计 28 kg，每翼 0.78 kg，总质量 29.56 kg，没有重复计入机械臂或节点质量。
简化机械臂与舱体刚性合并，没有活动关节或双臂 CAD。舱体中心作为组合刚体质心与主惯量
坐标中心是当前占位假设，不是从实际装配自动计算的惯量。

每翼默认 6 × 2 个 `ChElementShellANCF_3423` 单元、21 个节点；两翼共有 24 个壳单元、
42 个节点。每个根部节点通过三个位置约束、两个 director 方向约束连接舱体；
根边没有自由刚体转动，director 长度（厚度伸长）仍自由。节点没有固定到世界坐标系。

初值只给左翼兼容的弯曲速度，再以整体刚体速度移除总线动量和总角动量。
之后无外力、无重力，通过耦合观察右翼与舱体反馈。该初值不是捕获冲量、执行器或控制模型。
没有实现接触、目标附着、碰撞处理和硬件执行器动力学。

| 本次 1.5 秒演示的采样诊断 | 数值 |
| --- | ---: |
| 左/右翼端相对舱体的最大绝对 z 位移 | 2.666 / 2.667 mm |
| 舱体角速度相对初始值的最大变化 | 0.07289 rad/s |
| 总线动量最大漂移 | 5.64e-16 kg·m/s |
| 关于惯性原点的总角动量最大漂移 | 1.83e-11 kg·m²/s |
| 根部位置最大误差 | 3.13e-15 m |
| 未收敛而接受的 Newton 步 | 0 |

这些是每 5 ms 保存的状态上的诊断，不能称为所有内部步的连续峰值。
总动量用独立的体积积分计算，包含一致质量和 director 的厚度转动贡献；
记录的动能不是总机械能，没有完成总能量认证。

步长减半的翼端轨迹差为 0.0440%；展向网格 6→12、12→24 的轨迹差为 3.667%、1.020%。
比较采用两翼端轨迹的相对 L2 范数，窗口为 0.25 秒，弦向均为 2 单元。
不把这组局部检查解释为全工况、全时长或二维网格收敛认证。
尚未完成与历史 sim_07 同参数同激励对拍、sim_05 活动机械臂退化、全刚化无力矩传播验证。

现有 sim_11 Gate 文件 SHA256 保持：
`287AA84824CED51FB4480DFC3D39E9DAFC8EE41B37C9DE0F73E2D927263FEC10`。
模块发布不修改既有 Gate；Git 历史记录代码版本，运行记录保留源码和轨迹哈希。

## 文件与空间

`src/` 为可复用模型与显示模块，`tools/` 为求解/回放/验证入口，
`tests/` 为行为测试，`results/` 为候选独立结果。
`results/demo_20261019` 是仅保存在本机的早期演示记录；`demo_20261019_final` 保留原简化模型验证。
动力学库默认入口使用 `results/library_20261019`。库接口改造仅调整模块导入与记录方式，
新演示与原简化模型的全部 NPZ 状态数组逐项相同；旧记录的源码哈希反映改造前版本。
早期记录可以按需手动清理，本次没有删除。
Chrono 下载缓存的可清理清单见 `D:\Chrono\CLEANUP_可清理文件.md`，约 2.18 GiB，
不是运行所需目录；本次没有新下载 Python 或删除任何既有文件。
