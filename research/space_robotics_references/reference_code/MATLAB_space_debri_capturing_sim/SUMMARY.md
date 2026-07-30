# SUMMARY（检索锚点 / 只读调研产出）

> 本文件由外部只读调研代理生成，仅用于本项目（中国研究生未来飞行器创新大赛，12U 服务星 + B601 6R 臂）检索定位，不修改仓库任何其他内容。
> 仓库：`MATLAB_space_debri_capturing_sim`（Tohoku University Space Robotics Lab, Orbital Team）
> 对位缺口：**V2 接触捕获 / 阻抗匹配层结构参考**

---

## 1. 它解决什么

这是东北大学 Space Robotics Lab（吉田和哉研究室）双臂在轨服务机器人试验台的**捕获仿真代码**，用 MATLAB 写成，核心能力是：自由漂浮基座双臂机器人 + 翻滚非合作目标的**接触力计算、接触状态判定、阻抗/导纳反力抑制、以及“多次点触消旋 → 双手直接笼罩（caging）捕获”的完整策略状态机**。动力学底层复用同实验室的 SpaceDyn v2r0 工具箱（自由漂浮多体、广义雅可比、系统动量），仓库内自带一份并做了双臂扩展（`self_update/` 目录）。理论出处见 `README.md` 的引用：Uchida, Uno, Yoshida, "Space Debris Reliable Capturing by a Dual-Arm Orbital Robot: Detumbling and Caging", iSpaRo 2024, pp.194-201, DOI 10.1109/iSpaRo60631.2024.10687710；caging 判据溯源到室内前辈（阿部）硕士论文 p42，另引 Matsushita & Yoshida (i-SAIRAS 2020)、Hase, Nagaoka & Yoshida (i-SAIRAS 2018)。二维（平面气浮台对应）代码成熟可跑并做过参数扫掠；三维代码作者自己标注 **under developing**。

---

## 2. 关键文件路径（全部实际打开或 ls 核实过，相对仓库根）

| 路径 | 说明 |
|---|---|
| `LICENSE` | MIT，Copyright (c) 2024 Space Robotics Lab -- Tohoku University。 |
| `README.md` | 顶层说明：环境要求（R2020a/R2022b/R2023a）、路径设置警告（2D 与 3D **不可同时**加入 MATLAB path）、引用信息、SpaceDyn 帧约定 FAQ。 |
| `two-dimensional/README.md` | 2D 仿真结构说明：主循环四大块、Controller/Pathway 类职责、常改参数清单与含义（含 `damp`/`elast`/`friction` 的物理解释）。 |
| `two-dimensional/src/main_sim.m` | 2D 主循环入口（函数式，可传 `param`）：数据保存 → 接触力 → 目标状态估计 → 控制 → 前向动力学积分 → 状态判定 → 终止条件着色输出。 |
| `two-dimensional/src/contact/calc_contactForce.m` | **接触模型核心**。末端球 vs 方形目标：多维数组（xyz × 目标边 × 末端球）批量判定“最小侵入量边”，Kelvin-Voigt 弹簧阻尼法向力 + 库伦切向力，输出 `edgeWrench 6x4 / targetWrench 6x1 / isContact 1x4`；显式禁止吸引力（`targetForcesN(targetForcesN<0)=0`）。 |
| `two-dimensional/src/control/Controller.m` | **阻抗匹配层核心**。`controlMode` = `DIRECT` / `DIRECT_IMP` / `MULTIPLE` / `TEST1-3`；`impedance()` 方法含两种模式：`proportional`（力比例速度）与 `addmitance`（虚拟质量-阻尼-刚度导纳律，Euler 积分出目标末端速度）。 |
| `two-dimensional/src/control/calc_tau_from_ee_vel.m` | **自由漂浮逆运动学→力矩映射**：`qd_des = pinv(J)*(v_des - Jb*inv(Hb)*PL)`，即扣除系统动量引起的“表观速度”后再求关节速度，随后 `tau = H_ast*qdd + C_ast`。惯性系用 Jg，基座系用 Jm。 |
| `two-dimensional/src/control/calc_tau_from_ee_base_vel.m` | 同上的扩展版：目标向量含基座 3 自由度 + 双末端，用于 `achieveVelocity()`。 |
| `two-dimensional/src/control/pathway/Pathway.m` | 目标末端位姿序列类（含 `directCapture` / `contactDampen` 目标点生成、速度型 `str_str`/`str_tru`/`str_poly3`/`str_fbk`）。 |
| `two-dimensional/src/control/state/State.m` | 捕获状态机真值：`isCapture / isPinch / isBaseContact / targetSlow / targetStop / goneAway / hasBeyondMaxContactForce / hasAccidentalContact` + 各事件时刻。 |
| `two-dimensional/src/control/state/judge_isCaptured.m` | **caging（object-closure）成功判据**：先算 C-space 边长上下界 U1/U2、末端张开量 S1..S4，再判目标质心是否落在闭包内。 |
| `two-dimensional/lib/calc_gj_DualArmRobo.m` | **手写版双臂广义雅可比**：`Jg = [Jm_L - Jb_L*inv(Hb)*Hbm_L, -Jb_L*inv(Hb)*Hbm_R; ...]`，含 Jt/Jtw/Hw/Hbm 全部中间量。 |
| `two-dimensional/lib/spacedyn_v2r0/self_update/calc_gj_2arm.m` | **SpaceDyn 版双臂广义雅可比**（返回 `GJ2A 12xn, Jb 12x6, Jm, HH`）。与上一条构成**同一物理量的两个独立实现**。 |
| `two-dimensional/lib/spacedyn_v2r0/self_update/calc_momentum.m` | 系统动量 `PL = HH(1:6,1:6)*[v0;w0] + HH(1:6,7:end)*qd`，可直接做守恒对拍量。 |
| `two-dimensional/lib/spacedyn_v2r0/self_update/calc_asuta_2arm.m` | 双臂“约化”广义惯性矩阵 `H_ast` 与非线性项 `C_ast`（自由漂浮消去基座自由度后的等效臂动力学）。 |
| `two-dimensional/parameters/` | 参数入口：`set_Param.m`（聚合）、`generalParam.m`（`divTime=1e-3`、`endTime=25`、保存路径）、`contactParam.m`（`elast=800, damp=2, friction=0.3`）、`controlParam.m`（`mi/di/ki`、`impedanceDuration=0.35`、判定阈值）、`robotParam.m`、`targetParam.m`。 |
| `two-dimensional/src/robot/DualArmRobo_LP.m` | 机器人**拓扑/几何/质量表**（SpaceDyn LP 结构体：`BB/SS/S0/SE/J_type/c0/cc/ce/m/inertia`）——非 URDF，是理解输入格式的关键文件。 |
| `two-dimensional/src/target/TargetSquare.m` | 目标（方块碎片）类：自身也是一个 SpaceDyn 单体，`update()` 调 `f_dyn_rk2` 积分。 |
| `two-dimensional/parametric_study/parametric_sim.m` | **阻抗参数扫掠脚本**（iSpaRo2024 用）：对 `mi x di x ki x 目标角速度 w` 四重循环跑 `main_sim`，把捕获结果着色写成 LaTeX 表格。 |
| `three_dimensional/MainSimulation.m` | 3D 主脚本（脚本式，非函数）；每臂 3 个末端球，`roboExtWrench 6x7`。 |
| `three_dimensional/src/contact/calc_contactForce.m` | 3D 接触力：末端球 vs 长方体（12 个面/棱/顶点候选），结构与 2D 同源。 |
| `three_dimensional/Readme.md` | 一句话：3D 仿真 **under developing**（重要的可信度边界）。 |
| `two-dimensional/blender/DualArm Robot/dualArm.py` | Blender `bpy` 脚本，把仿真导出的 CSV 轨迹回放成渲染动画（比赛答辩可视化可借鉴思路）。 |

---

## 3. 对本项目可复用什么

**主用途：V2 接触捕获 / 阻抗匹配层的结构参考。**

1. **接触力子模块的“合同形状”** —— `two-dimensional/src/contact/calc_contactForce.m`
   它给出一个可直接对标的接口：`(机器人状态, 目标状态, 接触参数) -> (末端 wrench 6xN, 目标 wrench 6x1, isContact 布尔向量)`。我们的 `sim_11` A2 捕获冲量目前用“等冲量半正弦有限接触窗”（`src/contact_window.py`，`T_c=20 ms` PROVISIONAL），本库是**同一物理层的另一种建模路线（penalty/Kelvin-Voigt 连续接触）**。两者可做同题不同法对拍：给定同一相对速度与穿透深度，比较冲量模 |J| 与角动量变化。注意其“最小侵入量边即接触边”的选边逻辑和“法向力不许为负”的裁剪，是复现接触带宽 Gate 时值得照抄的两条工程细节。

2. **阻抗/导纳律的最小可用形式** —— `Controller.m` 中 `impedance()` 的 `addmitance` 分支
   核心三行（末端 6 维 = 左手 [x,y,theta] + 右手 [x,y,theta]）：
   `desEEAcc = force./mi - desEEVel.*di./mi - deltPosLike.*ki./mi;`
   `desEEVel = desEEVel + desEEAcc*dt;  deltPosLike = deltPosLike + desEEVel*dt;`
   参数默认 `mi=0.2, di=0.1, ki=0.1`（`controlParam.m`）。这可以直接作为我们 **V2 阻抗匹配层的参考实现骨架**：它把“接触力传感 → 虚拟质量-阻尼-刚度 → 目标末端速度 → 广义雅可比 → 关节力矩”的链路走通了，且**明确区分了“接触瞬间”与“接触后维持窗（`impedanceDuration*0.8` 后强制 `stopEndEffector`）”**。这套时窗切分逻辑与我们 sim_11 的接触窗口口径可以互相校核。

3. **阻抗参数的扫掠范式** —— `parametric_study/parametric_sim.m`
   它是“最优阻抗参数 = binding gate 的函数”这一类结论的现成实验脚手架：对 `mi ∈ {0.01,0.05,0.1,0.5}`、`di ∈ 0:0.75:7.5`、`ki ∈ 0:4:40` 全扫，每格输出一个离散捕获结局（成功/减速/挟持/推飞/基座碰撞）。我们的 `sim_10` 四门 fail-closed 九千点扫描、`sim_12` 策略证明集在**结果编码方式**上可以借鉴（它用 LaTeX 单元格着色直接产出论文表格）。

4. **V1 自由漂浮基座 + GJM 的独立互证（次要但很有价值）**
   本库同时存在**两个独立实现**：`lib/calc_gj_DualArmRobo.m`（作者手写，注释明确说“为学习起见没有直接调 SpaceDyn”）与 `lib/spacedyn_v2r0/self_update/calc_gj_2arm.m`（基于 SpaceDyn）。这正好补上 “V1 缺少独立实现互证” 的缺口：把我们 `sim_05` 的单臂 6R 场景退化成单臂输入（`num_e` 指定一条链），用 `lib/spacedyn_v2r0/calc_gj.m` / `calc_gj11.m` 与我们的 Python GJM 对拍雅可比矩阵元素，并用 `calc_momentum.m` 对拍动量守恒残差。注意这是**第三方独立代码路径**，符合“交叉求解器互证”的证据要求（但不是 ANCF 求解器）。

5. **捕获成功判据的可移植部分** —— `judge_isCaptured.m` + `State.m`
   caging 闭包判据是纯几何的（末端球直径 d、目标边长 lt、末端张开 l、目标姿态角 th_t），可以作为我们“成功评估器合同九判据”中**几何闭包类判据**的一个已发表参照。`State.m` 里的 `hasAccidentalContact`（在不该接触的相位发生接触）、`hasBeyondMaxContactForce`（超过 `maxContactForce`）两个布尔量，是很好的**负结果标记位**设计。

**明确不可复用**：本库对 V3（ANCF 柔性帆板交叉求解器）、12U 平台质量/惯量自底向上合成、V4（Isaac Sim/VLA 数据生成）**没有任何素材**——见第 7 节。

---

## 4. 接口与输入格式

- **不吃 URDF。** 全仓库检索 `*.urdf / *.xml / *.yaml / *.json / *.csv` -> **零命中**。模型完全由 MATLAB 函数返回的结构体描述。
- **模型描述 = SpaceDyn LP 结构体**，构造入口 `two-dimensional/src/robot/DualArmRobo_LP.m`（目标侧 `TargetSquare_LP.m`）。关键字段：
  - `BB(i)`：连杆 i 的父连杆号（基座为 0）；`SS`：连接矩阵（对角 -1）；`S0`：直连基座的连杆标记；`SE`：末端连杆标记；
  - `J_type`：`'R'` 转动 / `'P'` 移动；`num_q`：不含基座的连杆数；
  - `c0(:,i)`：基座质心 -> 关节 i 的位置矢量（基座系）；`cc(:,n,m)`：连杆 n 质心 -> 关节 m 的位置矢量；`ce(:,n)`：末端连杆质心 -> 末端点；
  - `m / m0 / inertia / inertia0 / mass`：质量与惯量（惯量按 `3x3n` 横排拼接）。
- **状态 = SV 结构体**，由 `lib/spacedyn_v2r0/init_SV_DAR.m` 初始化，字段含 `R0,A0,Q0,v0,w0,q,qd,qdd,RR,AA,vv,ww,F0,T0,Fe,Te`。前向动力学 `f_dyn_rk2.m`（RK2）逐步推进。
- **参数入口** = `parameters/set_Param.m` 聚合的 5 个函数（general / robot / target / control / contact），全部是**硬编码 MATLAB 函数**，改参数即改源码（没有外部配置文件——这与我们“参数卡 YAML 化”的规范相反，移植时需自行外化）。
- **全局变量约定**（`main_sim.m` 顶部）：`global d_time`（步长，默认 1e-3 s）、`global Gravity = [0 0 0]'`（**自由漂浮，无重力**）、`global Ez = [0 0 1]'`。
- **单位**：SI —— m / kg / s / rad（`robotParam.m` 头注释明写 `[kg],[m],[s]`）；角速度 rad/s，力 N，力矩 N*m，接触弹性 `elast` 量纲为 N/m、阻尼 `damp` 为 N*s/m。
- **坐标系与旋转约定**（顶层 `README.md` 的 FAQ，务必遵守）：
  - `LP.cc(:,n,n)` 等位置矢量在**连杆 n 自身坐标系**中表达；
  - **关节轴 = 连杆坐标系 Z 轴**；
  - `rpy2dc(Q)` 返回的是 **{b} -> {s} 的帧旋转**（内旋 x->y->z）；若要 {s} -> {b} 作用于矢量，需**左乘 `rpy2dc(Q)'`**（这是最容易踩的坑，作者专门写进 FAQ）；代码中 `SV.A0 = rpy2dc(Q0)'`。
- **2D 平面约束的实现方式（重要陷阱）**：不是降维，而是把面外惯量设成 `1e9`（见 `robotParam.m` 的 `inertia_base`、`targetParam.m` 的 `inertia`），用巨大惯量“冻结”面外自由度。移植到真三维时必须换掉这些 `1e9`。
- **2D 与 3D 的字段名不一致**：2D 用 `param.contact.damp`，3D 用 `param.contact.damper`（`three_dimensional/parameters/contactParam.m`）。跨目录复制代码会静默报 undefined field。

---

## 5. 许可与使用边界

**判定：MIT 许可 -> 可复用，但必须保留声明。**
`LICENSE`：`MIT License, Copyright (c) 2024 Space Robotics Lab -- Tohoku University`。另外 `two-dimensional/src/main_sim.m` 与 `three_dimensional/MainSimulation.m` 文件头各自内嵌一份 MIT 声明，署名 `Akiyoshi Uchida`。注意 `lib/spacedyn_v2r0/` 内多个文件头带独立署名 `(C)1998 The Space Robotics Lab. directed by Kazuya Yoshida, Tohoku University`——SpaceDyn 本体的许可以其上游仓库（github.com/Space-Robotics-Laboratory/SpaceDyn）为准，若要**再分发** `lib/` 内容需单独核验上游 LICENSE，本仓库根 LICENSE 未必覆盖该第三方子集。

| 允许 | 禁止 / 需额外确认 |
|---|---|
| 阅读、复制、修改其算法与代码用于本项目仿真 | 移除或篡改 MIT 版权声明与许可全文 |
| 把接触力/导纳律/GJM 实现移植（含改写为 Python）并用于参赛提交 | 声称该实现为本队原创（学术诚信问题，非许可问题） |
| 在论文/答辩中引用其方法与结论 | 使用其代码或结果**而不引用** `uchida2024`（README 明确要求学术使用需引用） |
| 在我方仓库内**带 LICENSE 全文**地 vendor 一份 | 直接把 `lib/spacedyn_v2r0/` 当作 MIT 再分发（需先核验 SpaceDyn 上游许可） |
| 使用其参数值作为“文献参照量级” | 把其质量/惯量当作我们 12U 平台的设计依据（物理对象不同，见第 7 节） |
| 借鉴 Blender 渲染流程 | 直接分发 `.blend` 二进制资产而不核对其内嵌模型来源 |

---

## 6. 上手最小路径

1. **环境**：MATLAB（README 声明验证过 R2020a / R2022b / R2023a）。只依赖 MATLAB 基础功能，无需额外工具箱。注意 `two-dimensional/lib/calc_gj_DualArmRobo.m` 用到 `pagemtimes`，该函数在较老的 MATLAB 版本上不存在——若报 undefined，改走等价路径 `lib/spacedyn_v2r0/self_update/calc_gj_2arm.m`。
2. **设置路径**：MATLAB -> Home -> Set Path -> Add with Subfolders，**只加 `two-dimensional/` 一个目录**（README 明确警告 2D 与 3D 不可同时加入，两边同名函数会互相遮蔽）。
3. **改保存路径**：编辑 `two-dimensional/parameters/generalParam.m` 的 `gParam.dataSavePath`（默认 `'./dat'`）；首跑建议把 `makeAnimation`/`makeGraph` 设为 `false` 以缩短耗时。
4. **缩短首跑时长**：同文件把 `gParam.endTime` 从 `25` 改到 `3~5`（步长 `divTime=1e-3`，25 s 是几万步）。
5. **跑最小例子**：命令行执行 `param = set_Param(); main_sim(param);`（或直接打开 `two-dimensional/src/main_sim.m` 点 Run，`arguments` 块会自建默认参数与数据目录）。默认场景 = 目标方块 0.15 m、2.34844 kg、初始 `w_z = 1 rad/s`、控制模式 `MULTIPLE`（多次点触消旋后笼罩捕获）。终端打印 `time` 与最终着色结局串。
6. **（可选）阻抗扫掠**：跑 `two-dimensional/parametric_study/parametric_sim.m`，产出 `mi/di/ki` 网格的捕获结局表；这是复现 iSpaRo2024 那张参数表的入口。**注意它默认 `endTime=45` 且四重循环，机时很大，先把网格改小。**
7. **（可选）渲染**：用 Blender 打开 `two-dimensional/blender/DualArm Robot/dualArmRobo.blend`，在 `dualArm.py` 里改 CSV 路径后执行；**务必另存新名**以免覆盖原始 blend。

---

## 7. 已知限制（与本项目场景的差距）

1. **基座是自由漂浮的（这点对我们有利）**，`Gravity=[0 0 0]'`，系统动量由 `calc_momentum.m` 显式参与控制律——不是固定基座机械臂库。
2. **成熟的只有 2D 平面。** `three_dimensional/Readme.md` 作者自述 "under developing"；3D 的 main 是脚本而非函数、缺 `parametric_study`、`State.update` 的入参签名与 2D 不同（少 `controller`）、`src/control/` 下缺 `judge_baseContact.m` 与 `judge_isPinched.m`。**任何三维结论都不能直接采信**。
3. **完全没有柔性体。** 无 ANCF、无浮动坐标法、无帆板、无模态——对我们 V3 的 `REPEAT_ANCF_CERTIFICATION`（e15 最大差 5.64% > 5%）**零帮助**，不能作为交叉求解器。
4. **它是双臂平面机构，我们是单臂 6R。** 本库每臂 3 主动关节 + 1 被动柔顺腕（`robotParam.compliantWrist`，默认 `false`）。`Jg` 的分块结构（`Jm - Jb*inv(Hb)*Hbm`）是通用的，但双臂耦合项 `-Jb_L*inv(Hb)*Hbm_R` 在单臂场景不存在，移植时需自行退化。
5. **物理对象量级差两个数量级。** 基座 8.3084 kg、目标 2.34844 kg、目标边长 0.15 m、臂长 0.25/0.18/0.13655 m——这是**地面二维气浮试验台**的实物参数，不是在轨 12U（我们是 150 kg 碎片 / 22 kg 目标星）。**不能用作 12U 平台质量/惯量自底向上合成的依据**，该缺口本库不补。
6. **接触模型的简化**：penalty 法向弹簧阻尼 + `sign(v_t)` 库伦切向力（切向速度过零处会抖动），无滚动/扭转摩擦，无赫兹非线性与接触面积，无夹爪闭合动力学（末端只是刚性小球，`diameter_endTip=0.03 m`）。B601 夹爪闭合时间 `T_c` 这类量在此库中无对应物。
7. **文件头自注的数值风险**：`two-dimensional/src/contact/calc_contactForce.m` 第 6 行作者明写“回転角速度が大きい場合，計算誤差が大きくなる”（目标角速度大时接触计算误差变大）。我们的场景恰恰是“翻滚”目标，引用其结果时必须带这条限定。
8. **无任何测试、无机器裁决、无守恒 Gate。** 仓库内既没有单元测试也没有回归基线；`calc_momentum.m` 只是一个可调用的量，作者未把守恒残差做成通过/失败判据。按我们的治理规则，**其任何数值都只能作为“文献参照”，不能升级为科学结论**。
9. **`estimate_target.m` 是空壳**（`target = Target;` 直接返回真值），即目标运动状态“估计”环节**未实现**——所有控制律用的都是仿真真值。若要论证“带界不确定目标”（`BRIDGE-UT`），此处**没有可复用的估计器**。
10. **工程可用性**：注释几乎全是日文；`DualArmRobo_LP.m` 等少数文件的注释是 Shift-JIS 编码，在 UTF-8 环境下读出来是乱码（代码本身不受影响）。参数无外部配置文件，全部硬编码在 `.m` 函数里。
11. **无 Isaac Sim / 无 ROS / 无学习组件**，与 V4（VLA/具身数据生成）完全无关。