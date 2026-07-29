# CROSS_PLATFORM_SETUP — 跨平台环境恢复指南

> 目标:同一仓库在 Windows(CAD/办公)与 Ubuntu(仿真/训练)两侧均可恢复工作。
> 原则:仓库内一切文件字节保持原始;平台差异只体现在"怎么跑",不体现在"改文件"。

## 1. 克隆(两侧相同)

> **克隆后必做(Windows 真值复验场景)**:`git config core.autocrlf false` 与 `git config core.longpaths true`。
> 本仓所有受保护文件字节与本地真值一致;Windows 全局 autocrlf=true 会把 LF 文件转出 CRLF,导致哈希复验误判。
> 个别文件(如 `30_simulation/e15_ancf_certification/results/gate_summary.json`)依赖其自带 `.gitattributes` 的 `eol=crlf` 合同,完整克隆(含 .gitattributes)会自动还原正确字节。


```bash
git lfs install
git clone <repo-url> Space-Embodied-Robot-Complete
cd Space-Embodied-Robot-Complete
git lfs pull        # 拉取 CAD/视频等大文件实体
```

- 本仓库 `core.autocrlf=false`:所有文件字节与原工程一致(真值哈希可复验)。
- Windows 长路径:`git config core.longpaths true`(本仓库已内置;B5.1R1 深层路径需要)。

## 2. Windows 侧(设计/文档主战场)

| 工具 | 用途 | 说明 |
|---|---|---|
| SolidWorks 2024+ | 打开 `.sldasm/.sldprt/.slddrw` | **只读查看建议用 eDrawings 或"以只读打开";禁止打开后自动保存修改冻结 CAD** |
| MATLAB R2023+ | 动力学脚本 `.m` | sim_05–sim_08 复算 |
| Python 3.13 (Anaconda) | 仿真/工具/构建 | `pip install -r requirements.txt` 或 `conda env create -f environment.yml` |
| 任意 STEP 查看器 | `.step` 预览 | FreeCAD / eDrawings / CAD Assistant |

## 3. Ubuntu 侧(仿真/智能主战场,建议 22.04)

| 工具 | 用途 | 说明 |
|---|---|---|
| ROS 2 Humble | `rclpy` 相关脚本 | `sudo apt install ros-humble-desktop`;非 pip 包 |
| Isaac Sim 4.x / Isaac Lab | 具身智能仿真 | 需 NVIDIA GPU + 驱动;`isaaclab` 按官方指南装 |
| MuJoCo 3.x | `pip install mujoco` | URDF→MJCF 转换链(Task 4 数字线程,当前 HOLD) |
| Python 3.10+ | 仿真复跑 | 同 requirements.txt;GPU 训练另装 `torch` CUDA 版 |
| 第三方动力学库 | Basilisk / EXUDYN / Project Chrono | 源码已随仓库在 `80_third_party/vendor/`,按其各自文档编译,**不要** pip 装同名包替代 |

## 4. 仿真复跑入口(示例)

```bash
# sim_10 任务可行域(纯 Python, 两侧均可)
cd 30_simulation/sim_10_mission_feasibility && python src/<入口脚本见该胶囊 README>
# sim_11 耦合动力学
cd 30_simulation/sim_11_coupled_dynamics && python src/<见 README>
# 每个胶囊的科学结论只认 results/*gate*.json, 复跑不得手改结果文件
```

## 5. 参数与真值纪律(两侧共同)

- accepted URDF `20_engineering/cad/spacecraft_layout/arm_b601_v1/arm_b601_v1.urdf` 为唯一动力学权威,禁改。
- 冻结 V2.2 CAD 禁改;候选(candidate)目录内容禁止当作已完成。
- 占位参数(帆板质量、T_c)只改 `20_engineering/config/` 参数卡,不散落在文档。
- 验证:任何文件哈希可对 `PROJECT_ONBOARDING_PACKAGE/PROJECT_TRUTH_INDEX.json` 复算。

## 6. Docker(可选,仿真侧)

见 `docker/README.md`。
