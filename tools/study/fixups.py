"""Post-process the extracted Markdown: merge page-split tables, repair
borderless tables and a few layout artefacts the extractor cannot infer."""
import re
import sys

P = sys.argv[1]
s = open(P, encoding="utf-8").read()

# italic runs split across lines: "*a* *b*" -> "*a b*"
s = re.sub(r"(?<![*\w])\*([^*\n]+?)\* \*([^*\n]+?)\*(?!\*)", r"*\1 \2*", s)
for _ in range(3):
    s = re.sub(r"(?<![*\w])\*([^*\n]+?)\* \*([^*\n]+?)\*(?!\*)", r"*\1 \2*", s)

# merge tables split by a page break (same column count, only blanks/style comments between)
s = re.sub(r"(?m)^# (CHAPTER \d+)\n\n### ([A-Z][A-Z ,&–-]+)$", r"# \1: \2", s)
blocks = s.split("\n\n")
out = []
istable = lambda x: x.startswith("|") or (x.startswith("<!-- table") and "\n|" in x)
for b in blocks:
    if istable(b) and out:
        j = len(out) - 1
        while j >= 0 and out[j].startswith("<!-- style"):
            j -= 1
        prev = out[j] if j >= 0 else ""
        if istable(prev):
            first = lambda x: [r for r in x.split("\n") if r.startswith("|")][0]
            pc = first(prev).count(" | ")
            bc = first(b).count(" | ")
            if pc == bc:
                rows = [r for r in b.split("\n") if r.startswith("|") and not re.match(r"^\|(:?---:?\|)+$", r)]
                out[j] = prev + "\n" + "\n".join(rows)
                del out[j + 1:]
                continue
    out.append(b)
s = "\n\n".join(out)

# borderless/undetected header rows
s = s.replace("### Indicator Baseline Target Direction\n\n", "")
s = re.sub(r"(<!-- table widths=[\d,]+ -->\n)\| Project concepts documented \| To be established \| Increasing \|\n(\|[:\-|]+)",
           r"\1| Indicator | Baseline | Target Direction |\n\2\n| Project concepts documented | To be established | Increasing |", s)
s = re.sub(r"### Data Quality Dimension Potential Issue Control Measure\n\n<!-- noindent -->Completeness Blank responses Explicit missing-data coding\n\n<!-- noindent -->Accuracy Count/percentage mismatch Recalculation against source\n\n(<!-- style[^\n]*-->\n\n)?(<!-- table[^\n]*-->\n)?\| Consistency \| Conflicting responses \| Logical validation \|\n(\|[:\-|]+)",
           lambda m: (m.group(1) or "") + (m.group(2) or "") + "| Data Quality Dimension | Potential Issue | Control Measure |\n" + m.group(3) + "\n| Completeness | Blank responses | Explicit missing-data coding |\n| Accuracy | Count/percentage mismatch | Recalculation against source |\n| Consistency | Conflicting responses | Logical validation |", s)
s = s.replace("### Number of LGU personnel trained", "<p align=\"center\"><strong>Number of LGU personnel trained</strong></p>")

# heading whose chapter digit lost its bold run in the PDF
s = re.sub(r"(?m)^(?:<!-- noindent -->)?(\d+)\*\*\.(\d+) ([^*\n]+)\*\*$", r"## \1.\2 \3", s)

# centred flow-chart labels between arrows
s = re.sub(r'(<p align="center">↓</p>\n\n)### ([^\n]+)(\n\n<p align="center">↓</p>)', r'\1<p align="center"><strong>\2</strong></p>\3', s)

# the mean formula (an embedded equation image) gets alt text so the .md stays readable
s = s.replace('![Figure](figures/p027-1.png', '![Mean readiness score: sum of valid scores divided by number of valid responses](figures/p027-1.png')
s = s.replace('![Figure](figures/p027-2.png', '![Where x̄ is the mean, xᵢ a valid recorded score and n the number of valid responses](figures/p027-2.png')
open(P, "w", encoding="utf-8").write(s)
print("fixups applied")
