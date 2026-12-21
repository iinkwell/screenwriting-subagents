#!/usr/bin/env python3
"""Screenplay translator for the iinkwell writers' room.

Reads  : .fountain, .fdx (Final Draft), .pdf (text-based screenplays)
Writes : .fountain, .fdx, .pdf (Courier 12pt, industry margins), .docx

Standard library only, so it runs anywhere Python 3.8+ runs. PDF reading uses
`pdftotext -layout` (poppler) when installed, otherwise the `pypdf` package.

Usage:
  script_translator.py ingest  <script.fdx|.fountain|.pdf> [--out scenes]
  script_translator.py compile <scenes-dir|script.fountain> --to fdx|pdf|docx|fountain --out <file>
  script_translator.py convert <input> <output>      # format picked from extensions
"""
import argparse, os, re, shutil, subprocess, sys, textwrap, zipfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

# ---------------------------------------------------------------- model
# A script is (title: dict[str, str], elements: list[Element]).
# Element kinds: scene, action, character, parenthetical, dialogue,
#                transition, centered, page_break, section, synopsis
class El:
    __slots__ = ("kind", "text", "dual", "number")
    def __init__(self, kind, text="", dual=False, number=None):
        self.kind, self.text, self.dual, self.number = kind, text, dual, number
    def __repr__(self):
        return f"El({self.kind!r}, {self.text!r}{', dual' if self.dual else ''})"

SCENE_RE = re.compile(r"^(INT\.?/EXT|INT/EXT|I/E|INT|EXT|EST)[ .]", re.I)
SCENE_NUM_RE = re.compile(r"\s*#([\w.\-]+)#\s*$")
TRANS_RE = re.compile(r"^[A-Z0-9 .'\-]+TO:$")
TITLE_KEYS = ["Title", "Credit", "Author", "Authors", "Source", "Draft date", "Date", "Contact", "Copyright", "Notes"]

def strip_emphasis(s):
    s = re.sub(r"\\([*_])", r"\1", s)
    s = re.sub(r"(\*{1,3})(?=\S)(.+?)(?<=\S)\1", r"\2", s)
    return re.sub(r"_(?=\S)(.+?)(?<=\S)_", r"\1", s)

# ---------------------------------------------------------------- fountain in
def read_fountain(text):
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)          # boneyard
    text = re.sub(r"\[\[.*?\]\]", "", text, flags=re.S)        # notes
    lines = text.split("\n")
    title, i = {}, 0
    # title page: key: value block at top
    if lines and re.match(r"^[A-Za-z][A-Za-z ]*:", lines[0]):
        key = None
        while i < len(lines) and lines[i].strip():
            m = re.match(r"^([A-Za-z][A-Za-z ]*):\s*(.*)$", lines[i])
            if m and not lines[i].startswith((" ", "\t")):
                key = m.group(1).strip()
                title[key] = m.group(2).strip()
            elif key:
                title[key] = (title[key] + "\n" + lines[i].strip()).strip()
            i += 1
    els = []
    n = len(lines)
    def blank(k): return k < 0 or k >= n or not lines[k].strip()
    while i < n:
        raw = lines[i]; s = raw.strip()
        if not s:
            i += 1; continue
        prev_blank = blank(i - 1)
        if s == "===" or re.fullmatch(r"={3,}", s):
            els.append(El("page_break")); i += 1; continue
        if s.startswith("#"):
            els.append(El("section", s.lstrip("#").strip())); i += 1; continue
        if s.startswith("=") and not s.startswith("=="):
            els.append(El("synopsis", s[1:].strip())); i += 1; continue
        if s.startswith(">") and s.endswith("<"):
            els.append(El("centered", s[1:-1].strip())); i += 1; continue
        if s.startswith(">"):
            els.append(El("transition", s[1:].strip())); i += 1; continue
        if prev_blank and ((s.startswith(".") and not s.startswith("..")) or SCENE_RE.match(s)):
            h = s[1:] if s.startswith(".") else s
            num = None
            m = SCENE_NUM_RE.search(h)
            if m:
                num, h = m.group(1), h[:m.start()]
            els.append(El("scene", h.strip().upper() if not s.startswith(".") else h.strip(), number=num))
            i += 1; continue
        if prev_blank and blank(i + 1) and TRANS_RE.match(s):
            els.append(El("transition", s)); i += 1; continue
        # character cue: forced @, or all caps line followed by text
        cue = s[1:] if s.startswith("@") else s
        name_part = re.sub(r"\(.*?\)", "", cue).replace("^", "").strip()
        is_caps = name_part and re.search(r"[A-Z]", name_part) and name_part == name_part.upper() \
                  and not s.startswith("!")
        if prev_blank and not blank(i + 1) and (s.startswith("@") or is_caps):
            dual = cue.rstrip().endswith("^")
            if dual:
                # Fountain marks only the second speaker; mark the first speech too
                for j in range(len(els) - 1, -1, -1):
                    if els[j].kind not in ("character", "parenthetical", "dialogue"):
                        break
                    els[j].dual = True
                    if els[j].kind == "character":
                        break
            els.append(El("character", cue.rstrip().rstrip("^").strip(), dual=dual))
            i += 1
            buf = []
            def flush():
                if buf:
                    els.append(El("dialogue", "\n".join(buf), dual=dual)); buf.clear()
            while i < n and lines[i].strip():
                d = lines[i].strip()
                if d.startswith("(") and d.endswith(")"):
                    flush(); els.append(El("parenthetical", d, dual=dual))
                else:
                    buf.append(d.lstrip("~"))
                i += 1
            flush()
            continue
        # action: gather the paragraph
        buf = []
        while i < n and lines[i].strip():
            l = lines[i].strip()
            buf.append(l[1:] if l.startswith("!") else l)
            i += 1
        els.append(El("action", "\n".join(buf)))
    return title, els

# ---------------------------------------------------------------- fountain out
def write_fountain(title, els):
    out = []
    if title:
        for k, v in title.items():
            vl = v.split("\n")
            if len(vl) == 1:
                out.append(f"{k}: {v}")
            else:
                out.append(f"{k}:"); out.extend("    " + x for x in vl)
        out.append("")
    prev = None
    for e in els:
        k = e.kind
        if k in ("parenthetical", "dialogue"):
            out.append(e.text)
        else:
            if out and out[-1] != "":
                out.append("")
            if k == "scene":
                t = e.text
                if not SCENE_RE.match(t): t = "." + t
                out.append(t + (f" #{e.number}#" if e.number else ""))
            elif k == "character":
                t = e.text
                if t != t.upper() or not re.search(r"[A-Z]", t): t = "@" + t
                out.append(t + (" ^" if e.dual and prev_char_dual_pending(els, e) else ""))
            elif k == "transition":
                out.append(e.text if TRANS_RE.match(e.text) else "> " + e.text)
            elif k == "centered": out.append(f"> {e.text} <")
            elif k == "page_break": out.append("===")
            elif k == "section": out.append("# " + e.text)
            elif k == "synopsis": out.append("= " + e.text)
            else:
                t = e.text
                first = t.split("\n")[0].strip()
                multiline = len(t.split("\n")) > 1
                if SCENE_RE.match(first) or TRANS_RE.match(first) or first.startswith((".", ">", "@", "#", "=", "~")) \
                   or (multiline and first == first.upper() and re.search(r"[A-Z]", first)):
                    t = "!" + t
                out.append(t)
        prev = e
    return "\n".join(out).rstrip() + "\n"

def prev_char_dual_pending(els, e):
    """In Fountain only the SECOND speaker of a dual pair carries the caret."""
    idx = els.index(e)
    for j in range(idx - 1, -1, -1):
        if els[j].kind == "character":
            return els[j].dual
        if els[j].kind not in ("dialogue", "parenthetical"):
            return False
    return False

# ---------------------------------------------------------------- fdx in/out
FDX_TYPES = {"Scene Heading": "scene", "Action": "action", "Character": "character",
             "Parenthetical": "parenthetical", "Dialogue": "dialogue", "Transition": "transition",
             "Shot": "scene", "General": "action", "Cast List": "action"}
FDX_OUT = {"scene": "Scene Heading", "action": "Action", "character": "Character",
           "parenthetical": "Parenthetical", "dialogue": "Dialogue", "transition": "Transition",
           "centered": "Action"}

def _ptext(p):
    return "".join(t.text or "" for t in p.findall("Text")).replace("\r", "\n")

def read_fdx(data):
    root = ET.fromstring(data)
    els = []
    content = root.find("Content")
    def walk(paras, dual=False):
        for p in paras:
            dd = p.find("DualDialogue")
            if dd is not None:
                first = True; group = []
                for q in dd.findall("Paragraph"):
                    group.append(q)
                # mark both speakers dual
                for q in group:
                    k = FDX_TYPES.get(q.get("Type"), "action")
                    t = _ptext(q).strip()
                    if t: els.append(El(k, t, dual=True))
                continue
            k = FDX_TYPES.get(p.get("Type"), "action")
            t = _ptext(p).strip()
            if p.get("StartsNewPage") == "Yes": els.append(El("page_break"))
            if not t: continue
            if k == "scene":
                els.append(El("scene", t.upper(), number=p.get("Number")))
            elif k == "action" and p.get("Alignment") == "Center":
                els.append(El("centered", t))
            else:
                els.append(El(k, t))
    if content is not None:
        walk(content.findall("Paragraph"))
    title = {}
    tp = root.find("TitlePage")
    if tp is not None:
        texts = [_ptext(p).strip() for p in tp.iter("Paragraph")]
        texts = [t for t in texts if t]
        if texts:
            title["Title"] = texts[0]
            rest = texts[1:]
            for t in rest:
                low = t.lower()
                if low in ("written by", "by", "screenplay by", "teleplay by", "story by"):
                    title["Credit"] = t
                elif "Credit" in title and "Author" not in title:
                    title["Author"] = t
                elif re.search(r"draft|\d{4}", low) and "Draft date" not in title:
                    title["Draft date"] = t
                else:
                    title["Contact"] = (title.get("Contact", "") + "\n" + t).strip()
    return title, els

def write_fdx(title, els):
    def para(kind, text, extra=""):
        t = escape(strip_emphasis(text))
        return f'    <Paragraph Type="{kind}"{extra}>\n      <Text>{t}</Text>\n    </Paragraph>'
    body, i = [], 0
    page_break = False
    while i < len(els):
        e = els[i]
        if e.kind in ("section", "synopsis"):
            i += 1; continue
        if e.kind == "page_break":
            page_break = True; i += 1; continue
        extra = ' StartsNewPage="Yes"' if page_break else ""
        page_break = False
        if e.kind == "character" and e.dual:
            # collect both dual speakers
            group = []
            while i < len(els) and els[i].dual and els[i].kind in ("character", "parenthetical", "dialogue"):
                group.append(els[i]); i += 1
            inner = "\n".join("  " + para(FDX_OUT[g.kind], g.text) for g in group)
            body.append(f'    <Paragraph{extra}>\n      <DualDialogue>\n{inner}\n      </DualDialogue>\n    </Paragraph>')
            continue
        if e.kind == "scene" and e.number:
            extra += f' Number="{escape(e.number)}"'
        if e.kind == "centered":
            extra += ' Alignment="Center"'
        body.append(para(FDX_OUT.get(e.kind, "Action"), e.text, extra))
        i += 1
    tp = []
    if title:
        def tpara(t, align="Center", start=False):
            s = ' StartsNewPage="Yes"' if start else ""
            return f'      <Paragraph Alignment="{align}" Type="Action"{s}><Text>{escape(strip_emphasis(t))}</Text></Paragraph>'
        blank = '      <Paragraph Alignment="Center" Type="Action"><Text></Text></Paragraph>'
        tp += [blank] * 18 + [tpara(title.get("Title", ""))]
        for k in ("Credit", "Author", "Authors", "Source"):
            if title.get(k): tp += [blank, tpara(title[k])]
        tp += [blank] * 18
        for k in ("Draft date", "Date", "Contact", "Copyright"):
            for line in title.get(k, "").split("\n"):
                if line: tp.append(tpara(line, "Left"))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="no" ?>\n'
            '<FinalDraft DocumentType="Script" Template="No" Version="5">\n'
            '  <Content>\n' + "\n".join(body) + '\n  </Content>\n'
            + ('  <TitlePage>\n    <Content>\n' + "\n".join(tp) + '\n    </Content>\n  </TitlePage>\n' if tp else "")
            + '</FinalDraft>\n')

# ---------------------------------------------------------------- layout (pdf/docx)
# Positions in inches from the left edge of an 8.5x11 page; widths in characters
# (Courier 12pt = 10 characters per inch, 6 lines per inch).
LAYOUT = {
    "scene":         (1.5, 60, 1),
    "action":        (1.5, 60, 1),
    "character":     (3.7, 38, 1),
    "parenthetical": (3.1, 25, 0),
    "dialogue":      (2.5, 35, 0),
    "transition":    (6.0, 15, 1),
    "centered":      (1.5, 60, 1),
}
LINES_PER_PAGE = 54  # 1in top and bottom margins

def layout_lines(els):
    """Turn elements into page lists of (x_inch, text, align) rows."""
    blocks = []
    i = 0
    while i < len(els):
        e = els[i]
        if e.kind in ("section", "synopsis"):
            i += 1; continue
        if e.kind == "page_break":
            blocks.append(("break", [], None)); i += 1; continue
        if e.kind == "character":
            rows = [(LAYOUT["character"][0], strip_emphasis(e.text).upper(), "left", "character")]
            name = re.sub(r"\s*\(.*?\)", "", e.text).strip().upper()
            i += 1
            while i < len(els) and els[i].kind in ("parenthetical", "dialogue"):
                x, w, _ = LAYOUT[els[i].kind]
                for para in strip_emphasis(els[i].text).split("\n"):
                    for ln in textwrap.wrap(para, w) or [""]:
                        rows.append((x, ln, "left", els[i].kind))
                i += 1
            blocks.append(("speech", rows, name))
            continue
        x, w, _ = LAYOUT.get(e.kind, LAYOUT["action"])
        rows = []
        text = strip_emphasis(e.text)
        if e.kind == "scene":
            text = text.upper()
        for para in text.split("\n"):
            for ln in textwrap.wrap(para, w) or [""]:
                align = "right" if e.kind == "transition" else "center" if e.kind == "centered" else "left"
                rows.append((x, ln, align, e.kind))
        blocks.append((e.kind, rows, None))
        i += 1

    pages, cur = [], []
    def new_page():
        nonlocal cur
        pages.append(cur); cur = []
    for kind, rows, name in blocks:
        if kind == "break":
            if cur: new_page()
            continue
        gap = 1 if cur else 0
        need = gap + len(rows)
        room = LINES_PER_PAGE - len(cur)
        if need <= room:
            cur += [None] * gap + rows
            continue
        if kind == "scene":           # never strand a heading at the page bottom
            new_page(); cur += rows; continue
        if kind == "speech" and room - gap >= 4 and len(rows) > 3:
            # split dialogue: (MORE) at bottom, NAME (CONT'D) on next page
            take = room - gap - 1
            # do not split right after the cue or a parenthetical
            while take > 1 and rows[take - 1][3] in ("character", "parenthetical"):
                take -= 1
            cur += [None] * gap + rows[:take] + [(LAYOUT["character"][0], "(MORE)", "left", "more")]
            new_page()
            cur += [(LAYOUT["character"][0], f"{name} (CONT'D)", "left", "character")] + rows[take:]
            continue
        if kind == "action" and room - gap >= 2 and len(rows) > 3:
            take = room - gap
            cur += [None] * gap + rows[:take]; new_page(); cur += rows[take:]; continue
        new_page(); cur += rows
    if cur: pages.append(cur)
    return pages

# ---------------------------------------------------------------- pdf out (no dependencies)
def write_pdf(title, els, path):
    pages = layout_lines(els)
    streams = []
    def text_cmd(x_in, y_line, s, align="left"):
        s_esc = s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        s_esc = s_esc.encode("latin-1", "replace").decode("latin-1")
        w = len(s) * 7.2
        if align == "right": x = 7.5 * 72 - w
        elif align == "center": x = (8.5 * 72 - w) / 2
        else: x = x_in * 72
        y = 11 * 72 - 72 - 12 * (y_line + 1) + 2
        return f"BT /F1 12 Tf {x:.2f} {y:.2f} Td ({s_esc}) Tj ET"
    if title:
        cmds = []
        y = 20
        for k in ("Title",):
            if title.get(k): cmds.append(text_cmd(0, y, strip_emphasis(title[k]).upper(), "center")); y += 3
        for k in ("Credit", "Author", "Authors", "Source"):
            if title.get(k):
                for ln in title[k].split("\n"): cmds.append(text_cmd(0, y, ln, "center")); y += 1
                y += 1
        y = 46
        for k in ("Draft date", "Date", "Contact", "Copyright"):
            for ln in title.get(k, "").split("\n"):
                if ln: cmds.append(text_cmd(1.5, y, ln)); y += 1
        streams.append("\n".join(cmds))
    for n, rows in enumerate(pages, 1):
        cmds = []
        if n > 1:
            cmds.append(f"BT /F1 12 Tf {7.5*72 - len(str(n)+'.')*7.2:.2f} {11*72-0.5*72-12:.2f} Td ({n}.) Tj ET")
        for li, r in enumerate(rows):
            if r: cmds.append(text_cmd(r[0], li, r[1], r[2]))
        streams.append("\n".join(cmds))
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", None,
            "<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>"]
    kids = []
    for s in streams:
        objs.append(("stream", s.encode("latin-1", "replace")))
        cid = len(objs)
        objs.append(None)
        pid = len(objs)
        objs[-1] = f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R >> >> /Contents {cid} 0 R >>"
        kids.append(pid)
    objs[1] = f"<< /Type /Pages /Kids [{' '.join(f'{k} 0 R' for k in kids)}] /Count {len(kids)} >>"
    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for idx, o in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{idx} 0 obj\n".encode()
        if isinstance(o, tuple):
            out += f"<< /Length {len(o[1])} >>\nstream\n".encode() + o[1] + b"\nendstream"
        else:
            out += o.encode("latin-1")
        out += b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode()
    for off in offsets: out += f"{off:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    with open(path, "wb") as f: f.write(out)
    return len(pages)

# ---------------------------------------------------------------- docx out (no dependencies)
def write_docx(title, els, path):
    TW = 1440  # twips per inch
    page_w = 8.5
    paras = []
    def p(text, left_in, right_in=0.0, align="left", before=12, caps=False, page_break=False):
        t = strip_emphasis(text)
        if caps: t = t.upper()
        runs = []
        for k, ln in enumerate(t.split("\n")):
            if k: runs.append("<w:r><w:br/></w:r>")
            runs.append(f'<w:r><w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/>'
                        f'<w:sz w:val="24"/></w:rPr><w:t xml:space="preserve">{escape(ln)}</w:t></w:r>')
        jc = {"left": "left", "right": "right", "center": "center"}[align]
        pb = '<w:pageBreakBefore/>' if page_break else ''
        paras.append(f'<w:p><w:pPr>{pb}<w:spacing w:before="{before*20}" w:after="0" w:line="240" w:lineRule="exact"/>'
                     f'<w:ind w:left="{int((left_in-1.5)*TW)}" w:right="{int(right_in*TW)}"/><w:jc w:val="{jc}"/></w:pPr>'
                     + "".join(runs) + "</w:p>")
    if title:
        paras.append('<w:p><w:pPr><w:spacing w:before="0"/></w:pPr></w:p>' * 16)
        if title.get("Title"): p(title["Title"], 1.5, 1.0, "center", 0, caps=True)
        for k in ("Credit", "Author", "Authors", "Source"):
            if title.get(k): p(title[k], 1.5, 1.0, "center", 12)
        for k in ("Draft date", "Date", "Contact", "Copyright"):
            if title.get(k): p(title[k], 1.5, 1.0, "left", 24)
    brk = bool(title)
    for e in els:
        k = e.kind
        if k in ("section", "synopsis"): continue
        if k == "page_break": brk = True; continue
        before = 0 if k in ("dialogue", "parenthetical") else 12
        if k == "scene": p(e.text, 1.5, 0, before=before, caps=True, page_break=brk)
        elif k == "action": p(e.text, 1.5, 0, before=before, page_break=brk)
        elif k == "character": p(e.text, 3.7, 0, before=before, caps=True, page_break=brk)
        elif k == "parenthetical": p(e.text, 3.1, 1.9, before=before, page_break=brk)
        elif k == "dialogue": p(e.text, 2.5, 1.5, before=before, page_break=brk)
        elif k == "transition": p(e.text, 1.5, 0, "right", before, caps=True, page_break=brk)
        elif k == "centered": p(e.text, 1.5, 0, "center", before, page_break=brk)
        brk = False
    sect = (f'<w:sectPr><w:pgSz w:w="{int(page_w*TW)}" w:h="{11*TW}"/>'
            f'<w:pgMar w:top="{TW}" w:right="{TW}" w:bottom="{TW}" w:left="{int(1.5*TW)}" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr>')
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
           + "".join(paras) + sect + "</w:body></w:document>")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="xml" ContentType="application/xml"/>'
                   '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                   '</Types>')
        z.writestr("_rels/.rels",
                   '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
                   '</Relationships>')
        z.writestr("word/document.xml", doc)

# ---------------------------------------------------------------- pdf in
def pdf_text(path):
    if shutil.which("pdftotext"):
        r = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout
    try:
        from pypdf import PdfReader
    except ImportError:
        sys.exit("Reading PDFs needs poppler's `pdftotext` or the `pypdf` package (pip install pypdf).")
    pages = []
    for pg in PdfReader(path).pages:
        try: pages.append(pg.extract_text(extraction_mode="layout"))
        except TypeError: pages.append(pg.extract_text())
    return "\f".join(pages)

def read_pdf(path):
    pages = [pg.split("\n") for pg in pdf_text(path).split("\f")]
    pages = [pg for pg in pages if any(l.strip() for l in pg)]
    if not pages:
        sys.exit("No text found. This PDF may be a scan; it needs OCR before it can be translated.")
    # Headers, footers, and watermarks: lines in the top or bottom three text rows
    # that repeat on most pages, plus bare page numbers and continuation markers.
    def edges(pg):
        txt = [l.strip() for l in pg if l.strip()]
        return set(txt[:3] + txt[-3:])
    counts = {}
    for pg in pages:
        for l in edges(pg):
            key = re.sub(r"\d+", "#", l)
            counts[key] = counts.get(key, 0) + 1
    repeated = {k for k, c in counts.items() if len(pages) > 3 and c >= 0.6 * len(pages)}
    def junk(s, pg):
        story = SCENE_RE.match(s) or TRANS_RE.match(s)
        return (not story and s in edges(pg) and re.sub(r"\d+", "#", s) in repeated) or re.fullmatch(r"\d+[A-Z]?\.?", s) \
            or s in ("(MORE)", "(CONTINUED)", "CONTINUED:", "CONTINUED")
    # Title page: a first page with no scene heading and little text
    title = {}
    first_txt = [l.strip() for l in pages[0] if l.strip()]
    if len(pages) > 1 and len(first_txt) <= 20 and not any(SCENE_RE.match(s) for s in first_txt):
        if first_txt:
            title["Title"] = first_txt[0]
            rest = first_txt[1:]
            credit_i = next((i for i, s in enumerate(rest) if re.match(r"^(written|screenplay|teleplay|story)?\s*by$", s, re.I)), None)
            if credit_i is not None:
                title["Credit"] = rest[credit_i]
                if credit_i + 1 < len(rest): title["Author"] = rest[credit_i + 1]
                rest = rest[:credit_i] + rest[credit_i + 2:]
            if rest: title["Contact"] = "\n".join(rest)
        pages = pages[1:]
    rows = []
    for pg in pages:
        for l in pg:
            s = l.strip()
            if not s:
                rows.append(None); continue
            if junk(s, pg):
                continue
            rows.append((len(l) - len(l.lstrip()), s))
        rows.append("PAGE")
    indents = sorted(r[0] for r in rows if isinstance(r, tuple))
    base = indents[len(indents) // 20]  # the action margin
    def kind_of(d, s):
        if SCENE_RE.match(s) and d < 5: return "scene"
        if d < 5: return "action"
        if s.startswith("(") and 10 <= d < 22: return "parenthetical"
        if d >= 30 and s.endswith(":") and s == s.upper(): return "transition"
        if d >= 17 and s == s.upper() and re.search(r"[A-Z]", s): return "character"
        if d >= 7: return "dialogue"
        return "action"
    els, last_name, gap = [], None, True
    for r in rows:
        if r is None:
            gap = True; continue
        if r == "PAGE":
            continue
        ind, s = r
        if SCENE_RE.match(re.sub(r"^\d+[A-Z]?\s+", "", s)):
            s = re.sub(r"^\d+[A-Z]?\s+", "", s)                   # leading scene number
            s = re.sub(r"\s+\d+[A-Z]?\.?$", "", s)                 # trailing scene number
        k = kind_of(ind - base, s)
        if k == "character":
            name = re.sub(r"\s*\((CONT'D|CONT\u2019D|CONTINUING)\)", "", s).strip()
            base_name = re.sub(r"\s*\(.*?\)", "", name).strip()
            if "CONT" in s and base_name == last_name and els and els[-1].kind == "dialogue":
                gap = False; continue                                # speech continued across a page
            last_name = base_name
            s = name
        prev = els[-1] if els else None
        if prev and not gap and prev.kind == k and k in ("action", "dialogue"):
            prev.text += " " + s
        else:
            els.append(El(k, s))
        gap = False
    # an indented line with no speaker, or a cue with no speech, is centered text
    out = []
    for i, e in enumerate(els):
        nxt = els[i + 1] if i + 1 < len(els) else None
        prv = out[-1] if out else None
        if e.kind == "character" and (nxt is None or nxt.kind not in ("dialogue", "parenthetical")):
            e.kind = "centered"
        elif e.kind in ("dialogue", "parenthetical") and (prv is None or prv.kind not in ("character", "parenthetical", "dialogue")):
            e.kind = "centered" if e.text == e.text.upper() else "action"
        out.append(e)
    return title, out

# ---------------------------------------------------------------- scenes folder
def slug(s):
    s = re.sub(r"^(INT\.?/EXT\.?|INT/EXT|I/E|INT\.?|EXT\.?|EST\.?)\s*", "", s, flags=re.I)
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "scene"

def ingest(src, out_dir):
    title, els = load(src)
    os.makedirs(out_dir, exist_ok=True)
    for f in os.listdir(out_dir):
        if re.match(r"^\d{3}-.*\.fountain$", f): os.remove(os.path.join(out_dir, f))
    groups, cur = [], []
    for e in els:
        if e.kind == "scene" and cur:
            groups.append(cur); cur = []
        cur.append(e)
    if cur: groups.append(cur)
    index = ["# Scene index", "", f"Source: `{os.path.basename(src)}`", "",
             "| # | File | Scene | Est. pages |", "|---|---|---|---|"]
    if title:
        with open(os.path.join(out_dir, "000-title-page.fountain"), "w") as f:
            f.write(write_fountain(title, []))
    total_lines = 0
    for n, g in enumerate(groups, 1):
        head = g[0].text if g[0].kind == "scene" else "OPENING"
        name = f"{n:03d}-{slug(head)}.fountain"
        with open(os.path.join(out_dir, name), "w") as f:
            f.write(write_fountain({}, g))
        lines = sum(len(p) for p in layout_lines(g)) + 1
        total_lines += lines
        index.append(f"| {n} | `{name}` | {head} | {lines / LINES_PER_PAGE:.1f} |")
    index += ["", f"Estimated length: {total_lines / LINES_PER_PAGE:.0f} pages, {len(groups)} scenes."]
    with open(os.path.join(out_dir, "index.md"), "w") as f:
        f.write("\n".join(index) + "\n")
    print(f"Wrote {len(groups)} scene files to {out_dir}/ (about {total_lines / LINES_PER_PAGE:.0f} pages)")

def load(src):
    ext = os.path.splitext(src)[1].lower()
    if os.path.isdir(src):
        files = sorted(f for f in os.listdir(src) if f.endswith(".fountain"))
        text = "\n\n".join(open(os.path.join(src, f), encoding="utf-8").read() for f in files)
        return read_fountain(text)
    if ext in (".fountain", ".spmd", ".txt", ".md"):
        return read_fountain(open(src, encoding="utf-8").read())
    if ext == ".fdx":
        return read_fdx(open(src, "rb").read())
    if ext == ".pdf":
        return read_pdf(src)
    sys.exit(f"Unsupported input: {src} (use .fountain, .fdx, or .pdf)")

def save(title, els, dest, fmt=None):
    fmt = (fmt or os.path.splitext(dest)[1].lstrip(".")).lower()
    if fmt == "fountain":
        open(dest, "w", encoding="utf-8").write(write_fountain(title, els))
    elif fmt == "fdx":
        open(dest, "w", encoding="utf-8").write(write_fdx(title, els))
    elif fmt == "pdf":
        n = write_pdf(title, els, dest); print(f"{n} pages")
    elif fmt == "docx":
        write_docx(title, els, dest)
    else:
        sys.exit(f"Unsupported output format: {fmt} (use fountain, fdx, pdf, or docx)")
    print(f"Wrote {dest}")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("ingest"); a.add_argument("src"); a.add_argument("--out", default="scenes")
    c = sub.add_parser("compile"); c.add_argument("src"); c.add_argument("--to", required=True)
    c.add_argument("--out", required=True)
    v = sub.add_parser("convert"); v.add_argument("src"); v.add_argument("dest")
    args = ap.parse_args()
    if args.cmd == "ingest":
        ingest(args.src, args.out)
    elif args.cmd == "compile":
        t, e = load(args.src); save(t, e, args.out, args.to)
    else:
        t, e = load(args.src); save(t, e, args.dest)

if __name__ == "__main__":
    main()
