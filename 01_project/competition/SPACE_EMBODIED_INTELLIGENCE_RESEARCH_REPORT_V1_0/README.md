# SPACE_EMBODIED_INTELLIGENCE_RESEARCH_REPORT_V1_0

本包把当前项目的机械 CAD、sim_05–sim_12、安全核、控制、抓点评价、具身智能规划和在轨建造扩展组织为一条证据门控的研究主线。

## 交付物

- `PDF/Space_Embodied_Intelligence_Research_Framework_V1_0.pdf`  
  XeLaTeX 生成的清晰版研究报告总体设计与现状盘点。

- `LATEX/Space_Embodied_Intelligence_Research_Framework_V1_0.tex`  
  可继续编辑和编译的 LaTeX 源稿。

- `EDITABLE/研究报告总体设计与现状盘点_V1.0.md`  
  完整研究报告大纲、技术路线、创新点和七天工作包。

- `EVIDENCE_MAP.md`  
  报告声明到项目权威文件、机器 Gate 和禁止升级边界的映射。

- `QA/`  
  编译、文本抽取、页数、视觉检查与文件哈希记录。

- `CHAPTER_DRAFTS/`  
  第5章“空间碎片清除任务”和第6章“在轨搭建服务扩展”的正式正文初稿、13 页 XeLaTeX PDF、三张矢量路线图及独立 QA 记录。

## 当前报告定位

`OUTLINE_AND_RESEARCH_ARCHITECTURE_READY_FOR_REVIEW`

本包不是整机验收、飞行资格或自主任务完成证明。当前控制性机械裁决仍是：

`B51_REVISE_INTERFACE_COLLISION`

仿真/控制集成主线仍保留：

`WAVE1_REPEAT`

具身智能、Physics Tool、实时硬件抓取和在轨建造仍是计划或受阻范围。

## 编译

在 `LATEX` 目录运行两次：

```text
xelatex -cnf-line=main_memory=2000000 -interaction=nonstopmode -halt-on-error -file-line-error Space_Embodied_Intelligence_Research_Framework_V1_0.tex
```

本机当时的 Windows 分页资源较紧，使用较小的 XeTeX `main_memory` 避免启动阶段分配失败；报告实际编译只出现 1 个无害的 underfull 提示，未出现错误、overfull 或未解析引用。此流程不依赖 LibreOffice。

PDF 随后复制到 `PDF` 目录。机器 Gate JSON 始终高于本报告中的摘要和图示。
