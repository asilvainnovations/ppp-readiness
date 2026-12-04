# PPP-Research-01 — study documents

| Edition | PDF | DOCX | Markdown |
|---|---|---|---|
| Semi-final (as submitted, 130 pp.) | [original](PPP-Research-01-Semi-Final.pdf) | [rebuilt](PPP-Research-01-Semi-Final.docx) | [text](PPP-Research-01-Semi-Final.md) |
| Remediated (December 2026) | [PDF](PPP-Research-01-Remediated.pdf) | [DOCX](PPP-Research-01-Remediated.docx) | [text](PPP-Research-01-Remediated.md) |

**Provenance.** The semi-final PDF is the authoritative original and is never regenerated. Every other file is produced by `tools/study/build_study.py`:

1. `extract_md.py` reads the PDF with PyMuPDF and writes Markdown plus `figures/`. Font size and colour changes (the 11 pt Chapters 9–10, the red Chapter 11), centred lines, table column widths and alignment, and first-line indents are kept as HTML comments, which GitHub does not display.
2. `fixups.py` merges tables split by page breaks and repairs a few borderless tables.
3. `remediate.py` applies the remediation. Each edit asserts its anchor, so if the source text changes the build stops instead of skipping an edit.
4. `build_docx.py` writes both DOCX files in the house layout: A4, 1-inch margins (justified text ends at 526.4 pt, as in the original), Times New Roman 12/11 pt, 1.5 line spacing, the blue and red page-number tab, and the BARMM/MTIT and Choose Bangsamoro footer with the blue bar. The footer logos are taken from the original PDF.
5. LibreOffice converts the remediated DOCX to PDF.

**Fonts.** The DOCX files specify Times New Roman and Arial. The remediated PDF was rendered on Linux with Liberation Serif and Sans, which have the same metrics, so line breaks match. Re-export from Word for the exact typefaces.

**What remediation changes.** No new survey, focus group discussion, field validation or follow-up study was conducted. See the *Errata and Geographic Note* at the front of the remediated edition, and the Study Documents page of the dashboard.
