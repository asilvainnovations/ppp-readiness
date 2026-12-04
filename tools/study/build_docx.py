"""Render the study Markdown into a DOCX that reproduces the MTIT-BOI layout of
PPP-Research-01: A4, 1in margins, Times New Roman, 1.5 line spacing, justified
body, blue/red page-number tab in the header, BARMM/MTIT and Choose Bangsamoro
logos with a blue bar in the footer.

Markdown dialect (what extract_md.py writes):
  # CHAPTER N: TITLE           chapter opener (new page, two centred lines)
  ## 1.1 Title                 numbered section heading (bold)
  ### Title                    sub-heading (bold)
  <p align="center">…</p>      centred paragraph
  <!-- style size=11 color=ee0000 -->   switch body size/colour
  ![alt](path "width=451pt")   figure
  | a | b |                    table (first row = header)
  - item / "    - item"        bullets;  "1. item" numbered items
Usage: python -I build_docx.py IN.md OUT.docx
Requires python-docx. Brand images live in tools/study/brand (footer logos are taken from the semi-final PDF).
"""
import copy
import os
import re
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Emu, Inches, Pt, RGBColor

SRC, OUT = sys.argv[1], sys.argv[2]
BASE = os.path.dirname(os.path.abspath(SRC))
HERE = os.path.dirname(os.path.abspath(__file__))
BRAND = os.path.join(HERE, "brand")
FONT = "Times New Roman"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Pt(595.32), Pt(841.92)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, side, Inches(1))
sec.right_margin = Pt(68.9)  # measured: justified lines end at x=526.4pt
sec.header_distance = Pt(35)
sec.footer_distance = Pt(20)

st = doc.styles["Normal"]
st.font.name = FONT
st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.element.rPr.rFonts.set(qn("w:cs"), FONT)
pf = st.paragraph_format
pf.space_before, pf.space_after = Pt(0), Pt(8)
pf.line_spacing = 1.5
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
pf.widow_control = True
doc.core_properties.author = "MTIT-BARMM"
doc.core_properties.title = ("PPP-Research-01 (Remediated): " if "Remediated" in SRC else "PPP-Research-01 (Semi-final): ") + "PPP Readiness of BARMM LGUs"


# ---------------------------------------------------------------- anchored pictures
def anchor_picture(run, path, x_pt, y_pt, w_pt, h_pt, behind=True, name="brand"):
    """Insert a picture positioned absolutely on the page (relative to page edges)."""
    inline_shape = run.add_picture(path, width=Pt(w_pt), height=Pt(h_pt))
    inline = inline_shape._inline
    graphic = inline.find(qn("a:graphic"))
    docpr = inline.find(qn("wp:docPr"))
    anchor = OxmlElement("wp:anchor")
    for k, v in dict(distT="0", distB="0", distL="0", distR="0", simplePos="0", relativeHeight="251658240",
                     behindDoc="1" if behind else "0", locked="1", layoutInCell="1", allowOverlap="1").items():
        anchor.set(k, v)
    sp = OxmlElement("wp:simplePos"); sp.set("x", "0"); sp.set("y", "0"); anchor.append(sp)
    for tag, rel, val in (("wp:positionH", "page", x_pt), ("wp:positionV", "page", y_pt)):
        pos = OxmlElement(tag); pos.set("relativeFrom", rel)
        off = OxmlElement("wp:posOffset"); off.text = str(int(Emu(Pt(val))))
        pos.append(off); anchor.append(pos)
    ext = OxmlElement("wp:extent"); ext.set("cx", str(int(Emu(Pt(w_pt))))); ext.set("cy", str(int(Emu(Pt(h_pt))))); anchor.append(ext)
    ee = OxmlElement("wp:effectExtent")
    for k in ("l", "t", "r", "b"):
        ee.set(k, "0")
    anchor.append(ee)
    anchor.append(OxmlElement("wp:wrapNone"))
    docpr.set("name", name)
    anchor.append(docpr)
    anchor.append(OxmlElement("wp:cNvGraphicFramePr"))
    anchor.append(graphic)
    inline.getparent().replace(inline, anchor)


def add_field(run, instr):
    """Write a complex field as separate runs that all carry the run's formatting."""
    para_el = run._r.getparent()
    rpr = run._r.find(qn("w:rPr"))
    anchor_r = run._r
    for t, txt in (("begin", None), ("instr", instr), ("separate", None), ("text", "1"), ("end", None)):
        new_r = OxmlElement("w:r")
        if rpr is not None:
            new_r.append(copy.deepcopy(rpr))
        anchor_r.addnext(new_r)
        anchor_r = new_r
        if t == "instr":
            el = OxmlElement("w:instrText"); el.set(qn("xml:space"), "preserve"); el.text = txt
        elif t == "text":
            el = OxmlElement("w:t"); el.text = txt
        else:
            el = OxmlElement("w:fldChar"); el.set(qn("w:fldCharType"), t)
        new_r.append(el)


# ---------------------------------------------------------------- header & footer
hdr = sec.header
hp = hdr.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
hp.paragraph_format.space_after = Pt(0)
hp.paragraph_format.line_spacing = 1.0
hp.paragraph_format.right_indent = Pt(2.9)
r = hp.add_run()
anchor_picture(r, os.path.join(BRAND, "tab-blue.png"), 498.75, 31.45, 77.0, 20.15, name="Page tab")
r = hp.add_run()
anchor_picture(r, os.path.join(BRAND, "tab-red.png"), 542.25, 31.5, 77.0, 20.15, name="Page tab accent")
r = hp.add_run()
r.font.name, r.font.size, r.font.bold = "Arial", Pt(10.5), True
r._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:hAnsi"), "Arial")
r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
r._r.get_or_add_rPr().get_or_add_rFonts().set(qn("w:cs"), "Arial")
add_field(r, "PAGE")

ftr = sec.footer
fp = ftr.paragraphs[0]
fp.paragraph_format.space_after = Pt(0)
fp.paragraph_format.line_spacing = 1.0
r = fp.add_run()
anchor_picture(r, os.path.join(BRAND, "footer-left.jpg"), 5.65, 788.43, 295.66, 39.65, name="BARMM MTIT Bureau of Investments")
r = fp.add_run()
anchor_picture(r, os.path.join(BRAND, "footer-right.jpg"), 371.45, 793.73, 199.5, 34.7, name="Choose Bangsamoro")
r = fp.add_run()
anchor_picture(r, os.path.join(BRAND, "footer-bar.png"), 0, 831.08, 595.32, 10.84, name="Footer bar")


# ---------------------------------------------------------------- inline markdown
TOKEN = re.compile(r"(\*\*\*[^*]+?\*\*\*|\*\*[^*]+?\*\*|(?<![\w*])\*[^*\n]+?\*(?![\w*])|\[[^\]]+\]\([^)]+\))")


def add_inline(p, text, size, color, bold=False, italic=False):
    text = text.replace("\\|", "|")
    for part in TOKEN.split(text):
        if not part:
            continue
        b, i, t, link = bold, italic, part, None
        if part.startswith("***") and part.endswith("***") and len(part) > 6:
            b, i, t = True, True, part[3:-3]
        elif part.startswith("**") and part.endswith("**") and len(part) > 4:
            b, t = True, part[2:-2]
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            i, t = True, part[1:-1]
        elif part.startswith("[") and "](" in part:
            t, link = part[1:part.index("](")], part[part.index("](") + 2:-1]
        run = p.add_run(t)
        run.bold, run.italic = b or None, i or None
        run.font.size = Pt(size)
        if color:
            run.font.color.rgb = RGBColor.from_string(color.upper())


def para(text="", size=12, color=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True, bold=False,
         spacing=1.5, after=8, before=0, keep=False, italic=False):
    p = doc.add_paragraph()
    f = p.paragraph_format
    f.alignment = align
    f.first_line_indent = Inches(0.5) if indent else None
    if after == 8 and size == 11:
        after = 10  # measured: 11pt sections use a 10pt paragraph gap
    f.line_spacing, f.space_after, f.space_before = spacing, Pt(after), Pt(before)
    if keep:
        f.keep_with_next = True
    mark_size(p, size)
    if text:
        add_inline(p, text, size, color, bold=bold, italic=italic)
    return p


def mark_size(p, size):
    """Give the paragraph mark the body size so line height follows 11pt sections."""
    if size == 12:
        return
    pPr = p._p.get_or_add_pPr()
    rpr = OxmlElement("w:rPr")
    for tag in ("w:sz", "w:szCs"):
        el = OxmlElement(tag); el.set(qn("w:val"), str(int(size * 2))); rpr.append(el)
    pPr.append(rpr)


def set_cell_border(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single"); el.set(qn("w:sz"), "4"); el.set(qn("w:space"), "0"); el.set(qn("w:color"), "000000")
        borders.append(el)
    tblPr.append(borders)


def add_table(lines, size, color, widths=None):
    rows, aligns = [], None
    for ln in lines:
        if re.match(r"^\|(\s*:?-+:?\s*\|)+\s*$", ln):
            aligns = ["c" if c.strip().startswith(":") and c.strip().endswith(":") else "l" for c in ln.strip().strip("|").split("|")]
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", ln.strip())[1:-1]]
        rows.append(cells)
    if not rows:
        return
    ncol = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=ncol)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = widths is None
    set_cell_border(t)
    if widths and len(widths) == ncol:
        grid = t._tbl.tblGrid
        for ci, (gc, w) in enumerate(zip(grid.findall(qn("w:gridCol")), widths)):
            gc.set(qn("w:w"), str(int(w * 20)))
            for cell in t.columns[ci].cells:
                cell.width = Pt(w)
        tblW = t._tbl.tblPr.find(qn("w:tblW"))
        if tblW is None:
            tblW = OxmlElement("w:tblW"); t._tbl.tblPr.append(tblW)
        tblW.set(qn("w:w"), str(int(sum(widths) * 20))); tblW.set(qn("w:type"), "dxa")
    for ri, row in enumerate(rows):
        for ci in range(ncol):
            cell = t.cell(ri, ci)
            cp = cell.paragraphs[0]
            centre = (aligns[ci] == "c") if aligns and ci < len(aligns) else True
            cp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER if centre else WD_ALIGN_PARAGRAPH.LEFT
            cp.paragraph_format.line_spacing = 1.0
            cp.paragraph_format.space_after = Pt(0)
            cp.paragraph_format.first_line_indent = None
            txt = row[ci] if ci < len(row) else ""
            add_inline(cp, txt, size, color, bold=(ri == 0))
        if ri == 0:
            trPr = t.rows[0]._tr.get_or_add_trPr()
            th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
    para("", size=size, after=0, spacing=1.0, indent=False)


def add_list_item(text, size, color, kind, level=1, label=None):
    p = doc.add_paragraph()
    mark_size(p, size)
    f = p.paragraph_format
    f.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    left = 0.5 if level == 1 else 0.75
    f.left_indent = Inches(left)
    f.first_line_indent = Inches(-0.25)
    f.line_spacing = 1.15
    f.space_after = Pt(8)
    f.tab_stops.add_tab_stop(Inches(left))
    if kind == "ul":
        run = p.add_run("•" if level == 1 else "o")
        run.font.size = Pt(10 if level == 1 else size)
        run.font.name = "Symbol" if level == 1 else "Courier New"
        if color:
            run.font.color.rgb = RGBColor.from_string(color.upper())
        p.add_run("\t")
    else:
        run = p.add_run(label + "\t")
        run.font.size = Pt(size)
        if color:
            run.font.color.rgb = RGBColor.from_string(color.upper())
    add_inline(p, text, size, color)


# ---------------------------------------------------------------- walk the markdown
md = open(SRC, encoding="utf-8").read()
state = dict(size=12, color=None, first=True, widths=None)


def list_line(ln):
    mm = re.match(r"^( {4})?- (.*)$", ln)
    if mm:
        add_list_item(mm.group(2), state["size"], state["color"], "ul", 2 if mm.group(1) else 1)
        return True
    mm = re.match(r"^(\d{1,2}\.) (.*)$", ln)
    if mm:
        add_list_item(mm.group(2), state["size"], state["color"], "ol", 1, mm.group(1))
        return True
    return False


def body(text):
    noind = text.startswith("<!-- noindent -->")
    text = text.replace("<!-- noindent -->", "")
    para(text, size=state["size"], color=state["color"], indent=not noind)


def process(blk):
    size, color = state["size"], state["color"]
    blk = blk.strip("\n")
    if not blk.strip():
        return
    m = re.match(r"<!-- style size=(\d+) color=([0-9a-f]{6}) -->", blk)
    if m:
        state["size"] = int(m.group(1)); state["color"] = None if m.group(2) == "000000" else m.group(2)
        return process(blk[m.end():])
    m = re.match(r"<!-- table widths=([\d,]+) -->\n", blk)
    if m:
        state["widths"] = [int(x) for x in m.group(1).split(",")]
        return process(blk[m.end():])
    if blk.startswith("<!--") and not blk.startswith("<!-- noindent"):
        return
    lines = blk.split("\n")
    if blk.startswith("# "):
        title = lines[0][2:].strip()
        a, _, b = title.partition(": ")
        p = para(a, size=12, color=color, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, bold=True, after=8, keep=True)
        if not state["first"]:
            p.paragraph_format.page_break_before = True
        state["first"] = False
        if b:
            para(b, size=12, color=color, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, bold=True, after=8, keep=True)
        para("", size=12, indent=False, after=8, keep=True)
        return process("\n".join(lines[1:]))
    if blk.startswith("## ") or blk.startswith("### "):
        txt = lines[0].split(" ", 1)[1].strip()
        para(txt, size=size, color=color, align=WD_ALIGN_PARAGRAPH.LEFT, indent=False, bold=True, keep=True, before=4)
        return process("\n".join(lines[1:]))
    m = re.match(r'^<p align="center">(.*?)</p>$', lines[0])
    if m:
        inner = m.group(1).replace("<strong>", "**").replace("</strong>", "**")
        para(inner, size=size, color=color, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=4)
        return process("\n".join(lines[1:]))
    m = re.match(r'^!\[([^\]]*)\]\(([^ )]+)(?: "width=(\d+)pt")?\)$', lines[0])
    if m:
        p = para("", align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, spacing=1.0)
        w = min(float(m.group(3) or 451), 451.3)
        p.add_run().add_picture(os.path.join(BASE, m.group(2)), width=Pt(w))
        return process("\n".join(lines[1:]))
    if lines[0].startswith("|"):
        tl = [ln for ln in lines if ln.startswith("|")]
        add_table(tl, size if size < 12 else 12, color, state.pop("widths", None))
        state["widths"] = None
        return process("\n".join(ln for ln in lines if not ln.startswith("|")))
    if list_line(lines[0]):
        rest = lines[1:]
        while rest and list_line(rest[0]):
            rest = rest[1:]
        return process("\n".join(rest))
    head, rest = [], []
    for ln in lines:
        (rest if rest or re.match(r"^( {4})?- |^\d{1,2}\. ", ln) else head).append(ln)
    body(" ".join(head))
    if rest:
        process("\n".join(rest))


for blk in re.split(r"\n\s*\n", md):
    process(blk)

doc.save(OUT)
print("saved", OUT)
