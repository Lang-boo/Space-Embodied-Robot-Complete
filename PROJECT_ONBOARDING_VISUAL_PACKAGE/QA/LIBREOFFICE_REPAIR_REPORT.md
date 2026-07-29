# LibreOffice repair report

- checked_at: `2026-07-29 20:40:37 +08:00`
- installed_version: `26.2.2.2`
- executable: `C:\Program Files\LibreOffice\program\soffice.com`
- final_status: `PASS`

## Symptom

Earlier headless conversion attempts returned:

```text
libpng error: Write Error
```

The same symptom appeared for text-only, PNG-containing and full DOCX inputs
when the LibreOffice user profile URI was empty or malformed.

## Root cause

The failure was not caused by a missing LibreOffice installation or a damaged
embedded PNG. The `-env:UserInstallation` argument did not contain a valid
Windows file URI.

## Applied fix

`SOURCE/render_docx_libreoffice.py` now:

1. locates the installed `soffice.com`/`soffice.exe`;
2. creates a unique writable profile directory;
3. converts that path with `Path.as_uri()` to a valid
   `file:///C:/...` URI;
4. runs Writer headlessly with the isolated profile;
5. verifies the expected output PDF before copying it into QA.

## Verification matrix

| Input | Result |
|---|---|
| `smoke_text_only.docx` | PASS |
| `smoke_with_png.docx` | PASS |
| `Space_Embodied_Robot_Onboarding_Book_V1.docx` | PASS |

The full document produced 27 A4-landscape pages with no blank text page.
Required status strings and chapters 01–10 were all detected, and every page
was visually reviewed through five contact sheets.

LibreOffice `26.2.4.2` was visible as an optional Winget update during the
check. It was not required for the repair and was not installed.
