# SolidWorks Top-Down 机械系统建模规则

> `STATUS: CAD_METHOD_CONTRACT_ONLY`  
> 这些规则不授权当前创建 V2.0 CAD。

## 1. 文件结构

未来获批后，V2.0 使用独立根：

```text
20_engineering/cad/Space_Embodied_Robot_CAD_V2_0/
├── 00_Master_Skeleton/
├── 01_Primary_Structure/
├── 02_Front_Mission_Module/
├── 03_Avionics_EPS_ADCS_Bay/
├── 04_Rear_Service_Module/
├── 05_Robot_Mount_Module/
├── 06_B601_Visual_Arm/
├── 07_Solar_Array_Interface_Module/
├── 08_Payload_Perception_Interface/
├── 09_Service_Access_and_Harness_References/
├── 10_Review_Overlays/
├── Assembly/
└── evidence/
```

## 2. 外部引用纪律

允许的依赖方向：

```text
Master Skeleton
  → subsystem skeleton
  → part
  → subassembly
  → top assembly
```

禁止：

- part 反向驱动 master；
- 两个子装配互相引用；
- 从 V1.0 原生零件建立隐式 in-context 编辑；
- 从外部 OreSat/vendor 文件建立活动外部引用；
- 用失效或无法追溯的绝对路径。

发布给子装配的 skeleton geometry 必须具名，变更必须进入 deviation manifest。

## 3. 命名与属性

每个一级文档至少包含：

```text
OBJECT_ID
SYSTEM_OWNER
PARENT_ID
STRUCTURE_CLASS
REPRESENTATION_LAYER
EVIDENCE_STATE
SOURCE_REFERENCE
FRAME_ID
MASS_OWNER
NO_DYNAMICS_USE
MANUFACTURING_AUTHORITY
EXECUTION_AUTHORITY
CLAIM_LIMIT
BLOCKED_CONSUMERS
```

不允许文件名含中文、空格、逗号或括号。显示名称可以中文，但 `OBJECT_ID` 和文件名保持 ASCII、稳定、唯一。

## 4. 配置纪律

必须具名：

- `STRUCTURAL_REVIEW`
- `SERVICE_ACCESS_REVIEW`
- `DEPLOYED_REFERENCE_Q0`
- `STOWED_PROPOSAL`
- `EVIDENCE_STATE_REVIEW`

每个配置记录：

```yaml
configuration_id:
purpose:
arm_joint_state:
solar_state:
panels_suppressed:
target_included:
interference_scope:
claim_limit:
```

隐藏组件、透明度、爆炸状态和 display state 不能改变物理/证据状态。

## 5. 版本与证据

1. 开工前核对 V1.0 seal SHA-256；
2. V2.0 只新增，不修改 V1.0；
3. 记录输入 source/hash/license；
4. 导出 document/property/feature/component inventory；
5. 原生重开、重建、缺件和外部引用检查；
6. 记录具名配置下的干涉，不把局部结果外推；
7. 生成 raw 和 annotated review views；
8. 建立 V2 evidence seal；
9. 复核冻结 Gate、simulation、config、URDF 和 V1 diff；
10. 人工退出审查。

## 6. 停止条件

以下任一出现，Agent 必须停止：

- 要求填入无来源材料、载荷、质量、CoM、惯量或强度；
- profile、`T_SM`、B601 拓扑或 evidence state 与 SSOT 冲突；
- V1.0 文件被修改；
- external reference 指向活动 vendor/OreSat 文件；
- target、physical TCP 或 contact 被要求进入 active assembly；
- 试图通过 suppress/hide 删除 V1.0 的负结果；
- 未获 `COMP-PROT-03-A4-B3-V2-SYSTEM-MECHANICAL-CAD` 人工批准。
