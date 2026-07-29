# 06 新成员任务分配

## 1. 选择原则

每名新成员先选择一个主角色。跨角色协作通过冻结接口和证据包完成，不通过多人同时修改同一基线完成。每个任务必须声明：

- `task_id`；
- owned paths；
- forbidden paths；
- 输入哈希；
- 目标 Gate；
- 交付物；
- `PASS / HOLD / FAIL / UNKNOWN` 判据。

## 2. 角色 A：机械结构设计

### 负责

- canonical master skeleton；
- adapter / load spreader；
- B601 cradle 与 stow restraint；
- H10 28 行几何闭环；
- native SolidWorks 装配与图纸；
- 为后续结构分析准备可追踪边界条件。

### 技能

SolidWorks、机械结构、装配公差、接口控制、结构载荷路径。

### 第一个建议任务

在 B5.1R1 隔离目录复核 durable datum 与 occurrence transform，输出一份只读测量报告；在测量闭环前不创建批量替换几何。

### 不得做

- 修改 V2.0/V2.1/V2.2 canonical donor；
- 直接关闭 H10；
- 填写无来源的材料、紧固件、预紧或载荷；
- 用局部零干涉声称连续净空或结构安全。

## 3. 角色 B：机器人仿真与数字线程

### 负责

- accepted URDF 只读复核；
- candidate URDF、MJCF、USD 派生；
- MuJoCo / Isaac Sim / ROS 2 场景；
- joint、frame、limit 和 mesh 映射；
- CAD FK 与 URDF FK 的自动对拍。

### 技能

ROS 2、Python、URDF/MJCF/USD、MuJoCo、Isaac Sim。

### 第一个建议任务

建立只读 topology/hash 检查和一个 1R→2R 最小复位验证，不直接从 proxy 推断完整 6R 通过。

### 不得做

- 修改 accepted URDF；
- 把 proxy 称为 vendor shell；
- 用格式导出成功替代动力学/碰撞 Gate；
- 在 SAFE 或硬件授权之前输出设备命令。

## 4. 角色 C：动力学研究

### 负责

- sim_10 任务可行域的只读复核；
- sim_11 有限接触带宽与 provisional 参数转正；
- sim_12 策略选择与动量账本；
- SAFE-00 输入合约；
- 新物理参数到位后的预注册重跑。

### 技能

MATLAB、Python、多体动力学、刚柔耦合、接触与数值验证。

### 第一个建议任务

建立一页参数 provenance 表，区分已验证量、`PROVISIONAL`、`PLACEHOLDER` 和硬件触发器；不修改冻结 sim 结果。

### 不得做

- 在没有新授权时重跑或改写 sim_01–12；
- 放宽阈值制造 PASS；
- 把 20 ms 接触时间、帆板模态或执行器 CLASS 值写成实测；
- 把 sim_10/11/12 的局部通过写成飞行可行。

## 5. 角色 D：具身智能

### 负责

- Vision 与状态估计接口；
- Dataset 与场景描述；
- Agent 候选生成；
- Physics Tool 调用合约；
- 失败恢复、证据解释和离线回放。

### 技能

Isaac、RL、VLA、任务规划、工具调用、数据治理。

### 第一个建议任务

把 Agent 输出限制为结构化候选：

```text
candidate_action
required_evidence
physics_tools
expiration
fallback
```

并证明 `UNKNOWN` 不会被直接转换为 `ALLOW`。

### 不得做

- 用 RL/VLA 替代动力学；
- 直接输出关节力矩、推进器指令或 SAFE 授权；
- 把离线 `EXECUTE` 标签写成真实执行；
- 声称当前已经存在闭环 VLA 系统。

## 6. 跨角色接口

| 提供方 | 接收方 | 交付 |
|---|---|---|
| A 机械 | B 机器人 | 配置化 CAD/STEP、坐标系、joint datum、表示标签 |
| B 机器人 | C 动力学 | URDF/MJCF 映射、惯量来源、场景 frame 合同 |
| C 动力学 | D 具身智能 | 可行域、binding gate、资源与证据状态 |
| D 具身智能 | C/SAFE | 候选动作、适用域、有效期、来源和失败回退 |
| C/SAFE | A/B/D | `EXECUTE / MODIFY / ABORT / WAIT` 的范围化解释 |

## 7. 每周交付格式

```text
本周状态：
已关闭 Gate：
仍开放 HOLD/FAIL：
新增证据及 SHA-256：
修改路径：
冻结路径差异：
下一个人工或机器 Gate：
禁止外推：
```

下一页：[工程规则](./07_ENGINEERING_RULES.md)

