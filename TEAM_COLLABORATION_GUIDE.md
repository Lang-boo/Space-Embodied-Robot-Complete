# TEAM_COLLABORATION_GUIDE — 团队协作指南

> 适用对象:新加入的机械/航天/机器人方向研究人员。
> 先读:`PROJECT_ONBOARDING_PACKAGE/NEW_MEMBER_BRIEFING.md`(15 分钟),再读本指南。

## 1. 新人 clone 方法

> **克隆后必做(Windows 真值复验场景)**:`git config core.autocrlf false` 与 `git config core.longpaths true`。
> 本仓所有受保护文件字节与本地真值一致;Windows 全局 autocrlf=true 会把 LF 文件转出 CRLF,导致哈希复验误判。
> 个别文件(如 `30_simulation/e15_ancf_certification/results/gate_summary.json`)依赖其自带 `.gitattributes` 的 `eol=crlf` 合同,完整克隆(含 .gitattributes)会自动还原正确字节。


```bash
# 1) 安装 Git 与 Git LFS(https://git-lfs.com)
git lfs install
# 2) 向仓库管理员申请 Private 仓库访问权限(必须保持 Private)
git clone <repo-url>
cd Space-Embodied-Robot-Complete
git lfs pull
# 3) 按角色装环境,见 CROSS_PLATFORM_SETUP.md
```

## 2. 目录说明(30 秒版)

- `20_engineering/` CAD 与参数卡(LFS 大文件在这) · `30_simulation/` 仿真胶囊(每个 sim_XX 自带 src/tests/results/gate JSON) · `10_research/` 研究与论文 · `40_evidence/` 图表视频证据 · `50_literature/` 文献 · `PROJECT_ONBOARDING_PACKAGE/` 入驻文档包 · `PROJECT_ONBOARDING_VISUAL_PACKAGE/` 入驻手册 PDF/DOCX

## 3. 分支策略

- `main`:受保护。只接受 Pull Request 合入;**禁止直接 push**。
- 工作分支命名:`role/<字母>-<简述>`,如 `role/a-adapter-redesign`、`role/c-sim11-panel-mass`。
- 每个 PR 必须:① 关联任务(Task 1–4 或角色待办);② 不触碰他人目录;③ 通过真值检查(见 §5)。

## 4. 提交规范

- 信息格式:`[域] 动作: 简述`,如 `[20_engineering] add: adapter A 权衡矩阵初值`。
- 大文件永远走 LFS(`.gitattributes` 已配);新增二进制类型先通知管理员补 LFS 规则再提交。
- 一次提交只做一件事;CAD 二进制与说明文档分开提交。

## 5. 真值红线(PR 会被拒的情况)

1. 修改 `accepted URDF` 或冻结 V2.2 CAD;2. 把 candidate 写成完成态;3. 手改 `results/*gate*.json` 等机器裁决;4. 删除 FAIL/HOLD 记录;5. 用视觉质量替代动力学质量;6. 未跑 Gate 就声称 PASS。
自检:`PROJECT_ONBOARDING_PACKAGE/PROJECT_TRUTH_INDEX.json` 可复算任一受保护文件哈希。

## 6. 角色入口

| 角色 | 负责 | 入口 |
|---|---|---|
| A 机械 | Adapter/Stow/B601 CAD | `20_engineering/cad/B5_1R1_..._rework_candidate/` |
| B 仿真 | URDF/Isaac/MuJoCo | `20_engineering/cad/spacecraft_layout/arm_b601_v1/`、`30_simulation/` |
| C 动力学 | sim_10/sim_12/SAFE-00 | `30_simulation/` 对应胶囊 |
| D 具身智能 | Vision/Dataset/Agent(全 PLANNED) | `10_research/vla/`、`space_embodied_robotics/` |

## 7. AI 协作(Kimi Code / Codex 等)

- AI 工具**只读仓库、提 PR**,不得直接操作本地主工程,不得绕过 PR 直推 main。
- 推荐链路:Local Master → Migration Copy → GitHub → AI 读取 → PR 修改 → 人工评审合入。
