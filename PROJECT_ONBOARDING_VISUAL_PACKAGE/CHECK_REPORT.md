# CHECK_REPORT — PROJECT_ONBOARDING_VISUAL_PACKAGE_V1.0

生成时间: 2026-07-29T22:54:55  
检查项: 43 · PASS: 43 · FAIL: 0

| # | 检查项 | 结果 | 细节 |
|---|---|---|---|
| 1 | PDF 可打开 (PyMuPDF) | PASS | 35 页, 6834670 bytes |
| 2 | PDF 页数 >= 30 | PASS | 35 页 |
| 3 | PDF 无缺失图片占位 | PASS |  |
| 4 | PDF 章节存在: Space Embodied Robot | PASS |  |
| 5 | PDF 章节存在: Chapter 1 | PASS |  |
| 6 | PDF 章节存在: Chapter 2 | PASS |  |
| 7 | PDF 章节存在: Chapter 3 | PASS |  |
| 8 | PDF 章节存在: Chapter 4 | PASS |  |
| 9 | PDF 章节存在: Chapter 5 | PASS |  |
| 10 | PDF 章节存在: Chapter 6 | PASS |  |
| 11 | PDF 章节存在: Chapter 7 | PASS |  |
| 12 | PDF 章节存在: Chapter 8 | PASS |  |
| 13 | PDF 章节存在: Chapter 9 | PASS |  |
| 14 | PDF 章节存在: Chapter 10 | PASS |  |
| 15 | PDF 含目录页 | PASS |  |
| 16 | PDF 含 B51_REVISE_INTERFACE_COLLISION | PASS |  |
| 17 | PDF 明确下一阶段 B5.2 | PASS |  |
| 18 | PDF 含 URDF 质量 4.6955559493429862 | PASS |  |
| 19 | PDF 含页码 | PASS |  |
| 20 | PDF 中 G0 裁决逐字一致 (PASS) | PASS | source: B51_GATE.json gates.G0.status |
| 21 | PDF 中 G1 裁决逐字一致 (HOLD_HUMAN_DECISION_REQUIRED) | PASS | source: B51_GATE.json gates.G1.status |
| 22 | PDF 中 G2 裁决逐字一致 (FAIL_GEOMETRY_REDESIGN_REQUIRED) | PASS | source: B51_GATE.json gates.G2.status |
| 23 | PDF 中 G3 裁决逐字一致 (HOLD_NO_ACCEPTED_6R_RUN_2P_AND_NATIVE_LI...) | PASS | source: B51_GATE.json gates.G3.status |
| 24 | PDF 中 G4 裁决逐字一致 (HOLD_PHYSICAL_RESTRAINT_AND_RELEASE_INTE...) | PASS | source: B51_GATE.json gates.G4.status |
| 25 | PDF 中 G5 裁决逐字一致 (HOLD_NOT_RUN) | PASS | source: B51_GATE.json gates.G5.status |
| 26 | PDF 中 G6 裁决逐字一致 (HOLD_NOT_RUN) | PASS | source: B51_GATE.json gates.G6.status |
| 27 | PDF 中 G7 裁决逐字一致 (HOLD_PARTIAL_DIGITAL_THREAD) | PASS | source: B51_GATE.json gates.G7.status |
| 28 | DOCX 可打开 (python-docx) | PASS | 164 段, 12 表, 35 图 |
| 29 | DOCX 含全部章节 | PASS |  |
| 30 | DOCX 含 B51_REVISE_INTERFACE_COLLISION | PASS |  |
| 31 | DOCX 含 B5.2 与 URDF 质量 | PASS |  |
| 32 | 主文档 md 存在 | PASS | 35 个图片引用 |
| 33 | md 图片引用全部存在 | PASS | 35/35 |
| 34 | FIGURES 本书 8 张工程图齐全 | PASS | 共 19 张(含 agent-12 遗留 11 张: 未纳入本书引用, 仅存档) |
| 35 | ASSETS 真实图片 >= 30 | PASS | 34 张 |
| 36 | 数字溯源: URDF 质量 4.6955559493429862 | PASS | truth=B51_CURRENT_STATUS.md 含=True; 书内含=True |
| 37 | 数字溯源: 28 项 H10 / 8 项不可接受 | PASS | truth=B51_CURRENT_STATUS.md (28 H10 rows / 8 UNACCEPTABLE_COLLISION) 含=True; 书内含=True |
| 38 | 数字溯源: sim_05 19.20° | PASS | truth=CLAUDE.md 含=True; 书内含=True |
| 39 | 数字溯源: sim_06 3.06°/s | PASS | truth=CLAUDE.md 含=True; 书内含=True |
| 40 | 数字溯源: sim_08 |H_c|=3.65 N·m·s = 12× | PASS | truth=CLAUDE.md 含=True; 书内含=True |
| 41 | 数字溯源: sim_07 ≈92× | PASS | truth=CLAUDE.md 含=True; 书内含=True |
| 42 | 数字溯源: SAFE-00 47/47 | PASS | truth=CLAUDE.md 含=True; 书内含=True |
| 43 | 无越权声明扫描 | PASS | 未发现 candidate→completed / sim→flight 表述 |

## 交付物清单

- `PDF\Space_Embodied_Robot_Onboarding_Book_V1.pdf` (6834670 bytes)
- `EDITABLE\Space_Embodied_Robot_Onboarding_Book_V1.docx` (6818855 bytes)
- `EDITABLE\Space_Embodied_Robot_Onboarding_Book_V1.md` (15583 bytes)
- `FIGURES/` (19 张) · `ASSETS/` (34 张 + manifest) · `SOURCE/` (make_figures.py / build_pdf.py / build_docx.py / check_package.py / generation_log.md)

## 声明

- PDF/DOCX 经程序 API 打开校验; 未在 Word/Acrobat GUI 中人工打开。
- 全部状态词与数字经 B51_GATE.json / CLAUDE.md / B51_CURRENT_STATUS.md 逐字交叉。
- 本书为导航层: 与 Gate JSON 冲突时以 Gate JSON 为准。

## 并存文件声明(重要)

本目录在生成期间被另一并行写入者(疑为另一会话/代理)写入了第二套产物, 均未纳入本报告校验范围、也未被本书引用, 仅原样保留:

- `PDF/Space_Embodied_Robot_Onboarding_Book_V1_XeLaTeX.pdf`(26 页, 20:37)与 `PDF/Space_Embodied_Robot_Onboarding_Book_V1_ReportLab_Archive.pdf`(26 页, 20:07)—— 本报告未验证其内容与真实性; **权威 PDF 为 `PDF/Space_Embodied_Robot_Onboarding_Book_V1.pdf`(35 页, 43/43 项检查 PASS)**。
- `SOURCE/generate_book.py`(86 KB)、`generate_figures.py`、`libreoffice_smoke.py`、`render_docx_libreoffice.py`、`validate_and_render.py`、`SOURCE_REGISTER.md` —— 并行写入者的脚本; 本书实际构建脚本为 `make_figures.py` / `build_pdf.py` / `build_docx.py` / `check_package.py`。
- `FIGURES/Figure_01..10_*.png` 与 `Cover_Hero.png`(11 张, 19:43, 子代理 agent-12 配额中断前的产出)—— 抽查 Cover_Hero 与 Figure_05_Gate_Status: 内容真实、状态词与 B51_GATE.json 一致(Figure_05 的 G7 行有一处字形缺块 "CAD□URDF"); 均未纳入本书引用, 仅作存档。
- `ASSETS/ASSET_MANIFEST.csv`(agent-11 遗留, 含首批 10 张图的 sha256)—— 有效, 已并入 ASSETS_MANIFEST.md 引用。
