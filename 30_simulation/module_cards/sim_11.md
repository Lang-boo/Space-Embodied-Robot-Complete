# sim11 刚柔耦合与有限接触带宽知识卡

## 身份

- 模块路径：`30_simulation/sim_11_coupled_dynamics/`
- 资产分类：`LIMITED`
- 原始 Gate：`SIM11_GATES_PASS_WITH_PROVISIONAL_PARAMS`
- Gate 文件：`30_simulation/sim_11_coupled_dynamics/results/sim_11_gate_check.json`
- Gate SHA-256：`287aa84824ced51fb4480dfc3d39e9dafc8ee41b37c9de0f73e2d927263fec10`
- `PROVISIONAL_PARAMS=true`

## 科学问题

自由漂浮树形多体、B601 6R 机械臂和有限模态帆板在机械臂扫掠及旋转目标捕获中，是否满足守恒/能量/退化/收敛/交叉求解合同；有限接触带宽是否能形成可审计的柔性侧证据？

## 模型与范围

- 模型：浮动基座树形多体 + FFR 帆板（默认每侧 3 模态）+ B601 6R + 有限接触窗。
- 场景 A1：机械臂扫掠；场景 A2：150 kg、3 deg/s 目标捕获。
- 主积分器：Radau；交叉求解：BDF。
- 排除：真实帆板/夹爪参数认证、最终安全候选 ANCF 认证和 Paper 1 柔性分类 Gate。

## 机器证据

| Gate | 结果 | 核心含义 |
|---|---|---|
| G1 动量 | PASS | 约简/全量/接触窗动量残差满足合同 |
| G2 能量审计 | PASS | 无阻尼与含耗散口径满足阈值 |
| G3a | PASS | FFR 与 sim07 ANCF 帆板组件级退化对比；非整星逐点等价 |
| G3b | PASS | 刚性帆板退化与 sim05 对照 |
| G3c | PASS | 全刚化组合体与 sim01 式刚体传播对照；非 24 kg 工件逐点同构 |
| G4 收敛 | PASS | 20 ms 名义接触窗下 m3→m4→m5 前向加密满足 1% 合同 |
| G5 交叉求解 | PASS | Radau/BDF 合同内一致 |

`next_stage_authorized=true` 是该 Gate 文件的原始字段；它不消除暂定参数，也不自动授权本任务实施新仿真。

## 可用于论文的表述

- 可写：在当前暂定模型合同内，有限接触带宽的耦合模型通过 G1–G5。
- 可写：理想冲量的柔性能量指标存在模型域边界，有限接触窗提供了当前主判据。
- 可写：退化对比的适用范围是帆板组件或同一全刚化组合体，不能扩大为所有整星状态逐点等价。
- 禁止写：真实航天器柔性参数已经认证。
- 禁止写：20 ms 是 B601 实测接触时长。
- 禁止写：sim11 已把柔性加入 sim10/sim12 正式安全域。

## 参数与假设

Gate 明确列出的暂定字段：`n_modes`、`mode_shape`、`stiffness_case`、`zeta_modal`、`contact_T_c`。名义接触时长为 20 ms，等待 B601 夹爪实测。

## 上下游接口

- 上游：几何/质量 SSOT、sim05、sim07、sim01 退化锚点。
- 下游：Q2 柔性边界、Paper 1 方法/限制；不得直接提升 e15 认证状态。
- Paper 1 角色：C3 有限接触带宽的 `LIMITED` 侧证据。

## 解锁条件

升级为高置信柔性证据需要实测/FEA 参数、接触时间证据和新的预注册 Gate；最终候选仍需 e15 ANCF 交叉认证。

## 来源

- `30_simulation/sim_11_coupled_dynamics/results/sim_11_gate_check.json`
- `20_engineering/config/coupled_scene/coupled_model_v0.yaml`
- `20_engineering/config/coupled_scene/scene_A2_capture.yaml`
- `20_engineering/config/geometry/flexible_appendage_v1.yaml`

`last_verified_head: b75352c1c226c0f3e9a4bc9c469b766e06f41616`

