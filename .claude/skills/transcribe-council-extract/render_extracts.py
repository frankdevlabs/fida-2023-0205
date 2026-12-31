#!/usr/bin/env python3
"""Turn the paragraph JSON of the three extractors into the Markdown slices under extracts/.

com_extract.py -> commission, council_extract.py -> council, ep_consolidated.py -> parliament.
The text is copied, never retyped; only the layout (headings, anchors, list indent) is added here.
Usage: render_extracts.py {com|council|ep} IN.json OUTDIR [--notes notes.json]
"""
import argparse, json, os, re
ap = argparse.ArgumentParser(); ap.add_argument('kind'); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--notes')
a = ap.parse_args()
D = json.load(open(a.src)); N = json.load(open(a.notes)) if a.notes else {}
SLICES = [('title1-general', 'Title I (Articles 1–3): subject matter, scope and definitions', 1, 3),
          ('title2-data-access', 'Title II (Articles 4–6): data access', 4, 6),
          ('title3-data-use-dashboards', 'Title III (Articles 7–8): responsible data use and permission dashboards', 7, 8),
          ('title4-schemes', 'Title IV (Articles 9–11): financial data sharing schemes', 9, 11),
          ('title5-authorisation', 'Title V (Articles 12–16): eligibility for data access and organisation', 12, 16),
          ('title6-supervision', 'Title VI (Articles 17–27): competent authorities and supervision', 17, 27),
          ('title7-8-final', 'Titles VII and VIII (Articles 28–36): cross-border access and final provisions', 28, 36)]
META = {
 'com': ('COM-2023-360', 'COM(2023) 360', '''> Source: **COM(2023) 360 final**, 28 June 2023 — interinstitutional file **2023/0205 (COD)**.
> Working transcription, not an official text — verify against the authoritative document
> (EUR-Lex CELEX 52023PC0360; committed PDF under [`../../sources/commission/`](../../sources/commission/)).
> See [`../../NOTICE`](../../NOTICE).'''),
 'council': ('ST-16312-2024', 'ST 16312/24', '''> Source: **ST 16312/24**, 2 December 2024, marked LIMITE and later made public — the Council's mandate for negotiations with the
> European Parliament, agreed on 4 December 2024; interinstitutional file **2023/0205 (COD)**. A negotiating position, **not** law.
> Consolidated working transcription: additions applied, deletions removed, not an official text — verify
> against the PDF under [`../../sources/council/`](../../sources/council/).
> See [`../../NOTICE`](../../NOTICE). Base text: [`../commission/`](../commission/).
> The document prints footnote numbers but not the footnotes; the numbers are kept as `[fn N]`.'''),
 'ep': ('A9-0183-2024', 'A9-0183/2024', '''> Source: **A9-0183/2024**, report of the ECON committee, 30 April 2024 — interinstitutional file **2023/0205 (COD)**.
> The Parliament's negotiating position since December 2024, **not** law. The report prints the consolidated text: `▌` marks a place where
> the committee deleted words; its bold italics for new words are not reproduced.
> Working transcription, not an official text — verify against the PDF under [`../../sources/parliament/`](../../sources/parliament/).
> See [`../../NOTICE`](../../NOTICE). Base text: [`../commission/`](../commission/).''')}
STEM, NAME, HEAD = META[a.kind]
fix = lambda t: re.sub(r'\[\^(\d+)\]', r'[fn \1]', t).strip()

# 1. one list of (kind, marker, text) for the three sources
P = []
if a.kind == 'com':
    LV = {'li ManualNumPar1': 0, 'li Point0': 1, 'li Point1': 1, 'li Point2': 2, 'li Bullet0': 1}
    for b in D['blocks']:
        k = 'head' if b['cls'] in ('SectionTitle', 'Titrearticle') else 'p'
        t = fix(b['text'])
        if re.fullmatch(r'Article 16', t): k = 'head'
        elif P and P[-1]['t'] == 'Article 16' and P[-1]['k'] == 'head': P[-1]['t'] += '\n' + t; continue
        elif P and P[-1]['t'] == 'TITLE VIII': P[-1]['t'] += '\n' + t; continue
        P.append({'k': k, 'n': b['num'] or '', 't': t, 'cls': b['cls'], 'lv': LV.get(b['cls'])})
    FN = D['notes']
else:
    key = 'c' if a.kind == 'council' else 'centred'
    for i, q in enumerate(D['paras']):
        t = fix(q['text']); n = q.get('num', '').replace(' ', '')
        if a.kind == 'council':
            if q['status'] == 'deleted':
                if str(i) in N.get('_deleted', {}): P.append({'k': 'del', 'n': '', 't': N['_deleted'][str(i)]})
                continue
            m = re.match(r'(\(\d{1,3}[a-z]{0,2}(?: NEW)?\)|\d{1,2}[a-z]{0,2}(?:\.|(?= Where))|\([a-z]{1,4}\d?\)|\(vi a\)|[a-z]\)|[ivx]{1,4}[.)]|[ivx]{1,4}\))\s*', t) if not q[key] else None
            if m: n, t = m[1], t[m.end():]
        P.append({'k': 'head' if q[key] else 'p', 'n': n, 't': t, 'x': q['x'], 'st': q.get('status')})
        # the mandate runs roman points i. to ix. of Article 2(3) on in one paragraph
        if a.kind == 'council' and re.search(r'; (and )?[ivx]+\. (to|where) ', t):
            parts = re.split(r'(?<=;) (?=[ivx]+\. (?:to|where) )', t); P[-1]['t'] = parts[0]
            for x in parts[1:]: P.append({'k': 'p', 'n': x.split(' ', 1)[0], 't': x.split(' ', 1)[1], 'x': q['x'], 'st': q.get('status')})
    # a reference such as "points" / "(a) to (d)" that the line break cut in two
    J = []
    for q in P:
        if J and q['k'] == 'p' and J[-1]['k'] == 'p' and q['n'] and re.search(r'(points?|Article|\bto|[^;:,] and)$', J[-1]['t']) and not re.search(r'[;:,] (and|or)$', J[-1]['t']):
            J[-1]['t'] = ' '.join(x for x in (J[-1]['t'], q['n'], q['t']) if x); continue
        J.append(q)
    P = J
    FN = {f['num']: f['text'] for f in D.get('foot', []) if 'num' in f}

# 2. headings: TITLE and Article on one or two lines
def head(t):
    m = re.match(r'(TITLE [IVX]+)\s*(.*)', t, re.S)
    if m: return 'title', m[1], ' '.join(m[2].split())
    m = re.match(r'Article (\d+[a-z]*)\s*(.*)', t, re.S)
    if m: return 'art', m[1], ' '.join(m[2].split())
U = []; sect = 'pre'
for q in P:
    if q['k'] == 'head' or (q['k'] == 'p' and re.fullmatch(r'Article \d+[a-z]*', q['t'])):
        h = head(q['t'])
        if h: U.append((h[0], h[1], h[2], q)); sect = 'body'; continue
        if U and U[-1][0] in ('art', 'title') and not U[-1][2]: U[-1] = U[-1][:2] + (' '.join(q['t'].split()), q); continue
    if q['k'] == 'p' and U and U[-1][0] == 'art' and not U[-1][2]: U[-1] = U[-1][:2] + (q['t'], q); continue
    U.append(('line', '', '', q))

ROMDOT = re.compile(r'[ivx]+\.')
ROM = 'i ii iii iv v vi vii viii ix x xi xii xiii'.split()
def level(n, st):
    """0 = numbered paragraph, 1 = point, 2 = sub-point; st remembers the running roman count and the line before"""
    if re.fullmatch(r'-?\d+[a-z]*\.?', n): return 0
    if re.fullmatch(r'\(\d+[a-z]*\)', n) or ROMDOT.fullmatch(n): return 2 if ROMDOT.fullmatch(n) and st.get('p') and not st.get('dot1') else 1
    k = n.strip('().').replace(' ', ''); base = re.match(r'([ivx]+)[a-z]?$', k)
    if base and base[1] in ROM:
        j = ROM.index(base[1])
        if (j == 0 and st.get('colon') and k == 'i') or ('r' in st and st['r'] <= j <= st['r'] + 2): st['r'] = j; return 2
    return 1
def emit(q, st):
    n, t = q['n'], re.sub(r'\*', r'\\*', ' '.join(q['t'].split()))
    if q['k'] == 'del': return [t if t.startswith('[') else '   - ' + t, '']
    colon = t.endswith(':'); lv = None
    if n:
        lv = q.get('lv') if q.get('lv') is not None else level(n, st)
        if lv == 0: st.clear()
        if lv == 1 and ROMDOT.fullmatch(n) and not st.get('p'): st['dot1'] = 1
        if lv == 2:                                         # no open point above: a deeper indent would render as code
            if not st.get('p'): st['shift'] = 1
            lv -= st.get('shift', 0)
        elif lv == 1: st.pop('shift', 0)
    st['colon'] = colon; st['p'] = bool(lv)
    if not n: return [t, '']
    return [f'{n} {t}' if not lv else '   ' * lv + f'- {n} {t}', '']
def write(slug, title, L):
    body = '\n'.join(L).rstrip()
    refs = list(dict.fromkeys(re.findall(r'\[fn (\d+)\]', body)))
    if FN and refs: body += '\n\n## Footnotes\n\n' + '\n'.join(f'- [fn {r}] ' + FN[r].replace('*', r'\*') for r in refs)
    body = re.sub(r'(\n   +- [^\n]*)\n\n(?=   +- )', r'\1\n', body); body = re.sub(r'(\n   +- [^\n]*)\n\n(?=   +- )', r'\1\n', body)
    open(os.path.join(a.out, f'{STEM}_{slug}.md'), 'w').write(f'# {NAME} — {title}\n\n{HEAD}\n\n{body}\n')

# 3. memorandum and recitals
def recitals(us):
    L = []
    for _, _, _, q in us:
        t = ' '.join(q['t'].split()); n = q['n']; m = re.fullmatch(r'\((\d+[a-z]*)(?: NEW)?\)', n)
        if m:
            tail = ''
            if t.endswith('HAVE ADOPTED THIS REGULATION:'): t = t[:-29].strip(); tail = 'HAVE ADOPTED THIS REGULATION:'
            L += [f'### <a id="recital-{m[1]}"></a>Recital {n}', '']
            if a.kind == 'council' and q.get('st') == 'new': L += [f'▸ *New in {NAME}.*', '']
            if a.kind == 'council' and q.get('st') == 'amended': L += ['▸ *Changed against the Commission proposal.*', '']
            if a.kind == 'ep' and m[1] in ('9a', '12a', '16a'): L += [f'▸ *New in {NAME}.*', '']
            L += [t.replace('*', r'\*'), ''] + ([tail, ''] if tail else [])
        elif n: L += [f'   - {n} {t}', '']
        else: L += [t.replace('*', r'\*'), '']
    return L
first = next(i for i, u in enumerate(U) if u[0] == 'title')
pre, body = U[:first], U[first:]
if a.kind == 'com':
    s = next(i for i, u in enumerate(pre) if u[3]['cls'] == 'Rfrenceinterinstitutionnelle' and i > 10)
    mem, pre = pre[:s], pre[s + 1:]
    L = []
    for _, _, _, q in mem:
        c, t, n = q['cls'], ' '.join(q['t'].split()), q['n']
        if c == 'li ManualHeading1': L += [f'## {n} {t}', '']
        elif c == 'li ManualHeading2': L += [f'### {t}', '']
        elif c == 'li Bullet0': L += [f'- {t}', '']
        elif c == 'Exposdesmotifstitre': L += [f'**{t}**', '']
        elif n: L += [f'- {n} {t}', '']
        else: L += [t.replace('*', r'\*'), '']
    write('memorandum', 'explanatory memorandum', L)
write('recitals', 'title, citations and recitals', recitals(pre))

# 4. articles per slice
cur = None; L = []; st = {}; seen = []
def slot(n): return next(s for s in SLICES if s[2] <= int(re.match(r'\d+', n)[0]) <= s[3])
pend = []
for k, n, t, q in body:
    if k == 'title': pend = [f'## {n} — {t}', '']; continue
    if k == 'art':
        s = slot(n)
        if s != cur:
            if cur: write(cur[0], cur[1], L)
            cur, L = s, []
        if a.kind != 'com' and n == '14': L += ['### <a id="article-13"></a>Article 13 — Legal representatives', '', f'[DELETED in {NAME}]', '']
        L += pend + [f'### <a id="article-{n}"></a>Article {n} — {t}', '']; pend = []; st = {}; seen.append(n)
        if n in N: L += [f'▸ *{N[n]}*', '']
        continue
    L += emit(q, st)
write(cur[0], cur[1], L)
print(NAME, len(seen), 'articles:', ' '.join(seen))
