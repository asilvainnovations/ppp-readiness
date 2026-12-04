"""Convert the semi-final PPP-Research-01 PDF into structured Markdown.

Layout facts (measured from the PDF): A4, 1in margins, Times New Roman 12pt,
body line pitch ~20.7pt, list-item pitch ~16pt, header tab above y=60,
footer logos below y=785. Tables are detected with PyMuPDF find_tables().
Usage: python -I extract_md.py SRC.pdf OUT.md
"""
import os
import re
import sys

import pymupdf as fitz

SRC, OUT = sys.argv[1], sys.argv[2]
TOP, BOTTOM = 62, 782
HEAD_RE = re.compile(r"^(CHAPTER\s+\d+|\d+\.\d+[\d.]*\s|\d+\.\s+[A-Z][^.]{2,60}$|[A-Z]\.\s+\S)")
BULLETS = {"•", "", "", "▪", "", "o", "◦", "-", "–"}


def span_md(spans):
    """Join spans, wrapping bold/italic runs in Markdown markers."""
    out = []
    for s in spans:
        t = s["text"]
        if not t:
            continue
        f = s["font"]
        bold = "Bold" in f
        ital = "Italic" in f
        style = ("**" if bold else "") + ("*" if ital else "")
        out.append([style, t])
    merged = []
    for st, t in out:
        if merged and merged[-1][0] == st:
            merged[-1][1] += t
        elif merged and not t.strip():
            merged[-1][1] += t
        else:
            merged.append([st, t])
    res = ""
    for st, t in merged:
        if st and t.strip():
            lead = t[: len(t) - len(t.lstrip())]
            trail = t[len(t.rstrip()):]
            res += f"{lead}{st}{t.strip()}{st[::-1]}{trail}"
        else:
            res += t
    return res


def norm(t):
    t = t.replace(" ", " ")
    t = re.sub(r"[ \t]+", " ", t)
    return t.strip()


def col_layout(tb, page):
    """Column widths (pt) and alignment ('l'/'c') measured from the PDF table."""
    xs = sorted({round(c[0], 1) for c in tb.cells if c} | {round(c[2], 1) for c in tb.cells if c})
    bounds = [xs[0]]
    for x in xs[1:]:
        if x - bounds[-1] > 6:
            bounds.append(x)
    widths = [round(b - a) for a, b in zip(bounds, bounds[1:])]
    words = page.get_text("words")
    aligns = []
    for a, b in zip(bounds, bounds[1:]):
        votes = []
        for c in tb.cells:
            if not c or abs(c[0] - a) > 6 or abs(c[2] - b) > 6:
                continue
            ws = [w for w in words if w[0] >= c[0] - 1 and w[2] <= c[2] + 1 and w[1] >= c[1] - 1 and w[3] <= c[3] + 1]
            if not ws:
                continue
            left, right = min(w[0] for w in ws) - c[0], c[2] - max(w[2] for w in ws)
            votes.append("c" if abs(left - right) < 6 or (left > 8 and right > 8) else "l")
        aligns.append("c" if votes.count("c") >= votes.count("l") else "l")
    return widths, aligns


def table_md(tb, page=None):
    rows = tb.extract()
    rows = [[norm((c or "").replace("\n", " ")) for c in r] for r in rows]
    rows = [r for r in rows if any(r)]
    if not rows:
        return ""
    w = max(len(r) for r in rows)
    rows = [r + [""] * (w - len(r)) for r in rows]
    esc = lambda c: c.replace("|", "\\|")
    sep = "|" + "---|" * w
    pre = ""
    if page is not None:
        try:
            widths, aligns = col_layout(tb, page)
            if len(aligns) == w:
                sep = "|" + "".join(":---:|" if a == "c" else ":---|" for a in aligns)
                pre = "<!-- table widths=" + ",".join(str(x) for x in widths) + " -->\n"
        except Exception:
            pass
    lines = [pre + "| " + " | ".join(esc(c) for c in rows[0]) + " |", sep]
    lines += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows[1:]]
    return "\n".join(lines)


doc = fitz.open(SRC)
os.makedirs(os.path.join(os.path.dirname(OUT) or ".", "figures"), exist_ok=True)
imgn = {}
items = []  # (kind, payload, meta)
for pno, page in enumerate(doc):
    tabs = page.find_tables().tables
    tboxes = [fitz.Rect(t.bbox) for t in tabs]
    placed = set()
    lines = []
    for b in page.get_text("dict")["blocks"]:
        if b["type"] != 0:
            continue
        for l in b["lines"]:
            x0, y0, x1, y1 = l["bbox"]
            if y0 < TOP or y0 > BOTTOM:
                continue
            spans = [s for s in l["spans"]]
            txt = "".join(s["text"] for s in spans)
            if not txt.strip():
                continue
            r = fitz.Rect(l["bbox"])
            hit = None
            for i, tbx in enumerate(tboxes):
                if tbx.intersects(r) and (r & tbx).get_area() > 0.5 * r.get_area():
                    hit = i
            if hit is not None:
                lines.append((y0, x0, ("TABLE", hit)))
                continue
            lines.append((y0, x0, (x0, y0, x1, spans)))
    lines.sort(key=lambda z: (round(z[0]), z[1]))
    # merge lines on same baseline
    merged = []
    for y0, x0, payload in lines:
        if payload[0] == "TABLE":
            if payload[1] not in placed:
                placed.add(payload[1])
                merged.append(("TABLE", table_md(tabs[payload[1]], page), y0))
            continue
        if merged and merged[-1][0] == "L" and abs(merged[-1][1][1] - y0) < 2.5:
            px0, py0, px1, psp = merged[-1][1]
            merged[-1] = ("L", (min(px0, x0), py0, max(px1, payload[2]), sorted(psp + payload[3], key=lambda q: q["bbox"][0])), y0)
        else:
            merged.append(("L", payload, y0))
    for info in page.get_image_info(xrefs=True):
        bx = info["bbox"]
        if bx[1] > 780 or not info["xref"]:
            continue
        imgn[pno] = imgn.get(pno, 0) + 1
        n = imgn[pno]
        name = f"figures/p{pno + 1:03d}-{n}.png"
        pix = fitz.Pixmap(doc, info["xref"])
        if pix.n - pix.alpha >= 4:
            pix = fitz.Pixmap(fitz.csRGB, pix)
        pix.save(os.path.join(os.path.dirname(OUT) or ".", name))
        merged.append(("IMG", (name, round(bx[2] - bx[0]), bx[0]), bx[1]))
    merged.sort(key=lambda z: z[2])
    for kind, payload, y0 in merged:
        if kind == "IMG":
            items.append(("img", payload, dict(page=pno + 1, y=y0)))
            continue
        if kind == "TABLE":
            items.append(("table", payload, dict(page=pno + 1, y=y0)))
        else:
            x0, y0, x1, spans = payload
            items.append(("line", spans, dict(page=pno + 1, x0=x0, y=y0, x1=x1)))

# --------- build blocks ---------
blocks = []  # dict(type, text, ...)
prev = None
def sty(spans):
    import collections
    c = collections.Counter()
    for sp in spans:
        if sp["text"].strip() and "Symbol" not in sp["font"]:
            c[(round(sp["size"]), sp["color"])] += len(sp["text"])
    return c.most_common(1)[0][0] if c else (12, 0)


for kind, payload, m in items:
    if kind == "img":
        name, w, x0 = payload
        blocks.append(dict(type="img", text=f'![Figure]({name} "width={w}pt")', page=m["page"], style=None))
        prev = None
        continue
    if kind == "table":
        blocks.append(dict(type="table", text=payload, page=m["page"], style=None))
        prev = None
        continue
    spans = payload
    raw = norm("".join(s["text"] for s in spans))
    first = spans[0]["text"].strip()
    allbold = all("Bold" in s["font"] for s in spans if s["text"].strip())
    x0 = m["x0"]
    is_bullet = (first in BULLETS and len(spans) > 1 and ("Symbol" in spans[0]["font"] or first in ("•", "▪"))) or raw.startswith("▪ ")
    is_num = bool(re.match(r"^(\d{1,2}|[a-z]|[ivx]{1,4})[.)]\s", raw)) and not allbold and x0 > 80
    centered = x0 > 150 and (m["x1"] - x0) < 360 and allbold
    is_head = allbold and len(raw) < 140 and (HEAD_RE.match(raw) or centered or (len(raw) < 90 and not re.match(r"^\d+\s*=", raw) and not raw.endswith((".", ",", ";"))))
    gap = None if prev is None or prev["page"] != m["page"] else m["y"] - prev["y"]
    starts = is_bullet or is_num or is_head
    cont = False
    if prev is not None and not starts and prev["type"] in ("p", "li", "ol"):
        if gap is not None:
            cont = gap < 22.6 and not (x0 > 100 and prev["type"] == "p" and prev["x1"] < 470)
        else:  # page break
            ended = re.search(r"[.:;?!”\"]\*{0,2}$", prev["text"]) and not re.match(r"^[a-z(]", raw)
            cont = (x0 < 85 or prev["type"] in ("li", "ol")) and not ended
            if prev["type"] in ("li", "ol") and x0 < 85 and ended:
                cont = False
    if cont and allbold and prev["text"].startswith("**") and prev["text"].endswith("**") and gap is not None:
        cont = False
    if cont:
        nxt = span_md(spans).strip()
        prev["text"] += ("" if re.search(r"[A-Za-z]-$", prev["text"]) else " ") + nxt
        prev["y"], prev["page"], prev["x1"] = m["y"], m["page"], m["x1"]
        continue
    if is_head:
        b = dict(type="h", text=span_md(spans).replace("**", "").strip(), page=m["page"], y=m["y"], x1=m["x1"], centered=centered, style=sty(spans))
        blocks.append(b)
        prev = None
        continue
    if is_bullet:
        body = span_md(spans[1:]).strip() if first in BULLETS else span_md(spans).strip().lstrip("▪ ").strip()
        b = dict(type="li", style=sty(spans), text=body, level=2 if x0 > 120 else 1, page=m["page"], y=m["y"], x1=m["x1"])
    elif is_num:
        b = dict(type="ol", style=sty(spans), text=span_md(spans).strip(), page=m["page"], y=m["y"], x1=m["x1"])
    else:
        b = dict(type="p", style=sty(spans), center=(x0 > 150 and m["x1"] < 470 and abs((x0 + m["x1"]) / 2 - 297.6) < 25), text=span_md(spans).strip(), indent=x0 > 85, page=m["page"], y=m["y"], x1=m["x1"])
    blocks.append(b)
    prev = b

# merge consecutive heading fragments (multi-line headings)
out_blocks = []
for b in blocks:
    if b["type"] == "h" and out_blocks and out_blocks[-1]["type"] == "h" and out_blocks[-1]["page"] == b["page"] \
            and 0 < b["y"] - out_blocks[-1]["y"] < 22 and not HEAD_RE.match(b["text"]) and not b["text"].startswith("CHAPTER"):
        out_blocks[-1]["text"] += " " + b["text"]
        out_blocks[-1]["y"] = b["y"]
        continue
    out_blocks.append(b)

md = []
i = 0
cur_style = (12, 0)
while i < len(out_blocks):
    b = out_blocks[i]
    st = b.get("style")
    if st and st != cur_style:
        md.append(f"<!-- style size={st[0]} color={st[1]:06x} -->")
        cur_style = st
    t = re.sub(r"\s+", " ", b["text"]).strip()
    t = t.replace("** **", " ").replace("****", "")
    if b["type"] == "h":
        if t.upper().startswith("CHAPTER"):
            title = ""
            if i + 1 < len(out_blocks) and out_blocks[i + 1]["type"] == "h" and out_blocks[i + 1].get("centered"):
                title = re.sub(r"\s+", " ", out_blocks[i + 1]["text"]).strip()
                i += 1
            md.append(f"# {t}: {title}" if title else f"# {t}")
        elif b.get("centered"):
            md.append(f'<p align="center"><strong>{t}</strong></p>')
        elif re.match(r"^\d+\.\d+\.\d+", t):
            md.append(f"### {t}")
        elif re.match(r"^\d+\.\s?\d+", t):
            md.append(f"## {t}")
        else:
            md.append(f"### {t}")
    elif b["type"] in ("table", "img"):
        md.append(b["text"])
    elif b["type"] == "li":
        md.append(("    " if b["level"] == 2 else "") + "- " + t)
    elif b["type"] == "ol":
        md.append(t)
    elif b.get("center"):
        md.append(f'<p align="center">{t}</p>')
    elif not b.get("indent"):
        md.append("<!-- noindent -->" + t)
    else:
        md.append(t)
    i += 1

text = "\n\n".join(md)
text = re.sub(r'(?m)^# (CHAPTER \d+)\n\n<p align="center"><strong>([A-Z][A-Z ,&–-]+)</strong></p>$', r"# \1: \2", text)
# list items: no blank line between consecutive list items
text = re.sub(r"(?m)^((?:    )?- [^\n]*)\n\n(?=(    )?- )", r"\1\n", text)
text = re.sub(r"(?m)^((?:    )?- [^\n]*)\n\n(?=(    )?- )", r"\1\n", text)
text = re.sub(r"(?m)^(\d{1,2}\. .*)\n\n(?=\d{1,2}\. )", r"\1\n", text)
open(OUT, "w", encoding="utf-8").write(text + "\n")
print("blocks", len(out_blocks), "chars", len(text))
