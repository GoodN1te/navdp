# IROS-style paper draft

This folder contains an IROS/IEEE conference style LaTeX draft for the current
NavDP safety-enhancement idea.

Files:

- `main.tex`: paper draft in IEEE conference style.
- `references.bib`: initial bibliography.
- `figures/README.md`: placeholder for future figures.

Build command:

```bash
cd /home/zxs/hy/NavDP/paper
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

Current paper story:

- Base model: NavDP.
- V1: depth-aware candidate trajectory reranking.
- V1-E-Control: V1 plus raw-depth emergency recovery.
- Main result on cluttered-hard point-goal navigation:
  - NavDP: 171/199 success, SR 85.93%, SPL 83.65%.
  - V1: 178/199 success, SR 89.45%, SPL 87.04%.
  - V1-E-Control: 193/199 success, SR 96.98%, SPL 94.53%.
- Review baseline result:
  - Min-Depth is worse than NavDP.
  - DWA-style roughly ties NavDP/V1.
  - CBF-style is the strongest non-emergency baseline, but remains below
    V1-E-Control.

Important caveats:

- This is an IROS-style draft, not a guarantee that it already satisfies the
  official template for a specific IROS year.
- Before submission, replace the template with the official IROS LaTeX package.
- Some bibliography entries are placeholders and should be checked carefully.
- The current experiments are still limited to cluttered-hard point-goal
  navigation. Stronger submission needs more datasets, collision metrics, and
  ideally real-robot or cross-scene validation.
