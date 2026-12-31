#!/usr/bin/env python3
"""Read a Parliament report that carries one consolidated text (new text in bold italics, deletions as the sign ▌).

Older reports print one consolidated text instead of numbered amendments in two columns. ep_amendments.py does not fit
those; this script does. It reads the geometry of the PDF and returns paragraphs and footnotes as JSON. No text is retyped.

Usage (PyMuPDF needed):
  python3 ep_consolidated.py report.pdf --pages 6-60 --out ep.json

Paragraph: {p, x, num, text, new, centred}. `new` is the share of characters in bold italics. Footnote references: [fn N].
"""
import argparse, json, re, sys
import fitz

ap = argparse.ArgumentParser(); ap.add_argument("pdf"); ap.add_argument("--pages", required=True); ap.add_argument("--out")
ap.add_argument("--join", default="", help="pages whose first line continues the numbered paragraph of the page before")
a = ap.parse_args(); JOIN = {int(x) for x in a.join.split(",") if x}
p0, p1 = map(int, a.pages.split("-"))
doc = fitz.open(a.pdf)
MARK = re.compile(r"^(\(\d{1,3}[a-z]{0,2}\)|\d{1,2}[a-z]{0,2}\.|\([a-z]{1,4}\)|[•–—-])$")
paras, foot, warn = [], [], []
for pn in range(p0, p1 + 1):
    rows = {}
    for b in doc[pn - 1].get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                y = s["origin"][1]
                if y > 760 or not s["text"]:
                    continue
                rows.setdefault(round(y), []).append(s)
    ys = sorted(rows); merged = []
    for y in ys:                                     # superscripts sit a few points higher
        if merged and y - merged[-1][0] < 6:
            merged[-1][1].extend(rows[y]); merged[-1][0] = max(merged[-1][0], y)
        else:
            merged.append([y, list(rows[y])])
    prev = None; infoot = False
    for y, ss in merged:
        ss.sort(key=lambda s: s["bbox"][0])
        vis = [s for s in ss if s["text"].strip()]
        if not vis:
            continue
        big = max(s["size"] for s in vis)
        x, x1 = vis[0]["bbox"][0], vis[-1]["bbox"][2]
        if big < 10.6:                               # footnote area
            infoot = True
            t = "".join(s["text"] for s in ss)
            if vis[0]["size"] < 7.5 and vis[0]["text"].strip().isdigit():
                foot.append({"p": pn, "num": vis[0]["text"].strip(), "text": "".join(s["text"] for s in ss[ss.index(vis[0]) + 1:])})
            elif foot:
                foot[-1]["text"] += " " + t
            continue
        t, new = "", 0
        for s in ss:
            u = s["text"]
            if s["size"] < 9 and u.strip().isdigit():
                u = "[fn %s]" % u.strip()
            elif "BoldItal" in s["font"]:
                new += len(u.strip())
            t += u
        num = ""
        first = vis[0]["text"].strip()
        rest = [s for s in vis[1:]]
        m = re.match(r"^\s*((?:▌ ?)?(?:\(-?\d{1,3}[a-z]{0,2}\)|-?\d{1,2} ?[a-z]{0,2}\.|\(-?[a-z]{1,4} ?\)|[•–—-]))(?:\s*(?=\S)|\s*$)", t)
        if m and x < 175:
            nx = rest[0]["bbox"][0] if rest else x + 30
            if first.lstrip("▌ ").startswith(m.group(1).lstrip("▌ ")[:2]) and (nx - x > 12 or not rest):
                num = m.group(1).strip(); t = t[m.end():]
        gap = y - prev if prev else None
        q = paras[-1] if paras else None
        head = re.match(r"\s*(Article \d+[a-z]*|TITLE [IVX]+|SECTION \d+)\s*$", t)
        title = bool(q and q["centred"] and "\n" not in q["text"].strip())          # the line right after "Article N"
        centred = x > 85 and not num and bool(head or title or (q and q["centred"] and abs((x + x1) / 2 - 297.6) < 6))
        if centred:
            start = bool(head) or not q["centred"]
        elif num or not q or q["centred"]:
            start = True
        elif gap is None:
            end = re.search(r"[.;:]$", q["text"].strip())
            same = abs(x - q["xl"]) < 3
            start = bool(end) and not (same and q["num"] and pn in JOIN)
            if end:
                warn.append((pn, "start" if start else "joined", q["text"][-50:], t[:50]))
        else:
            start = gap > 15.5 and bool(re.search(r"[.;:▌’”*]\s*$|_{5}", q["text"]) or t.strip() == "▌")
        if start:
            paras.append({"p": pn, "x": round(x), "xl": rest[0]["bbox"][0] if num and rest else x, "num": num, "text": t, "new": new, "centred": centred, "lines": 1})
        else:
            sep = "\n" if centred else " "
            q["text"] = q["text"].rstrip() + sep + t.lstrip(); q["new"] += new; q["lines"] += 1
            q["xl"] = x
        prev = y

def clean(s):
    s = re.sub(r"[ \t\xa0]+", " ", s)
    s = re.sub(r" +\[fn", "[fn", s)
    return re.sub(r" ([,.;:)])(?=\s|$)", r"\1", s).strip()

for q in paras:
    n = len(re.sub(r"\s", "", q["text"])) or 1
    q["new"] = round(min(1, q["new"] / n), 2); q["text"] = clean(q["text"]); q.pop("xl")
for f in foot:
    f["text"] = clean(f["text"])
json.dump({"paras": paras, "foot": foot}, open(a.out, "w") if a.out else sys.stdout, ensure_ascii=False, indent=0)
for w in warn:
    print("page turn", *w, sep=" | ", file=sys.stderr)
