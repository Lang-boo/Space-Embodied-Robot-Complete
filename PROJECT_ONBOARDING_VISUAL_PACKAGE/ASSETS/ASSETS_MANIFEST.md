# ASSETS 清单 — PROJECT_ONBOARDING_VISUAL_PACKAGE_V1.0

生成日期：2026-07-29。所有图片均为**仓库真实文件的原样复制**（未修改内容），来源路径相对项目根目录。
权威标记：`frozen_v22`=V2.2 NATIVE 冻结基线派生视图；`v22_engineering`=V2.2 工程线视图（参考级）；`accepted_b50`=B5.0 验收证据；`candidate_b51`=B5.1 候选设计（禁止当作已完成）；`witness_b51r1`=B5.1R1 测量见证；`sim_result`=仿真结果（非飞行验证）；`evidence`=40_evidence 证据可视化；`drawing`=工程图样。
另见 `ASSET_MANIFEST.csv`（失败子代理 agent-11 遗留的首批 10 张清单，含 sha256）。

## V2.2 航天器（frozen_v22 / v22_engineering）

| 文件 | 来源 | 尺寸 | 内容 | 权威标记 | 建议章节 |
|---|---|---|---|---|---|
| asset_v22_iso_stowed_01.png | 20_engineering/cad/Space_Embodied_Robot_CAD_V2_2_NATIVE/views/v01_iso_stowed.png | 1210×880 | V2.2 NATIVE 冻结 STOW 等轴视图 | frozen_v22 | Cover / Ch2 |
| asset_v22_top_01.png | 同目录 v03_top.png | 1210×880 | V2.2 顶视（太阳翼/收拢走廊） | frozen_v22 | Ch2 |
| asset_v22_right_01.png | 同目录 v04_right.png | 1210×880 | V2.2 右视 | frozen_v22 | Ch2 |
| asset_v22_section_Y0_01.png | 同目录 v05_section_Y0.png | 1210×880 | V2.2 Y0 剖面（三舱布局） | frozen_v22 | Ch2 |
| asset_v22_cutaway_01.png | 同目录 v10_cutaway_quarter.png | 1210×880 | V2.2 四分之一剖切 | frozen_v22 | Ch2 |
| spacecraft_v22_native_iso_stowed.png | 同 asset_v22_iso_stowed_01（agent-11 首批复制，含 sha256） | 1210×880 | 同上 | frozen_v22 | Cover 备选 |
| spacecraft_v22_full_assembly.png | 20_engineering/cad/Space_Embodied_Robot_CAD_V2_2/100_Mechanical_Continuation/snapshots/full_assembly_isometric_20260726T125048Z.png | 1800×1200 | V2.2 总装等轴快照（工程参考级） | v22_engineering | Cover / Ch2 |
| asset_v22_state_lfail_01.png | V2_2/130_B601_Vendor_CAD_Direct_Integration_03/views/v07_state_lfail_top.png | — | L_FAIL 单翼故障态顶视（状态机验证=HOLD） | v22_engineering | Ch2 |
| asset_v22_state_rfail_01.png | 同目录 v08_state_rfail_top.png | — | R_FAIL 单翼故障态顶视（HOLD） | v22_engineering | Ch2 |
| asset_v22_b601_adapter_01.png | 同目录 v09_adapter_iso.png | — | B601 安装适配器区域视图 | v22_engineering | Ch2 / Ch3 |
| asset_v22_wrist_support_01.png | 同目录 v10_support_iso.png | — | 后腕部支撑区域视图 | v22_engineering | Ch2 |

## B601 机械臂（vendor 真实几何 / accepted_b50 / v22_engineering）

| 文件 | 来源 | 尺寸 | 内容 | 权威标记 | 建议章节 |
|---|---|---|---|---|---|
| b601_vendor_q0.png | V2_2/130_.../views/v02_arm_q0_iso.png | 1210×880 | vendor B601 真实几何 q0 参考渲染（q0 非批准发射收拢矢量） | v22_engineering | Cover / Ch3 |
| b601_vendor_stow.png | 同目录 v01_arm_stow_iso.png | 1210×880 | vendor B601 STOW v2（clock 25°）渲染，候选/参考级 | v22_engineering | Ch3 |
| b601_integrated_stowed.png | 同目录 v03_state_stowed_iso.png | 1210×880 | 航天器+真实臂 STOWED 集成（接口/收拢资格仍 HOLD） | v22_engineering | Cover / Ch3 |
| b601_state_deployed.png | 同目录 v06_state_deployed_iso.png | 1210×880 | DEPLOYED_NOMINAL 静态上下文（非连续运动证据） | v22_engineering | Ch3 |
| asset_b601_q0_01.png | B5_0_.../B50_NATIVE_20260727T2214Z/reviews/B50_B601_ENGINEERING_ARM_Q0_vtk_review.png | 1600×1000 | B5.0 原生运行 q0 VTK 审查图 | accepted_b50 | Ch3 |
| asset_b50_adapter_iso_01.png | B5_0_.../B50_BASE_REF_20260728T0029Z/reviews/..._iso_....png | 1800×1200 | B5.0 基座适配器参考等轴 | accepted_b50 | Ch3 |
| asset_b50_adapter_exploded_01.png | 同目录 ..._exploded_....png | 1800×1200 | B5.0 基座适配器爆炸图 | accepted_b50 | Ch3 |

## B5.1 候选接口件（candidate_b51 — 禁止当作已完成设计）

| 文件 | 来源 | 尺寸 | 内容 | 权威标记 | 建议章节 |
|---|---|---|---|---|---|
| asset_b51_adapter_candidate_01.png | B5_1_.../03_CAD/step/reviews/B51_BRIDGE_ADAPTER_iso_20260728T081947Z.png | — | B5.1 桥接适配器候选 STEP 评审图 | candidate_b51 | Ch6 |
| asset_b51_g07_saddle_candidate_01.png | 同目录 B51_G07_MAIN_SADDLE_iso_...81947Z.png | — | G07 主鞍座候选 | candidate_b51 | Ch6 |
| asset_b51_g08_saddle_candidate_01.png | 同目录 B51_G08_GRIP_SADDLE_iso_...81947Z.png | — | G08 末端鞍座候选 | candidate_b51 | Ch6 |
| asset_b51r1_g07_witness_01.png | B5_1R1_.../01_MEASUREMENT/SHOE_WITNESS_SNAPSHOTS/B51R1_G07_SHOE_NY_....png | — | B5.1R1 G07 鞋面测量见证（源绑定） | witness_b51r1 | Ch6 |
| asset_b51r1_g08_witness_01.png | 同目录 B51R1_G08_SHOE_NY_....png | — | B5.1R1 G08 鞋面测量见证 | witness_b51r1 | Ch6 |

## 仿真与证据（sim_result / evidence / drawing）

| 文件 | 来源 | 尺寸 | 内容 | 权威标记 | 建议章节 |
|---|---|---|---|---|---|
| asset_sim05_attitude_01.png | 30_simulation/sim_05_free_floating_arm/results/sim_05_base_attitude.png | — | sim_05 臂致基座姿态扰动 19.20° | sim_result | Ch1 / Ch4 |
| asset_sim06_ratemap_01.png | sim_06_capture_impulse/results/post_capture_rate_map.png | — | sim_06 捕获后角速度图（3.06°/s） | sim_result | Ch1 |
| asset_sim08_wheels_01.png | sim_08_detumble_actuator_budget/results/budget_H_vs_wheels.png | — | sim_08 消旋角动量 vs 轮组容量（12×） | sim_result | Ch1 |
| asset_ctrl02_overview_01.png | control_02_base_attitude/results/control_02_overview.png | — | CTRL-02 姿态分账（PASS_WITH_PROVISIONAL_SCOPE） | sim_result | Ch1 |
| sim10_feasibility_map.png | sim_10_mission_feasibility/results/sim_10_F1_feasibility_map.png | 2232×718 | sim_10 任务可行域地图（刚体假设，FLEX=UNKNOWN） | sim_result | Ch1 / Ch4 |
| sim11_coupled_scene_A1.png | sim_11_coupled_dynamics/results/sim_11_scene_A1.png | 1170×1300 | sim_11 场景 A1 臂展开（PROVISIONAL 参数） | sim_result | Ch4 |
| asset_evidence_assembly_01.png | 40_evidence/.../fig_v01_system_assembly_isometric.png | — | 系统装配等轴证据可视化 | evidence | Ch2 |
| asset_evidence_gatebreak_01.png | 40_evidence/.../fig_v07_gate_reason_breakdown.png | — | Gate 原因分解证据图 | evidence | Ch5 |
| asset_evidence_statusmatrix_01.png | 40_evidence/.../fig_v08_candidate_status_matrix.png | — | 候选状态矩阵证据图 | evidence | Ch5 |
| mount_and_frames_evidence.png | 40_evidence/.../fig_v04_mount_and_frames.png | 2125×1360 | 安装与坐标系证据可视化 | evidence | Ch3 |
| asset_drawing_stowed_01.png | 10_research/mechanical_design_progress_gallery_20260729/assets/drawing_stowed_page1.png | — | STOW 工程图样第一页 | drawing | Ch2 |

## MISSING（仓库中不存在，书籍对应位置用工程示意图并标 CONCEPTUAL ONLY）

- H10 接口碰撞/干涉截图（全仓搜索 collision/interfere/H10 无图片）→ Ch6 问题1 用示意+台账表
- URDF 专用可视化（rviz/meshcat 命名图无；B5.0 q0 VTK 审查图 asset_b601_q0_01 可充任）→ Ch3/Ch4
- SolidWorks 原生渲染（仓库视图为 matplotlib/VTK 派生）→ 全书不使用"SolidWorks render"措辞
- B601 连续运动动画帧（仅有 mp4：40_evidence/.../anim_v01–v04、competition demo；PDF 不嵌入视频）→ 不引用
