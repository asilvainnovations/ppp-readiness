"""Regenerate the study documents in docs/study from the semi-final PDF.

    pip install pymupdf python-docx pillow
    python tools/study/build_study.py            # needs LibreOffice (soffice) on PATH for the PDF

Steps
  1. extract_md.py  semi-final PDF  -> PPP-Research-01-Semi-Final.md (+ figures/)
  2. fixups.py      repairs page-split tables and layout artefacts
  3. remediate.py   applies the remediation (Parts A–D)  -> PPP-Research-01-Remediated.md
  4. build_docx.py  both Markdown files -> DOCX in the MTIT-BOI house layout
  5. soffice        remediated DOCX -> PDF
The semi-final PDF is the authoritative original and is never regenerated.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DOCS = os.path.join(ROOT, "docs", "study")
SEMI = "PPP-Research-01-Semi-Final"
REM = "PPP-Research-01-Remediated"


def run(*args):
    print("+", " ".join(os.path.relpath(a, ROOT) if os.path.isabs(a) else a for a in args))
    subprocess.run([sys.executable, "-I", *args], check=True)


def main():
    pdf = os.path.join(DOCS, SEMI + ".pdf")
    semi_md, rem_md = os.path.join(DOCS, SEMI + ".md"), os.path.join(DOCS, REM + ".md")
    run(os.path.join(HERE, "extract_md.py"), pdf, semi_md)
    run(os.path.join(HERE, "fixups.py"), semi_md)
    run(os.path.join(HERE, "remediate.py"), semi_md, rem_md)
    for name in (SEMI, REM):
        run(os.path.join(HERE, "build_docx.py"), os.path.join(DOCS, name + ".md"), os.path.join(DOCS, name + ".docx"))
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        print("soffice not found: skipped the remediated PDF")
        return
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", tmp, os.path.join(DOCS, REM + ".docx")],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
        shutil.move(os.path.join(tmp, REM + ".pdf"), os.path.join(DOCS, REM + ".pdf"))
    print("done:", ", ".join(sorted(f for f in os.listdir(DOCS) if f.startswith("PPP-"))))


if __name__ == "__main__":
    main()
