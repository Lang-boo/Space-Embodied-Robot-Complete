# QA Report

**Artifact:** `PDF/Space_Embodied_Intelligence_Research_Framework_V1_0.pdf`  
**Generated:** 2026-07-29  
**Compiler:** XeLaTeX, TeX Live 2026  
**Pages:** 29  
**Page size:** A4 landscape, 841.89 × 595.28 pt  
**File size:** 566,231 bytes  
**SHA-256:** `B053382E4E3708FFA3CA7F1D3FD5B5915EE8AA8F3E3CE0A781116333FFCEA4DE`

## Compile QA

- LaTeX errors: 0
- Overfull boxes: 0
- Undefined references: 0
- Underfull boxes: 1
- Final page reference: resolved (`29/29`)
- Fonts: all listed fonts embedded and subset
- PDF encryption/JavaScript: none

The one underfull warning is caused by a long English skill-name sequence in a narrow Chinese content box. It does not clip or overlap text.

## Text QA

Text extraction succeeded (`QA/extracted_text.txt`, 66,285 bytes).

Verified key control terms:

- `B51_REVISE_INTERFACE_COLLISION`
- `WAVE1_REPEAT`
- `ASM00_AG0_BLOCKED_BY_INTERFACE`
- `UNKNOWN→ALLOW=0`
- `20,000`
- `Physics Tool`

## Visual QA

- All 29 pages rendered successfully to PNG.
- Full contact sheet inspected: `QA/all_pages_contact_sheet.png`.
- Detailed sample inspected: cover, system architecture, simulation evidence, mechanical Gate, AI/Demo status and evidence index.
- No blank pages, clipped content, missing glyphs or visible overlaps found.
- Architecture, dual-task and digital-thread diagrams are native TikZ vector graphics.

## Evidence QA

The report preserves these controlling limits:

- B5.1 remains `B51_REVISE_INTERFACE_COLLISION`.
- H10 remains `0/28` closed.
- T005 remains `NOT_READY_NOT_RUN`.
- Wave1 remains `WAVE1_REPEAT`.
- SAFE-00 PASS is limited to the frozen offline contract and does not authorize a next stage.
- VLA, Physics Tool service, real-time hardware grasping and on-orbit assembly remain planned, unimplemented or blocked.
- Digital-model mass is not presented as physical weighing or additive physical BOM mass.

## Compile note

The ordinary XeTeX startup initially hit the current Windows paging/commit limit while requesting a 40 MB memory block. Successful compilation used:

```text
xelatex -cnf-line=main_memory=2000000 ...
```

This is a runtime resource workaround, not a change to the report content. LibreOffice was not used.

