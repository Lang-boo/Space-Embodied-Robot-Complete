# 在轨服务航天器案例迁移卡

> `STATUS: HISTORICAL_CASE_TRANSFER_ONLY`  
> 案例用于学习系统分层和评审问题，不证明本项目可行。

## 1. NASA OSAM-1

### 已核实事实

- NASA 当前页面明确记录 OSAM-1 被取消并进入 orderly shutdown；
- 2022 年 CDR 页面把系统分成 spacecraft bus、servicing payload、SPIDER payload 和 ground system；
- servicing payload 包含工具、视觉系统和两条机械臂；bus 负责通信、电源和机动等平台职能。

### 可迁移的架构模式

| OSAM-1 模式 | V2.0 迁移 |
|---|---|
| bus 与 servicing payload 分离 | 12U bus bay 与 front mission/robot module 分离 |
| tools/vision/robot 作为任务载荷群 | perception、end-effector、B601 和任务接口各自拥有 owner |
| 平台电源/通信/机动与机器人任务分工 | 中平台舱、后服务舱与前任务舱职责分离 |
| 集成系统审查 | 机械、任务、证据和地面演示边界联合评审 |

### 禁止迁移

- 不写 OSAM-1 已完成在轨示范；
- 不按 OSAM-1 尺寸、质量或硬件对 12U 等比例缩放；
- 不把艺术图、CDR 架构或历史设计当作可制造 CAD；
- 不因 OSAM-1 有机械臂/视觉/工具，就宣称本项目已实现同等能力。

来源：

- https://www.nasa.gov/mission/on-orbit-servicing-assembly-and-manufacturing-1/
- https://www.nasa.gov/technology/nasas-robotic-osam-1-mission-completes-its-critical-design-review/

## 2. JAXA ETS-VII

### 已核实事实

JAXA 官方页面记录 ETS-VII 由 chaser/target 任务关系组成，并实施自动和遥操作 rendezvous-docking、空间机器人与地面经数据中继操作的实验。它是历史任务，不是当前 12U 参考平台。

### 可迁移的架构模式

- 把服务星、目标、地面操作和通信链划为不同系统；
- 机械臂安装、目标接近和姿态控制接口必须协同定义；
- 自动/遥操作模式必须在任务和证据层分开；
- 目标模型不应固定到服务星 active CAD 以伪造捕获。

### 禁止迁移

- 不复制 ETS-VII 的尺度、质量、机械臂或太阳翼；
- 不把 ETS-VII 的在轨成功继承为本项目 Gate；
- 不把地面遥操作、自动交会和机械臂操作压缩成“VLA 自主捕获已实现”。

来源：

- https://global.jaxa.jp/projects/sat/ets7/index.html
- 本地文献：`50_literature/pdf/02_gjm_rns/yoshida2001zrm.pdf`（动力学/控制阅读入口，不是 V2 CAD 参数源）

## 3. DLR TECSAS / DEOS

### 已核实事实

DLR 的 completed-project 页面把 DEOS 描述为在轨服务机器人软硬件关键要素的研究/验证任务概念，并划分远距离交会、近距离接近、绕飞检查、编队、捕获、组合体稳定/标定、组合体机动、遥操作/自主监视和受控离轨等阶段。页面也区分 free-flying 与 free-floating 机器人操作策略。

### 可迁移的架构模式

- 机械架构要支持“捕获前”与“捕获后组合体”两种接口讨论；
- robot mount 需要显式反力链和姿态控制接口，而不是只画一个法兰；
- 接近、捕获、稳定、组合体机动的 keepout/配置需求应分阶段登记；
- free-flying/free-floating 的区别必须由动力学 Gate 管理，不能由 CAD 外观决定。

### 禁止迁移

- 不写 DEOS 已完成在轨飞行示范；
- 不把柔顺捕获或组合体稳定策略写成本项目已实现；
- 不从案例图反推本项目 mount 载荷、尺寸、材料或 stiffness。

来源：

- https://www.dlr.de/de/rm/forschung/projekte/abgeschlossene-projekte/tecsas-deos

## 4. 三案例共同启发

```text
Platform bus
  + Mission / servicing payload
  + Robot–spacecraft interface
  + Perception / tool interfaces
  + Ground and autonomy modes
  + Capture-to-stabilization phase logic
```

在 V2.0 中只迁移上述“分层方法”，不迁移参数、性能和成功结论。
