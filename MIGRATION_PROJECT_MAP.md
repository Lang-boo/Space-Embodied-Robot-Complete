# 迁移路径映射 — MIGRATION_PROJECT_MAP

> 本文件由 2026-07-30 GitHub 迁移生成,说明本地原始路径与 Git 仓库路径的对应关系。
> 注意区分项目原有的 `PROJECT_MAP.md`(目录所有权导航,内容未动)。

## 原则:结构原样保留

**原始路径 = Git 路径**。仓库内目录树与本地工程 `F:\China Graduate Future Flight Vehicle Innovation Competition\` 完全一致,未做任何重组:

| 本地原始路径 | Git 仓库路径 | 说明 |
|---|---|---|
| `<工程根>/01_project/...` | `01_project/...` | 一致 |
| `<工程根>/10_research/...` | `10_research/...` | 一致 |
| `<工程根>/20_engineering/...` | `20_engineering/...` | 一致(CAD 大文件经 LFS) |
| `<工程根>/30_simulation/...` | `30_simulation/...` | 一致 |
| `<工程根>/40_evidence/...` | `40_evidence/...` | 一致 |
| `<工程根>/50_literature/...` | `50_literature/...` | 一致(含 PDF,force-add) |
| `<工程根>/70_tools/...` | `70_tools/...` | 一致 |
| `<工程根>/80_third_party/...` | `80_third_party/...` | 一致(见下方例外) |
| `<工程根>/PROJECT_ONBOARDING_PACKAGE/` | 同名 | 一致 |
| `<工程根>/PROJECT_ONBOARDING_VISUAL_PACKAGE/` | 同名 | 一致 |
| `<工程根>/B51R1_PHASE1_START_PACKAGE/` | 同名 | 一致 |
| `<工程根>/CLAUDE.md`、`PROJECT_MAP.md`、`.gitignore` | 同名 | 一致 |

## 迁移期例外(有意为之,已记录)

1. **嵌套 `.git` 未包含**:`80_third_party/` 下第三方仓库(oresat/chrono/basilisk/SPOT/EXUDYN 等)与工程根旧 `.git` 的历史未进入本仓库;其内容以纯文件形式保留。完整历史:上游原仓库 + 本地 `SOURCE_COPY` 镜像 + 本地原工程。
2. **force-add 覆盖 `.gitignore`**:原 `.gitignore` 排除 `50_literature/pdf/`、`80_third_party/vendor/`、`*.pdf`、`__pycache__/` 等;为全量镜像,提交统一用 `git add -f` 覆盖。原文件内容未改。
3. **`.gitattributes` 合并**:保留原 e15 证据字节级 eol 合同(前 23 行),其后追加 Git LFS 规则。
4. **新增文件(仅 4 个,均为迁移元信息)**:`README.md`、`MIGRATION_PROJECT_MAP.md`(本文件)、`CAD_INDEX.md`、`TEAM_COLLABORATION_GUIDE.md`、`CROSS_PLATFORM_SETUP.md` —— 不覆盖任何原文件。

## 镜像关系

```
本地原工程(只读源, 未动)
   └─ SOURCE_COPY/        全量镜像(含所有 .git 历史, 23742+6017 文件, 9.6 GB)
   └─ GIT_REPOSITORY/     本仓库工作树(剔除嵌套 .git, 23742 文件)
         └─ GitHub Private: Space-Embodied-Robot-Complete (推送后)
```
