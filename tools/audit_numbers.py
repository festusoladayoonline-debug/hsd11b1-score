#!/usr/bin/env python
"""Number audit: every number in a manuscript / response letter must be traceable to the archived run.
usage: python audit_numbers.py <outputs_v4_folder> <text_file (.md/.txt/.docx)> [--strict] [--include-references]\n(.docx files are read with python-docx and the reference list is skipped by default; run `pip install python-docx pandas numpy` first.)
Builds the set of all numbers that occur in the run's tables (and S-documents), in the ways a human would write them
(0.760 / 0.76 / 76.0% / 76% / 3,207 / -0.12 ...), then lists every number in the text that is NOT in that set.
Allowed without a match: reference markers [n], years, Table/Figure/Section/Supplementary numbers, identifiers (CHEMBL..., S1-S10), small ordinals.
"""
import sys, os, re, glob, json, itertools
import pandas as pd, numpy as np
D = sys.argv[1]; TXT = sys.argv[2]; STRICT = "--strict" in sys.argv
vals = set()
def add_num(x):
    try: x = float(x)
    except Exception: return
    if not np.isfinite(x): return
    for ax in {x, -x} if x < 0 else {x}:
        for d in range(0, 5):
            r = round(ax, d); s = f"{abs(r):.{d}f}"; vals.add(("-" if r < 0 else "") + s); vals.add(s)
            if d == 0: vals.add(f"{int(abs(r)):,}")
        for d in range(0, 4):                       # percentages
            p = round(ax * 100, d); vals.add(f"{abs(p):.{d}f}"); vals.add(f"{abs(p):.{d}f}%")
        vals.add(repr(ax)); 
        if abs(ax) >= 1000: vals.add(f"{int(round(abs(ax))):,}")
for f in glob.glob(os.path.join(D, "*.csv")) + glob.glob(os.path.join(D, "derived", "*.csv")):
    df = pd.read_csv(f)
    for c in df.columns:
        if c == "run_id": continue
        if pd.api.types.is_numeric_dtype(df[c]):
            for x in df[c].dropna().values: add_num(x)
        else:
            for s in df[c].dropna().astype(str).values:
                for m in re.findall(r"-?\d+(?:\.\d+)?", s): add_num(m)
for f in glob.glob(os.path.join(D, "*.md")) + glob.glob(os.path.join(D, "*.json")):
    for m in re.findall(r"-?\d+(?:[.,]\d+)?", open(f, errors="ignore").read()): add_num(m.replace(",", ""))
def read_docx(path, stop_at_references=True):
    """Reads a Word file with python-docx (pip install python-docx): paragraphs and table cells in document order; stops at a heading 'References'."""
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    doc = Document(path); out = []
    for el in doc.element.body.iterchildren():
        if el.tag.endswith("}p"):
            p = Paragraph(el, doc); t = p.text.strip()
            if stop_at_references and t.lower() == "references" and p.style.name.lower().startswith("heading"): break
            out.append(p.text)
        elif el.tag.endswith("}tbl"):
            for row in Table(el, doc).rows: out.append(" | ".join(c.text for c in row.cells))
    return "\n".join(out)
if TXT.lower().endswith(".docx"): text = read_docx(TXT, stop_at_references="--include-references" not in sys.argv)
else: text = open(TXT, errors="ignore").read()
text = text.replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", "-")
strip = [r"\[\d+(?:[,\u2013\-–]\s*\d+)*\]", r"\b(?:19|20)\d{2}\b", r"\b(?:Table|Tables|Fig\.?|Figs\.?|Figure|Figures|Section|Sections|Supplementary Table|Supplementary Figure|S|M|R1|R2|Major|Minor|Comment|Point|Reviewer|Step|Part|Module)\s*[A-Za-z]?\d+(?:\.\d+)*(?:[A-Za-z]|-\d+)?\b",
         r"\b[A-Za-z]+[-_]?\d+[A-Za-z0-9_\-]*\b", r"\bpIC50\b", r"\bECFP\d\b", r"\b\d+D\b", r"\b11\u03b2-HSD\d\b", r"\bHSD11B\d\b", r"\bQ2?F?\d\b", r"\bR2\b", r"\bR1\b", r"\b\d{1,2}(?:st|nd|rd|th)\b"]
work = text
for p in strip: work = re.sub(p, " ", work)
miss = []
for m in re.finditer(r"(?<![\w.])-?\d+(?:,\d{3})*(?:\.\d+)?%?", work):
    tok = m.group(0); core = tok.replace(",", "")
    if tok in vals or core in vals or core.lstrip("-") in vals or tok.lstrip("-") in vals: continue
    if not STRICT and re.fullmatch(r"\d", core): continue          # single digits (counts such as 'two', loop indices) unless --strict
    ctx = work[max(0, m.start() - 55): m.end() + 45].replace("\n", " "); miss.append((tok, ctx))
print(f"numbers in the run's outputs: {len(vals)} spellings; text checked: {TXT}")
print(f"UNTRACEABLE numbers: {len(miss)}")
for t, c in miss[:400]: print(f"  {t:>10}   ...{c}...")
sys.exit(1 if miss else 0)
