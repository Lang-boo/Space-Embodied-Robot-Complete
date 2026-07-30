# SpaceDyn_python 检索锚点

> 本文件由只读文档代理生成（2026-07-28），供「中国研究生未来飞行器创新大赛 / 12U 服务星 + B601 六自由度机械臂」项目做外部参考实现的对照阅读。
> 仓库很小：除 `.git` 外**全仓仅 8 个文件**，全部已逐行读过。下文所有路径均实际核验存在，未杜撰。

---

## 1. 它解决什么

这是东北大学（日本仙台）宇宙机器人实验室 Kazuya Yoshida 教授组 1998 年发布的 MATLAB 工具箱 **SpaceDyn** 的 Python 移植版，移植者 Gabriele Gilardi（2020，MIT 许可）。它求解**自由漂浮 / 自由飞行基座 + 树形多刚体机械臂**的运动学与动力学：给定连通性与质量惯量，计算各体位姿速度加速度、末端雅可比、系统广义惯量矩阵 HH，用递归 Newton-Euler 做逆动力学，再由 `Ydd = HH^{-1}(F_ext - F_bias)` 做正动力学，并用 Runge-Kutta 或 Newmark-beta 积分推进。

理论出处即 Yoshida 一系的空间机器人动力学教材/讲义体系：代码注释直接标注公式号（eq. 3.8-3.15 运动学递推、3.18-3.28 广义惯量矩阵 HH、3.25-3.26 雅可比、3.29 正动力学、3.30-3.39 递归 Newton-Euler），可以**按公式号逐条对照本项目 sim_05 / sim_11 的推导**。

README 明确写着 `!!! Work in progress !!!` —— 它是教学/研究级参考实现，不是产品级库：无包结构、无单元测试、无文档站、无 CI。它的价值在于**独立第三方的公式实现**，而不是可直接嵌入的工程依赖。

---

## 2. 关键文件路径

仓库物理文件只有 8 个，因此下表在文件之外补出**已核验的函数级锚点**（`文件::函数`），便于直接跳读。

| 锚点（相对路径） | 说明 |
|---|---|
| `README.md` | 3 行说明：本库是 Tohoku SpaceDyn MATLAB 版的 Python 移植，标注 WIP。 |
| `LICENSE` | MIT，Copyright (c) 2020 Gabriele Gilardi。 |
| `Code_Python/elements.py` | 建模层：`base` / `link` / `model` 三个类 + 连通性与属性装配函数，是**唯一的用户 API 入口**。 |
| `Code_Python/elements.py::connectivity` | 由各体 `cc` 字典生成连通矩阵 `SS`（体-体连接）、`SE`（末端点归属 + 外载荷参考系标志）、`BB`（每个连杆的下位连接）。树形拓扑的定义方式在这里。 |
| `Code_Python/elements.py::model` | 组装 `Conn=[SS,SE,BB,j_type]` 与 `Prop=[mass,inertia,cc,ce,Qi,Qe,gravity]`，维护状态 `Y=[R0,Q0,q]`、`Yd=[v0,w0,qd]`；含 `simulate` / `set_init` / `calc_CoM` / `calc_kin_ener` / `calc_pot_ener` / `calc_lin_mom` / `calc_ang_mom` / `calc_ang_mom1`。 |
| `Code_Python/kinematics.py` | 运动学层：位姿/速度/加速度递推 + 雅可比 + 广义惯量矩阵。 |
| `Code_Python/kinematics.py::calc_hh` | **本仓最有价值的单个函数**：按 eq. 3.18-3.28 装配 `(6+num_j)x(6+num_j)` 系统惯量矩阵，显式给出分块 `HH_bb`(6x6)、`HH_bq`(6xnum_j)、`HH_qq`；含系统质心 `Rg`、`r0g` 与 `tilde()` 反对称构造。 |
| `Code_Python/kinematics.py::calc_je` | 单个末端点的 6xnum_j 雅可比（eq. 3.25-3.26），沿 `BB` 回溯到基座，转动/移动关节分支分开处理。 |
| `Code_Python/kinematics.py::calc_aa/calc_pos/calc_vel/calc_acc` | 从基座向外的四级递推：姿态矩阵 `AA(3,3*num_b)`、质心位置 `RR(3,num_b)`、`vv/ww`、`vd/wd`。R/P 关节各自一套公式，注释标了 eq. 3.8-3.15。 |
| `Code_Python/dynamics.py` | 动力学层：逆动力学 + 正动力学 + 两个积分器。 |
| `Code_Python/dynamics.py::r_ne` | 递归 Newton-Euler 逆动力学（eq. 3.30-3.39）：由末端向基座回推关节力/力矩，输出 `Force=[F0,T0,tau]`。外载荷支持局部系与惯性系两种表达（由 `SE[1,ie]` 切换）。 |
| `Code_Python/dynamics.py::f_dyn` | 正动力学（eq. 3.29）：`Ydd = inv(HH) @ (Force + Force_ee - Force0)`，其中 `Force0` 是把加速度与外力置零后调 `r_ne` 得到的速度相关偏置项（科氏/离心）。这是**自由漂浮基座耦合的核心一行**。 |
| `Code_Python/dynamics.py::f_dyn_rk / f_dyn_nb` | 四阶 Runge-Kutta 与 Newmark-beta（默认 `beta=1/6, gamma=0.5, reps=10`）积分器，均用 Rodrigues/RPY 增量方式修正基座姿态，避免直接对欧拉角积分。 |
| `Code_Python/utils.py` | 姿态与几何工具：`rotX/rotY/rotZ`、`rpy2dc/dc2rpy`（X-Y-Z 固定角）、`eul2dc/dc2eul`（Z-X-Z）、`tilde`（反对称阵）、`cross`（支持 (3,)x(3,) 与 (3,n)x(3,n) 逐列）。 |
| `Code_Python/utils.py::inertia` | **单位质量**基本形体惯量：`'cylinder'(Re,Ri,L)`、`'sphere'(Re,Ri)`、`'bar'(L)`、`'prism'`、其它返回 `eye(3)`。用法见 `test.py`：`mass * utils.inertia('cylinder', 0.2, 0.1, 0.4)`。 |
| `Code_Python/user.py::calc_load` | 唯一的载荷入口，按 `load` 字符串（`'full_system'/'base_only'/'base_joint'/'no_endpoints'`）**硬编码**返回 `Fe(3,num_e)`、`Te(3,num_e)`、`tau(num_j)`。要接自定义控制律必须改这里。 |
| `Code_Python/test.py` | 唯一的可运行例子：5 体（base + 4 连杆，P/R/R/P 混合）、3 个末端点的机器人，`dt=0.01`、`tf=1.0`，跑完打印质心加速度/动能/势能/线动量/角动量导数并 matplotlib 出图。 |

---

## 3. 对本项目可复用什么

**主要对位缺口：V1 自由漂浮基座动力学与广义雅可比（GJM）缺少独立实现互证。** 逐条说明：

### 3.1 V1 自由漂浮基座动力学互证（强对位，建议立刻做）
- **对拍对象**：`Code_Python/dynamics.py::f_dyn` + `Code_Python/kinematics.py::calc_hh` 是与本项目 sim_05（B601 6R 自由漂浮，基座扰动峰值 19.20 度）**完全独立的第二实现**。
- **具体做法**：把 sim_05 的 6R 构型按 `elements.link` 的 `cc` / `Qi` / `j_type` 语义重建（注意 `cc` 是「本体质心→各连接关节」的向量字典，不是 DH 参数），令 `param={'gravity':[0,0,0]}` 关闭重力，用 `model.set_init` 给同一初值，`model.simulate` 推进同一时长，逐点比对基座姿态 `Y[3:6]` 与 `model.calc_ang_mom()`。
- **守恒量互证**：`elements.py::calc_ang_mom(P_ref)` 与 `calc_lin_mom()` 可直接产出本项目一直在用的「动量守恒机器精度」指标（sim_05 报 7.3e-17，sim_11 报 2.7e-14）。注意它的 `calc_ang_mom` 带 `P_ref` 参数，正好可用来复核本项目 sim_11 中 `|H_O|`（惯性原点，3.678）与 `|L_C|`（系统质心，3.721）两个口径的差异——**这正是 sim_12 里 `|J|` 与 `|H|` 混用踩过的坑**，可拿它做第三方口径检查。

### 3.2 广义雅可比（GJM）——**本仓没有现成实现，但给全了积木**
- 诚实结论：全仓找不到 GJM / generalized Jacobian。`calc_je` 只是**固定基座意义下的末端雅可比**（对 `q` 的偏导），没有减去基座反作用项。
- 但 `calc_hh` 已经把 `HH_bb`(6x6) 与 `HH_bq`(6xnum_j) 分块显式算出来了。Yoshida 的 GJM 定义 `J_g = J_m - J_b * HH_bb^{-1} * HH_bq`，其中 `J_m = calc_je(...)`，`J_b` 是末端对基座 6 自由度的雅可比（可由 `RR`、`AA`、`ce` 直接构造，`f_dyn` 里算 `R_0_ie` 的那几行就是现成模板）。
- **可复用点**：把 `calc_hh` 的分块结果当作 GJM 装配的**独立数值来源**，与本项目自己的 HH 实现做矩阵级逐元素对拍（对称性、正定性、`HH_bb` 的 `mt*I` 与 `mt*tilde(r0g)` 结构），再各自装 GJM。这样互证的是**中间量**而非只有末端结果，定位错误更快。

### 3.3 12U 平台质量/惯量自底向上合成（弱对位，只能当起点）
- `utils.py::inertia` 提供 cylinder / sphere / bar / prism 的**单位质量**惯量，配合 `elements.py::build_mass_inertia` 可以快速搭「构件级 → 体级」的粗合成，替换掉现在拍脑袋的 12U 质量惯量。
- **但要警告**：它**没有平行轴（Steiner）叠加函数**，也没有多构件合成到同一质心的工具；`inertia()` 返回的是各形体自身几何中心处的惯量。要做真正的自底向上合成，平行轴项需自己补（`utils.py::tilde` 可直接用于 `m*tilde(r)^T tilde(r)`，`calc_hh` 里 `HH_ww += In_I_i + mass[i] * tilde(r0i).T @ tilde(r0i)` 就是标准写法，抄这一行即可）。
- 另注意 `'prism'` 分支参数顺序与注释不一致（注释写 B,H,L，代码实际 `L=args[0], B=args[1], H=args[2]`），**用之前必须自己验一遍**。

### 3.4 V2 接触捕获阻抗匹配层 —— **不可复用**
本仓无任何接触/碰撞/冲量/阻抗代码。外载荷只能通过 `user.py::calc_load` 以「末端点上给定 Fe/Te 时间函数」的方式注入。理论上可以把本项目 `src/contact_window.py` 的等冲量半正弦窗（T_c=20 ms PROVISIONAL）写进 `calc_load`，用它做**捕获冲量下的自由漂浮响应对拍**，但接触力本身必须由本项目自己提供，本仓不提供任何接触模型。

### 3.5 V3 ANCF 柔性帆板交叉求解器 —— **完全不可复用**
本仓是**纯刚体**多体库，没有柔性体、没有模态、没有 ANCF/FFR。对 e15 的 `REPEAT_ANCF_CERTIFICATION`（最大差 5.64% > 5%）**没有任何帮助**，不要把它写进 ANCF 交叉认证计划。它唯一能贡献的是**刚化退化对照**：本项目验证链里「帆板刚化 → 退化 sim_05」「全刚化 → 无力矩传播」这两个口径，可以用本仓做第三方复核。

### 3.6 V4 VLA / Isaac Sim 脚手架 —— **不可复用**
无仿真器接口、无渲染、无数据生成、无 RL/学习相关代码。

---

## 4. 接口与输入格式

### 4.1 它吃什么
**不吃 URDF，不吃 YAML，不吃任何配置文件。** 模型 100% 由 Python 代码内联构造，无解析器入口（全仓无 xml / yaml / json 相关 import）。

建模三件套（见 `Code_Python/elements.py` 与 `Code_Python/test.py`）：

```python
base(name, mass, inertia, cc)                        # cc: {连接体号: [x,y,z]}，基座无自身关节
link(name, mass, inertia, j_type, Qi, cc)            # j_type in {'R','P'}；Qi 为相对上位连杆的 RPY 安装角
model(name, bodies=[...], ee={...}, load='...', param={...})
```

- `cc` 语义：`cc[i][k]` = 从**第 i 体质心**指向**第 k 体上关节**的位置矢量，`k == i` 时表示本体自身关节。**表达在该体的质心坐标系中**。这是与 DH / URDF joint origin 最容易搞混的地方，迁移时必须逐条换算。
- `ee` 语义：`{末端点号: (所属体号, 位置[3], 朝向RPY[3], 'I' 或其它)}`。第 4 项 `'I'` 表示该末端点上的外载荷**表达在惯性系**，否则表达在局部系（默认）；这个标志被存进 `SE[1, ie]`，在 `r_ne` 与 `f_dyn` 中触发两条不同的力/力矩变换分支。
- `param` 可选键（`elements.py::model` 内的默认值）：`solver`（`'nb'` Newmark-beta / `'rk'` Runge-Kutta，默认 `'nb'`）、`reps=10`、`beta=1/6`、`gamma=0.5`、`gravity=[0.0, 0.0, -9.80665]`。

### 4.2 坐标系与单位约定
- **单位**：SI。长度 m，质量 kg，惯量 kg*m^2，角度 **rad**，力 N，力矩 N*m。代码中无任何单位换算。
- **姿态表示**：基座姿态用 **RPY = X-Y-Z 固定角**（`utils.py::rpy2dc` = `rotZ(yaw) @ rotY(pitch) @ rotX(roll)`）。
- **旋转矩阵方向约定（易错）**：`rotX/rotY/rotZ` 写的是**被动/坐标系旋转**形式（`rotZ` 为 `[[c,s,0],[-s,c,0],[0,0,1]]`，即标准主动旋转的转置）。因此代码里到处出现 `.T`：`AA[:,0:3] = rpy2dc(Q0).T` 得到的 `AA` 才是**体系→惯性系**的方向余弦阵。移植时如果照抄 `rpy2dc` 而漏掉 `.T`，姿态会整体转置，症状是角动量符号/耦合项错但量级对。
- **关节轴**：**硬编码为局部 Z 轴**（`kinematics.py` 与 `dynamics.py` 顶部各有 `Ez = np.array([0.,0.,1.])`）。任意关节轴只能通过 `Qi` 安装角旋转到 Z 来表达——B601 的 6 轴构型迁移时必须先做这步换算。
- **惯量参考点**：各体惯量矩阵**相对自身质心**（`build_mass_inertia` 文档串明确说明）。
- **状态向量布局**：`Y = [R0(3), Q0_rpy(3), q(num_j)]`，`Yd = [v0(3), w0(3), qd(num_j)]`，`Ydd = [vd0(3), wd0(3), qdd(num_j)]`。注意 `Y[3:6]` 是 RPY 角而 `Yd[3:6]` 是**角速度**（不是 RPY 角速率）——两者不是同一空间的量，积分器靠 `f_dyn_nb`/`f_dyn_rk` 里的 `A0_p = rpy2dc(Y_p[3:6]-Y[3:6]).T @ A0` 做姿态修正来弥合。这一处是本仓最需要谨慎对拍的数值细节。

### 4.3 自由漂浮怎么开
默认 `gravity=[0,0,-9.80665]`，**不是** 0。做在轨自由漂浮必须显式传 `param={'gravity':[0.0,0.0,0.0]}`，否则重力会通过 `r_ne` 的 `F_in[:,i] = mass[i]*(vd[:,i]-gravity)` 混进偏置项，动量守恒立刻不成立。

---

## 5. 许可与使用边界

**判定：MIT License（`LICENSE`，Copyright (c) 2020 Gabriele Gilardi）→ 可复用并保留声明。**

| 允许 | 禁止 |
|---|---|
| 复制、修改、合并、发布、再分发、再许可、商用 | 删除或篡改原版权声明与 MIT 许可全文 |
| 把 `calc_hh` / `r_ne` / `f_dyn` / `utils` 等函数摘取到本项目 `30_simulation/` 或 `70_tools/` 下作为对拍求解器 | 在未保留声明的情况下把代码并入本项目源码 |
| 在论文/答辩材料中引用其算法与实现作为交叉验证来源 | 声称本项目独立实现了这部分（若实际直接摘用） |
| 修改后闭源分发（MIT 不要求开源衍生物） | 以任何形式暗示原作者对结果背书或承担责任（LICENSE 免责条款明确 AS IS） |

**落地要求（本项目内部）**：
1. 若摘取任何函数，必须在文件头保留原 docstring 中的三段声明（`Copyright (c) 2020 Gabriele Gilardi` + Tohoku SpaceDyn 出处）——每个源文件顶部现成的 10 行 docstring 直接照搬即可。
2. 建议把本仓完整 MIT 全文放入 `80_third_party/`，并在文献清单 `50_literature/references/manifest.yaml` 登记来源（原 MATLAB 版出处：Tohoku 大学 Space Robotics Lab，1998，Kazuya Yoshida）。
3. 学术引用应引 Yoshida 的 SpaceDyn 原始文献，而非本 Python 移植版仓库。

---

## 6. 上手最小路径

依赖极轻：**Python 3.6+ / NumPy**（画图另需 matplotlib）。**不需要 MATLAB**。无 `setup.py`、无 `requirements.txt`、无 `__init__.py`。

1. **装依赖**：`pip install numpy matplotlib`（`test.py` 用到 matplotlib；纯计算只需 numpy）。
2. **必须先 cd 进包目录**：所有 import 是扁平的（`from kinematics import ...`、`from utils import ...`），没有包结构。
   ```
   cd F:/space_robotics_references/SpaceDyn_python/Code_Python
   ```
3. **修 matplotlib 兼容**（若用 matplotlib >= 3.5）：`test.py` 里 4 处 `plt.grid(b=True)` 的 `b=` 关键字已被移除，会抛 `TypeError`。改成 `plt.grid(True)`，或直接注释掉绘图段只看 print。**注意：本仓当前为只读参考，请把改动放到 `70_tools/` 下的副本里，不要改这个仓库。**
4. **跑基准例**：`python test.py`。它会打印 `time / R0[2] / q[2] / Q[0] / qd[0] / CoM acc / Kin Ene / Pot Ene / Lin Mom / Ang Mom / tot`。把这组数字存下来作为**回归基线**，后续任何摘取/改写都必须先复现这组数。
5. **切到自由漂浮最小例**：复制 `test.py`，把 `param` 改为 `{'solver':'nb','reps':10,'gravity':[0.0,0.0,0.0]}`，把 `load` 改成 `None`（则 `calc_load` 返回全零），给非零 `qd` 初值，验证 `robot.calc_lin_mom()[0]` 与 `robot.calc_ang_mom()[0]` 在整段积分中守恒到机器精度。**这一步跑通即完成 V1 互证的最小闭环**。
6. **接本项目 6R 构型**：按 4.1 节的 `cc`/`Qi`/`j_type` 语义重建 B601，先验守恒量，再对拍 sim_05 的基座姿态峰值 19.20 度。

---

## 7. 已知限制

### 7.1 能力边界（与本项目场景的差距）
- **纯刚体**。无柔性体、无 ANCF、无浮动坐标法、无模态缩聚。对 V3 帆板与 e15 认证零贡献。
- **无接触/碰撞**。无接触检测、无冲量求解、无阻抗/导纳控制。V2 捕获层无参考实现。
- **无控制器**。`user.py::calc_load` 只能写开环的时间函数；无反馈、无轨迹规划、无 RNS/零空间、无消旋策略。
- **无广义雅可比 GJM 现成函数**（见 3.2 节），只有积木。
- **无闭链**。`connectivity` / `BB` 的构造假定严格树形拓扑（每个连杆恰有一个下位连接），双臂抓同一目标形成的闭链无法表达。
- **无碰撞检测、无关节限位、无奇异处理、无逆运动学**。
- **无地面接触/足端模型**，尽管 README 提到 humanoid，实际未见相关代码。
- **基座是自由的（6 自由度），不是固定基座** —— 这一点与本项目需求是**匹配的**，`HH` 的 `(6+num_j)` 维结构即为自由浮动基座标准形式。

### 7.2 代码质量问题（摘用前必须知道）
- **`utils.py::dc2rpy` 与 `dc2eul` 各有一处括号错位 bug**：`np.abs(R[1, 0] < eps)` 与 `np.abs(R[1, 2] < eps)`，`abs` 被作用在布尔值上（恒为 0 或 1，`1 < eps` 恒 False），导致**奇异分支的判据事实上退化为只看第一个条件**。虽然非奇异分支正确，但姿态接近奇异时行为不可信。摘用 `dc2rpy` 必须先修这一行——它在 `f_dyn_rk` / `f_dyn_nb` 每一步都被调用。
- **`elements.py::model.calc_work` 会直接抛 `AttributeError`**：引用了从未赋值的 `self.qd`；且末端点做功 `WK0`/`WKe` 是写死的 0 加注释 `# will be added later`。**功/能量审计不能用本仓**——这恰恰是本项目 sim_11 能量审计（8.5e-11）和 CTRL-01 能量账本（7.9e-2 → 5.63e-12）最需要交叉验证的地方，此路不通。
- **`elements.py::model.simulate` 的结果记录硬编码**：非 `'base_only'` 分支直接索引 `self.Y[8]`，即**隐含假设 num_j >= 3**；且 `res` 固定只有 5 列，`rec` 参数被接收但完全未使用。要拿全量时间历程必须自己重写 `simulate`（或在 for 循环内直接调 `self.results(t)` 取 `RR/AA/vv/ww/vd/wd`）。
- **`f_dyn` 每步做 `np.linalg.inv(HH)` 显式求逆**，而非 `solve`/Cholesky。对 6+6=12 维无所谓，但数值上不如分解稳健，且与本项目对拍时**求逆方式差异本身可能贡献 1e-12 量级的差**——设置对拍容差时要把这一项算进去。
- **`utils.py::inertia` 的 `'prism'` 分支参数顺序与其 docstring 不符**（见 3.3 节），`'bar'` 分支 `inertia[2,2] = 0.0` 是理想细杆假设（绕自身轴惯量为零），做 12U 结构合成时会低估。
- **无任何单元测试**。`test.py` 是一个演示脚本而非测试：它只 print 数字，没有断言、没有解析解对照、没有守恒量检查。**它的输出没有被任何人验证过是「对」的**——只能当回归基线（自我一致性），不能当正确性证据。这一点与本项目「测试 PASS 不等于科学 Gate PASS」的约定一致：**把本仓当第二实现互证时，两边都不是真值，只有「一致/不一致」这一个信息量**。
- **README 自述 `!!! Work in progress !!!`**，且移植方自称加了「对控制和人形机器人有用的新函数」，但代码中未见这些新增内容 —— 声称与实际有出入，引用时不要转述 README 的能力描述。