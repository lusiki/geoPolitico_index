# Global Shocks and Geopolitical News in Croatia

**Šikić Luka and Kunić Tamara**

Working paper, 14 December 2026

[PDF](working-paper.pdf) · [Word](working-paper.docx) · [LaTeX](working-paper.tex) · [References](references.bib) · [Replication guide](../REPLICATION.md) · [Companion study](sanctions-trade.pdf)

The main paper compares Croatian security and economic coverage with global GPR. Section 4 moves from individual monthly reversals to a decomposition of residual variation. Appendix A connects the sanctions and trade study to the same outlet panel. Appendix B checks the change in survey collection and compares threats with acts.

## Compile the paper alone

Start in this directory. The checked-in source includes the bibliography output, nine generated tables and four vector figures. With a standard TeX Live installation, run pdfLaTeX until the cross-references settle. No data downloads, Python or R are needed to compile these files.

```sh
pdflatex -halt-on-error working-paper.tex
pdflatex -halt-on-error working-paper.tex
pdflatex -halt-on-error working-paper.tex
```

If you edit [the bibliography](references.bib), run `bibtex working-paper` after the first pass, then rerun pdfLaTeX until the log has no unresolved citations or references. The source uses the standard article class, New TX text and maths, natbib with apalike, booktabs, microtype and hyperref. The PDF contains no preprint identifier or submission claim.

## Rebuild from the aggregate data

Run from the **repository root** with Python 3.11 or newer. Add `pdflatex` and `bibtex` to PATH. Pandoc 3 and python-docx are needed only for `--word`. The full build was tested with TeX Live 2025 and Pandoc 3.8.3.

```sh
python -m pip install -r requirements.txt matplotlib python-docx
python code/replicate.py
python code/build_site.py
python code/verify.py
python paper/build_paper.py --word --source-zip paper-source.zip
```

Omit `--word` for the PDF and sources alone. Omit `--source-zip paper-source.zip` to skip packaging. The ZIP contains the top-level TeX file, BibTeX database and compiled bibliography, plus only the required `tables/` and `figures/` files. Extract it into an empty folder to test the first set of commands. The [arXiv TeX guidance](https://info.arxiv.org/help/submit_tex.html) explains why compiled manuscript PDFs and build logs are absent.

## Editing and verification

- Edit [working-paper.tex](working-paper.tex) and [references.bib](references.bib). The print and editable editions use the same text and exhibit numbers. Word equations and tables are editable. Cross-references in Word are resolved at export, so renumbering belongs in LaTeX.
- [tables.py](tables.py) and [figures.py](figures.py) regenerate the exhibits from public results. Manual edits to generated files will be overwritten. The [exhibit guide](../REPLICATION.md) lists the sources behind each table and figure.
- [build_paper.py](build_paper.py) runs BibTeX and pdfLaTeX in a temporary directory, checks the final log and calls [word.py](word.py) for the optional Word edition. The converter follows this paper's heading, table and caption conventions. Check both renderings after structural edits.
- The discussion and abstract refer to the current data vintage. Updating the data requires checking the prose and the frozen-result tests. The [source audit](../SOURCES.md) records the effects of later benchmark revisions.
- The earlier working paper and its original Word generator remain available at [v0.1.0](https://github.com/lusiki/geoPolitico_index/tree/v0.1.0/paper). The companion paper is preserved as released.
