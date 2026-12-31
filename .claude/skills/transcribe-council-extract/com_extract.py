#!/usr/bin/env python3
"""Read a Commission proposal in the XHTML of the Publications Office and return its text as blocks.

Get the XHTML (no WAF):
  curl -sL -H 'Accept: application/xhtml+xml' -H 'Accept-Language: eng' \
       https://publications.europa.eu/resource/celex/52023PC0360 -o proposal.xhtml

Usage:
  python3 com_extract.py proposal.xhtml --out blocks.json      # blocks and footnotes as JSON
  python3 com_extract.py proposal.xhtml --list                 # class, number and start of every block

A block is {cls, num, text}. Footnote references become [fn N], with the number printed in the document.
Stdlib only. No text is retyped or changed, except that runs of white space become one space.
"""
import argparse, json, re, sys
import xml.etree.ElementTree as ET

NS = "{http://www.w3.org/1999/xhtml}"


def tag(e):
    return e.tag.replace(NS, "") if isinstance(e.tag, str) else ""


def cls(e):
    return e.get("class") or ""


def inline(e, skipnum=True):
    """Text of an element; only <br> gives a line break; layout white space does not."""
    BR = "\x01"
    def walk(e):
        out = [e.text or ""]
        for c in e:
            if tag(c) == "a" and "footnoteRef" in cls(c):
                out.append("\x02[fn %s]" % "".join(c.itertext()).strip())
            elif tag(c) == "br":
                out.append(BR)
            elif skipnum and tag(c) == "span" and "num" in cls(c).split():
                pass
            else:
                out.append(walk(c))
            out.append(c.tail or "")
        return "".join(out)
    s = re.sub(r"\s+", " ", walk(e).replace("\xa0", " "))
    s = re.sub(r" ?\x02 ?", "", re.sub(r" \x02", "\x02", s))
    s = re.sub(r"(\[fn \d+\]) ([,.;:])", r"\1\2", s)
    s = re.sub(r" ([,.;:)])(?=\s|$)", r"\1", s)
    return re.sub(r" *\x01 *", "\n", s).strip()


def blocks(root):
    out, notes = [], {}
    def walk(e):
        for c in e:
            k = tag(c)
            if k in ("dl", "dd", "dt") or (k in ("p", "div") and c.find(".//%sa[@class='footnote']" % NS) is not None and k == "p"):
                a = c.find(".//%sa[@class='footnote']" % NS)
                if a is not None and k != "dl":
                    n = "".join(a.itertext()).strip().strip("()")
                    s = re.sub(r"\s+", " ", "".join(c.itertext()).replace("\xa0", " ")).strip()
                    notes[n] = re.sub(r"^\(?%s\)?\s*" % re.escape(n), "", s)
                    continue
            if k == "p" or re.fullmatch(r"h\d", k):
                num = next((x for x in c.iter(NS + "span") if "num" in cls(x).split()), None)
                n = re.sub(r"\s+", " ", "".join(num.itertext())).strip() if num is not None else ""
                t = inline(c)
                if t or n:
                    out.append({"cls": cls(c), "num": n, "text": t})
            elif k == "table":
                out.append({"cls": "table", "num": "", "text": [[inline(td, False) for td in tr if tag(td) in ("td", "th")] for tr in c.iter(NS + "tr")]})
            else:
                walk(c)
    walk(root)
    return out, notes


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file"); ap.add_argument("--out"); ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    b, n = blocks(ET.parse(a.file).getroot())
    if a.list:
        for i, x in enumerate(b):
            print(i, x["cls"], "|", x["num"], "|", str(x["text"])[:90].replace("\n", " // "))
    else:
        json.dump({"blocks": b, "notes": n}, open(a.out, "w") if a.out else sys.stdout, ensure_ascii=False, indent=0)
