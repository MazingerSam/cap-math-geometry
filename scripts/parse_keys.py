import fitz, os, glob, json, re

def cluster_rows(words, tol=8.0):
    tokens = []
    for w in words:
        x0, y0, x1, y1, txt = w[0], w[1], w[2], w[3], w[4]
        txt = txt.strip()
        if not txt:
            continue
        tokens.append((x0, y0, txt))
    tokens.sort(key=lambda t: t[1])
    clusters = []
    for t in tokens:
        placed = False
        for c in clusters:
            if abs(t[1] - c['y']) <= tol:
                c['y'] = (c['y'] * len(c['items']) + t[1]) / (len(c['items']) + 1)
                c['items'].append((t[0], t[2]))
                placed = True
                break
        if not placed:
            clusters.append({'y': t[1], 'items': [(t[0], t[2])]})
    return clusters

d = r'C:\Users\sam09\AppData\Local\Temp\opencode\keys'
out = {}
for f in sorted(glob.glob(os.path.join(d, 'key_*.pdf'))):
    tag = os.path.basename(f).replace('key_', '').replace('.pdf', '')
    doc = fitz.open(f)
    # locate 數學 header x-position
    math_x = None
    for pno in range(len(doc)):
        page = doc[pno]
        for w in page.get_text('words'):
            if w[4].strip() == '數學':
                math_x = w[0]
                break
        if math_x is not None:
            break
    # determine letter columns from all letter tokens
    colxs = set()
    rows = []
    for pno in range(len(doc)):
        page = doc[pno]
        for c in cluster_rows(page.get_text('words')):
            items = sorted(c['items'])
            first = items[0][1]
            if not first.isdigit():
                continue
            qno = int(first)
            letters = [(x0, t) for x0, t in items if re.fullmatch(r'[A-D]', t)]
            for x0, t in letters:
                colxs.add(round(x0 / 5) * 5)
            rows.append((pno, c['y'], qno, letters))
    colxs = sorted(colxs)
    if math_x is not None and colxs:
        math_col = min(colxs, key=lambda cx: abs(cx - math_x))
    else:
        math_col = None
    answers = {}
    for pno, y, qno, letters in rows:
        hit = None
        for x0, t in letters:
            if math_col is not None and abs(round(x0 / 5) * 5 - math_col) <= 8:
                hit = t
                break
        if hit:
            answers[qno] = hit
    out[tag] = answers
    print(tag, 'math_col', math_col, json.dumps(answers, ensure_ascii=False))
    doc.close()

os.makedirs(r'C:\Users\sam09\AppData\Local\Temp\opencode', exist_ok=True)
with open(r'C:\Users\sam09\AppData\Local\Temp\opencode\math_answers.json', 'w', encoding='utf-8') as fp:
    json.dump(out, fp, ensure_ascii=False, indent=1)
