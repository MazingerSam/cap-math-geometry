import fitz, os, re, io
from PIL import Image

os.chdir(r'C:\Users\sam09\OneDrive\文件\AiAgent\Jhigh')
OUTDIR = r'C:\Users\sam09\AppData\Local\Temp\opencode\crops'
os.makedirs(OUTDIR, exist_ok=True)

PAPERS = [
    dict(tag='109', file='109年國中教育會考數學科.pdf', label='109年國中教育會考',
         geo=[('choice',5),('choice',9),('choice',12),('choice',15),('choice',17),
              ('choice',19),('choice',20),('choice',21),('choice',22),('choice',24),
              ('choice',26),('essay',2)]),
    dict(tag='110', file='110年國中教育會考數學科.pdf', label='110年國中教育會考',
         geo=[('choice',1),('choice',4),('choice',10),('choice',15),('choice',17),
              ('choice',19),('choice',21),('choice',23),('choice',25),('choice',26)]),
    dict(tag='111', file='111年國中教育會考數學科.pdf', label='111年國中教育會考',
         geo=[('choice',4),('choice',7),('choice',13),('choice',15),('choice',16),
              ('choice',17),('choice',19),('choice',20),('choice',21),('choice',23)]),
    dict(tag='111c', file='111年參考試題本數學科.pdf', label='111年參考試題本',
         geo=[('choice',1),('choice',7),('choice',8),('choice',12),('choice',13),
              ('choice',18),('choice',23),('essay',2)]),
    dict(tag='112', file='112年國中教育會考數學科.pdf', label='112年國中教育會考',
         geo=[('choice',3),('choice',7),('choice',8),('choice',13),('choice',14),
              ('choice',17),('choice',19),('choice',20),('choice',22),('choice',23),
              ('essay',2)]),
    dict(tag='113', file='113年國中教育會考數學科.pdf', label='113年國中教育會考',
         geo=[('choice',2),('choice',4),('choice',7),('choice',17),('choice',18),
              ('choice',20),('choice',21),('choice',22),('choice',23),('essay',2)]),
    dict(tag='114', file='114年國中教育會考數學科.pdf', label='114年國中教育會考',
         geo=[('choice',3),('choice',5),('choice',6),('choice',12),('choice',16),
              ('choice',17),('choice',20),('choice',22),('choice',23)]),
    dict(tag='115', file='115年國中教育會考數學科.pdf', label='115年國中教育會考',
         geo=[('choice',2),('choice',8),('choice',12),('choice',13),('choice',15),
              ('choice',16),('choice',18),('choice',19),('choice',21),('choice',22),
              ('essay',2)]),
]

QSTART = re.compile(r'^(\d+)\.\s')
PAD = 6
ARTIFACT = re.compile(r'^(請翻頁繼續作答|\d+)$')

def page_lines(page):
    """return list of (bbox, text) lines for the page"""
    lines = []
    for blk in page.get_text('dict')['blocks']:
        if blk.get('type', 0) != 0:
            continue
        for ln in blk.get('lines', []):
            text = ''.join(sp['text'] for sp in ln['spans'])
            if text.strip():
                lines.append((fitz.Rect(ln['bbox']), text))
    return lines

def detect_questions(doc):
    res = []
    choice_hdr = essay_hdr = None
    for pno in range(len(doc)):
        page = doc[pno]
        lines = page_lines(page)
        # real section headers sit at the top of a test page (y < 80);
        # cover/instruction pages mention them deeper in the page
        for bb, txt in lines:
            if bb.y0 >= 80:
                continue
            if '第一部分' in txt and '選擇題' in txt:
                choice_hdr = (pno, bb.y0)
            if '第二部分' in txt and '非選擇題' in txt:
                essay_hdr = (pno, bb.y0)
        for bb, txt in lines:
            # skip page header/footer (page numbers / 請翻頁) at top or bottom margins
            if bb.y0 < 45 or bb.y0 > page.rect.height - 30:
                continue
            if bb.x0 > 95:
                continue
            if ARTIFACT.match(txt.strip()):
                continue
            m = QSTART.match(txt)
            if not m:
                continue
            if choice_hdr is None:
                continue  # before the real 第一部分 header: cover/declaration text
            if essay_hdr is None or (pno, bb.y0) < essay_hdr:
                sec = 'choice'
            else:
                sec = 'essay'
            res.append({'section': sec, 'qnum': int(m.group(1)),
                        'page': pno, 'y0': bb.y0})
    return res

def page_content_bottom(page):
    ys = []
    for bb, txt in page_lines(page):
        if not ARTIFACT.match(txt.strip()):
            ys.append(bb.y1)
    for d in page.get_drawings():
        ys.append(d['rect'].y1)
    for img in page.get_image_info():
        ys.append(img['bbox'][3])
    return max(ys) if ys else page.rect.height

def elements_in(page, y_lo, y_hi):
    rects = []
    for bb, txt in page_lines(page):
        if txt.strip() and not ARTIFACT.match(txt.strip()) and bb.y0 < y_hi - 4 and bb.y1 > y_lo:
            rects.append(bb)
    for d in page.get_drawings():
        r = d['rect']
        if r.y0 < y_hi and r.y1 > y_lo:
            rects.append(r)
    for img in page.get_image_info():
        bb = img['bbox']
        if bb[1] < y_hi and bb[3] > y_lo:
            rects.append(fitz.Rect(bb))
    return rects

def union_rect(rects, page):
    if not rects:
        return None
    x0 = min(r.x0 for r in rects); y0 = min(r.y0 for r in rects)
    x1 = max(r.x1 for r in rects); y1 = max(r.y1 for r in rects)
    x0 = max(0, x0 - PAD); y0 = max(0, y0 - PAD)
    x1 = min(page.rect.width, x1 + PAD); y1 = min(page.rect.height, y1 + PAD)
    return fitz.Rect(x0, y0, x1, y1)

def render_clip(page, rect, zoom=2.5, whiten_artifacts=True):
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=rect)
    img = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
    if whiten_artifacts:
        for bb, txt in page_lines(page):
            if not ARTIFACT.match(txt.strip()):
                continue
            if bb.x0 >= rect.x0 and bb.x1 <= rect.x1 and bb.y0 >= rect.y0 and bb.y1 <= rect.y1:
                x0 = int((bb.x0 - rect.x0) * zoom); y0 = int((bb.y0 - rect.y0) * zoom)
                x1 = int((bb.x1 - rect.x0) * zoom); y1 = int((bb.y1 - rect.y0) * zoom)
                img.paste((255, 255, 255), (x0, y0, x1, y1))
    return img

def crop_question(doc, entry, next_entry, info):
    page = doc[entry['page']]
    pbottom = page_content_bottom(page)
    if next_entry and next_entry['page'] == entry['page']:
        rects = elements_in(page, entry['y0'], next_entry['y0'])
        rect = union_rect(rects, page)
        if rect is None:
            rect = fitz.Rect(60, entry['y0'], 550, min(entry['y0']+200, pbottom))
        info['rect'] = tuple(round(v,1) for v in rect)
        info['text'] = page.get_text(clip=rect).strip().replace('\n',' | ')[:90]
        return render_clip(page, rect)
    # last question on page (or essay Q2): crop to page bottom, plus continuation pages
    rects = elements_in(page, entry['y0'], pbottom)
    rect = union_rect(rects, page)
    if rect is None:
        rect = fitz.Rect(60, entry['y0'], 550, min(entry['y0']+300, pbottom))
    info['rect'] = tuple(round(v,1) for v in rect)
    info['text'] = page.get_text(clip=rect).strip().replace('\n',' | ')[:90]
    imgs = [render_clip(page, rect)]
    cur = entry['page'] + 1
    while cur < len(doc):
        pg = doc[cur]
        txt = pg.get_text()
        if '參考公式' in txt:
            break
        if next_entry and next_entry['page'] == cur:
            break
        pb = page_content_bottom(pg)
        r = union_rect(elements_in(pg, 0, pb), pg)
        if r is not None:
            imgs.append(render_clip(pg, r))
        cur += 1
    if len(imgs) == 1:
        return imgs[0]
    w = max(i.width for i in imgs)
    h = sum(i.height for i in imgs) + 10 * (len(imgs) - 1)
    canvas = Image.new('RGB', (w, h), 'white')
    y = 0
    for i in imgs:
        canvas.paste(i, (0, y))
        y += i.height + 10
    return canvas

def main():
    for paper in PAPERS:
        doc = fitz.open(paper['file'])
        starts = detect_questions(doc)
        for (sec, qn) in paper['geo']:
            idx = None
            for i, s in enumerate(starts):
                if s['section'] == sec and s['qnum'] == qn:
                    idx = i
                    break
            if idx is None:
                print('MISSING', paper['tag'], sec, qn)
                continue
            entry = starts[idx]
            next_entry = starts[idx+1] if idx+1 < len(starts) else None
            info = {}
            img = crop_question(doc, entry, next_entry, info)
            fname = f"{paper['tag']}_{sec}_{qn}.png"
            img.save(os.path.join(OUTDIR, fname))
            print(paper['tag'], sec, qn, 'page', entry['page']+1, 'img', img.size, 'rect', info.get('rect'))
            print('   text:', info.get('text', ''))
        doc.close()

main()
