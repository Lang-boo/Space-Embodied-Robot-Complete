# XeLaTeX source

Primary source:

- `Space_Embodied_Robot_Onboarding_Book_V1.tex`

Compile from the `LATEX` directory:

```powershell
python "C:\Users\stude\.codex\plugins\cache\openai-bundled\latex\0.2.4\scripts\compile_latex.py" `
  ".\Space_Embodied_Robot_Onboarding_Book_V1.tex" `
  --compiler texlive `
  --engine xelatex `
  --output-directory ".\build" `
  --json
```

The report uses Microsoft YaHei for Chinese and Latin body text. Figures are read
from `../FIGURES/` and `../ASSETS/`. Body text, tables, rules, headings, and page
furniture are native vector content in the generated PDF.
