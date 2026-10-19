# 仿真、控制与机器 Gate 目录

- [spacecraft_dynamics 动力学库](mujoco_chrono_rigid_flex_candidate_v1/README.md)：官方 Chrono 求解自由刚体与双 ANCF 柔性帆板，MuJoCo 回放真实状态；提供 Python 调用接口、16 项测试与可复现示例。参数待标定，不继承既有 Gate。

每个新模块应尽量采用自包含结构：

```text
<module>/
  src/
  tests/
  results/
  docs/
  README.md
```

现有 `sim_01` 至 `sim_12`、`safety_00`、`control_01/02` 的状态和精确 Gate 路径见 [`../10_research/00_project_architecture/simulation_scenario_map.md`](../10_research/00_project_architecture/simulation_scenario_map.md)。

竞争期路径锁定例外：

- sim_09 仍分布在根目录 `src/tests/results/figures/tables` 的同名子目录中。
- e15/e16 仍保留在仓库根目录。
- 这些路径已进入冻结清单和机器证据，REORG-02 不物理搬迁，也禁止在整理过程中重新运行科学实验。
