# 07 工程规则

## 1. 六条绝对禁止事项

1. **禁止修改 accepted URDF。**  
   `arm_b601_v1.urdf` 是 B601 拓扑、运动学和动力学质量权威。

2. **禁止修改冻结 V2.0/V2.1/V2.2 基线。**  
   新工作只进入具名隔离候选目录，不覆盖 donor。

3. **禁止把候选设计称为完成设计。**  
   `CANDIDATE_HOLD`、`DESIGN_PROPOSAL`、proxy、staging 和参考包络都必须保留原标签。

4. **禁止把仿真结果称为飞行验证。**  
   软件测试、科学 Gate、地面部件验证、微重力验证和飞行资格是不同层级。

5. **禁止用视觉 CAD 质量替代动力学质量。**  
   SolidWorks 默认密度、工程图重量栏、STEP 体积和 mass surrogate 不能覆盖 URDF 或实体称重。

6. **禁止删除或淡化 `FAIL / HOLD / UNKNOWN / REPEAT`。**  
   新证据只能通过新的具名 Gate 替代旧裁决，历史负结果继续保留。

## 2. 进一步红线

- 不手改 Gate JSON、阈值或绑定哈希；
- 不因目录存在、文件可打开或截图清晰而升级能力；
- 不把局部静态零干涉写成连续扫掠安全；
- 不把 q0 或候选 STOW 写成批准的发射收拢态；
- 不把 12U 级内部构型写成某部署器/CDS 合规；
- 不向外分发带内部研究/不再分发限制的 vendor 几何；
- 不在缺少载荷、材料和连接时运行并宣传装饰性 FEA；
- 不让 Agent、RL 或 VLA 绕过 Physics Tool 和 `SAFE-00`；
- 不在 `next_stage_authorized=false` 时启动下一阶段；
- 不把工作树 `LOCAL_ONLY_UNTRACKED` 资产称为 Git 已验收基线。

## 3. 状态词典

| 状态 | 含义 | 允许措辞 |
|---|---|---|
| `PASS` | 在明示范围和判据内通过 | “在 X 范围内通过” |
| `PASS_WITH_PROVISIONAL_SCOPE` | 通过但关键参数或适用域暂定 | 必须列出 provisional 字段 |
| `HOLD` | 资产或合同存在，但缺输入、审查或资格 | “已建立，等待……” |
| `FAIL` | 已运行且不满足判据 | “失败原因已定位” |
| `UNKNOWN` | 没有足够证据评价 | 保持未知，不能按零或通过处理 |
| `BLOCKED` | 上游 Gate、授权或关键参数阻塞 | 明确触发器 |
| `REPEAT` | 有效负结果，需要新版本或新输入复核 | 保留原裁决 |
| `PLANNED` | 只有方案、任务卡或接口 | 不得用完成时态 |
| `FROZEN` | 当前版本只读 | 可复核、不可为 PASS 改写 |

## 4. 质量与几何纪律

### B601

- accepted URDF 质量源小数为 `4.6955559493429862 kg`；
- 该值是数字模型权威，不是实体称重；
- CAD 不得把该值替换为默认密度计算结果；
- mass surrogate 只验证质量数值携带，不复现真实几何 CoM/惯量。

### 整星

- 物理 BOM、总质量、质心、惯量和裕量未闭合；
- 历史 ledger 数字不得写成当前整星质量；
- 不知道的字段保留 `TBD / PLACEHOLDER / UNSOURCED_BLOCKED`；
- 每个质量必须带 source、frame、reference point 和 status。

### 几何

- 坐标系、单位和变换必须显式；
- imported face 不能直接作为 durable mate 基准；
- visual、collision、kinematic、mass 表示必须分层；
- 接触、搭接、间隙和碰撞必须采用不同语义。

## 5. 标准工程循环

```text
PLAN
  → INPUT/HASH LOCK
  → IMPLEMENT IN ISOLATED CANDIDATE
  → TEST
  → SCIENCE/CLAIM AUDIT
  → GATE
  → REPORT
```

任何阶段如果发现：

- 冻结哈希变化；
- 权威冲突；
- 外部引用泄漏；
- 关键参数无来源；
- 测试只能通过隐藏失败；

立即停止并记录 `HOLD`，不要自行扩大任务范围。

## 6. 报告最低要求

每个结论至少绑定：

- claim text；
- scope；
- source file；
- source SHA-256；
- Gate/verdict；
- scenario/configuration；
- provisional fields；
- allowed wording；
- forbidden wording；
- next gate。

返回：[新成员技术介绍包首页](./README_NEW_MEMBER.md)

