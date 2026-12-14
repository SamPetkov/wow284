# Counterexamples, Spectral Obstructions, and Deletion Stability for WOW-284

This [45-page manuscript](main.pdf) is the repository revision of 14 December 2026. See the [arXiv record](https://arxiv.org/abs/2607.27452) for the posted versions.

## Results and verification

Every strict counterexample to WOW-284 has at least 24 vertices. The paper constructs one on 38 vertices. Theorem 9.5 proves the lower bound without the orbit enumeration. The enumeration classifies induced counterexamples of the Hoffman–Singleton graph on 36 through 50 vertices. It does not determine the minimum order among all graphs.

The paper also gives a spectral criterion for regular graphs of diameter three and shows that deleting any five vertices of the Hoffman–Singleton graph preserves a counterexample. An explicit six-vertex deletion restores the conjectured inequality.

The [Lean development](../lean/) covers selected statements and finite certificates. The three [ancillary Lean files](anc/lean/) verify parts of the lower-bound argument. The full deduction of Theorem 9.5 from the graph hypotheses remains a written proof. The [ancillary scripts and data](anc/scripts/) check the order-50 profile calculations. Appendix J records the scope of the computations. The acknowledgements and disclosure appear on p. 21, followed by the references and then Appendices A–J.

## Build

Extract [wow284_arxiv_source.zip](wow284_arxiv_source.zip) into an empty directory. It contains [main.tex](main.tex), [main.bbl](main.bbl), [references.bib](references.bib), [petkov-preprint.sty](petkov-preprint.sty) and the seven ancillary files. Use a TeX distribution with pdfLaTeX, BibTeX and newtx fonts. Run the following in the extracted directory.

    pdflatex -halt-on-error main.tex
    bibtex main
    pdflatex -halt-on-error main.tex
    pdflatex -halt-on-error main.tex

The [abstract](arxiv-abstract.txt) and [comments](arxiv-comments.txt) are separate metadata. [MANIFEST.txt](MANIFEST.txt) and [SHA256SUMS](SHA256SUMS) record the current inventory and digests. The files at the root of the repository preserve the historical manuscript.
