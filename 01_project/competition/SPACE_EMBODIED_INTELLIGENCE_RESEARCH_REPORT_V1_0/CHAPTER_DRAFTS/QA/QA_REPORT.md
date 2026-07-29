# 第5–6章 PDF 质量检查

## 最终产物

- 文件：`PDF/Space_Embodied_Intelligence_Ch5_Ch6_Draft_V1_1.pdf`
- SHA-256：`30A00A71C37FD6629DEB49F7BA45FBBADC83569A4B85F6CF5586B8F66E35F788`
- 页数：13
- 页面：A4，595.28 × 841.89 pt
- 文件大小：461,556 bytes
- PDF 版本：1.7
- 生成方式：XeLaTeX / xdvipdfmx；未使用 LibreOffice

## 编译检查

| 检查项 | 结果 |
|---|---:|
| 编译退出状态 | PASS |
| LaTeX errors | 0 |
| Undefined control sequence | 0 |
| Overfull hbox | 0 |
| Undefined references | 0 |
| 未解析 LastPage | 0 |
| Underfull hbox | 35 |

Underfull 提示来自长状态标识、状态机字符串、窄列证据路径和表格列的松散换行，不产生裁切或内容丢失。

## 字体检查

- 字体记录：12
- 未嵌入字体：0
- 中文正文：Microsoft YaHei
- 等宽状态/路径：Consolas
- 数学字体：Computer Modern 系列

所有字体均为 embedded + subset + Unicode 映射。

## 文本抽取与关键状态

`pdftotext -layout` 成功生成 `QA/extracted_text.txt`。关键字符串计数：

| 字符串 | 次数 |
|---|---:|
| `WAVE1_REPEAT` | 2 |
| `ASM00_AG0_BLOCKED_BY_INTERFACE` | 3 |
| `B51_REVISE_INTERFACE_COLLISION` | 1 |
| `OPEN_0_OF_28` | 1 |
| `UNSOURCED_BLOCKED` | 1 |
| `UNKNOWN` | 8 |
| `NOT_RUN_UNAUTHORIZED` | 1 |
| `2.1436` | 1 |
| `5.637349` | 1 |
| `9002` | 1 |
| `2,699` | 2 |
| `1,553` | 2 |

## 视觉检查

- 已将全部 13 页渲染为 PNG 并检查 `QA/contact_sheet.png`。
- 封面标题、副标题和状态卡对比度正常。
- 第4–6页三张 TikZ 路线图无裁切、无越界，箭头与退出路径清晰。
- 第7页新增 B601/12U 声明边界完整可读。
- 公式、正文、表格、页眉页脚和目录均未发现重叠。
- 第13页双栏证据索引完整，E40 已在右栏起始，未跨栏断裂。

## QA 裁决

`PASS_FOR_RESEARCH_DRAFT_HANDOFF`

该裁决仅表示文档生成和版面检查通过，不改变任何工程、仿真、安全或授权 Gate。
