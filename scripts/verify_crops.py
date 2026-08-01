import fitz, os, re
os.chdir(r'C:\Users\sam09\OneDrive\文件\AiAgent\Jhigh')

papers = {
 '109':'109年國中教育會考數學科.pdf','110':'110年國中教育會考數學科.pdf',
 '111':'111年國中教育會考數學科.pdf','111c':'111年參考試題本數學科.pdf',
 '112':'112年國中教育會考數學科.pdf','113':'113年國中教育會考數學科.pdf',
 '114':'114年國中教育會考數學科.pdf','115':'115年國中教育會考數學科.pdf'}
geo = {
 '109':[('choice',5),('choice',9),('choice',12),('choice',15),('choice',17),('choice',19),('choice',20),('choice',21),('choice',22),('choice',24),('choice',26),('essay',2)],
 '110':[('choice',1),('choice',4),('choice',10),('choice',15),('choice',17),('choice',19),('choice',21),('choice',23),('choice',25),('choice',26)],
 '111':[('choice',4),('choice',7),('choice',13),('choice',15),('choice',16),('choice',17),('choice',19),('choice',20),('choice',21),('choice',23)],
 '111c':[('choice',1),('choice',7),('choice',8),('choice',12),('choice',13),('choice',18),('choice',23),('essay',2)],
 '112':[('choice',3),('choice',7),('choice',8),('choice',13),('choice',14),('choice',17),('choice',19),('choice',20),('choice',22),('choice',23),('essay',2)],
 '113':[('choice',2),('choice',4),('choice',7),('choice',17),('choice',18),('choice',20),('choice',21),('choice',22),('choice',23),('essay',2)],
 '114':[('choice',3),('choice',5),('choice',6),('choice',12),('choice',16),('choice',17),('choice',20),('choice',22),('choice',23)],
 '115':[('choice',2),('choice',8),('choice',12),('choice',13),('choice',15),('choice',16),('choice',18),('choice',19),('choice',21),('choice',22),('essay',2)]}

QSTART = re.compile(r'^(\d+)\.\s')
ARTIFACT = re.compile(r'^(請翻頁繼續作答|\d+)$')

def page_lines(page):
    lines=[]
    for blk in page.get_text('dict')['blocks']:
        if blk.get('type',0)!=0: continue
        for ln in blk.get('lines',[]):
            t=''.join(sp['text'] for sp in ln['spans'])
            if t.strip(): lines.append((fitz.Rect(ln['bbox']),t))
    return lines

def detect(doc):
    res=[]; ch=eh=None
    for pno in range(len(doc)):
        page=doc[pno]; lines=page_lines(page)
        for bb,txt in lines:
            if bb.y0>=80: continue
            if '第一部分' in txt and '選擇題' in txt: ch=(pno,bb.y0)
            if '第二部分' in txt and '非選擇題' in txt: eh=(pno,bb.y0)
        for bb,txt in lines:
            if bb.y0<45 or bb.y0>page.rect.height-30: continue
            if bb.x0>95: continue
            if ARTIFACT.match(txt.strip()): continue
            m=QSTART.match(txt)
            if not m: continue
            if ch is None: continue
            sec='essay' if (eh is not None and (pno,bb.y0)>=eh) else 'choice'
            res.append({'section':sec,'qnum':int(m.group(1)),'page':pno,'y0':bb.y0})
    return res

def drawings_in(page, y_lo, y_hi):
    ds=[]
    for d in page.get_drawings():
        r=d['rect']
        if r.y0 < y_hi and r.y1 > y_lo: ds.append(r)
    return ds

for tag in ['109','110','111','111c','112','113','114','115']:
    doc=fitz.open(papers[tag])
    starts=detect(doc)
    bykey={ (s['section'],s['qnum']):s for s in starts }
    for sec,qn in geo[tag]:
        if (sec,qn) not in bykey:
            print('MISSING',tag,sec,qn); continue
        e=bykey[(sec,qn)]
        page=doc[e['page']]
        # find next start on same page
        nxt=None
        for s in starts:
            if s['page']==e['page'] and s['y0']>e['y0']+1:
                nxt=s; break
        y_hi = nxt['y0'] if nxt else page.rect.height
        ds=drawings_in(page, e['y0'], y_hi)
        # check crop rect (same algorithm as extract.py)
        rects=[]
        for bb,txt in page_lines(page):
            if txt.strip() and not ARTIFACT.match(txt.strip()) and bb.y0 < y_hi-4 and bb.y1 > e['y0']: rects.append(bb)
        rects += ds
        if not rects:
            print('NO ELEMENTS',tag,sec,qn); continue
        x0=min(r.x0 for r in rects); y0=min(r.y0 for r in rects)
        x1=max(r.x1 for r in rects); y1=max(r.y1 for r in rects)
        crop=fitz.Rect(max(0,x0-6),max(0,y0-6),min(page.rect.width,x1+6),min(page.rect.height,y1+6))
        bad=[r for r in ds if r.x1>crop.x1+1 or r.x0<crop.x0-1 or r.y1>crop.y1+1 or r.y0<crop.y0-1]
        if bad:
            print('DRAWING OUTSIDE CROP',tag,sec,qn,'page',e['page']+1)
            for r in bad[:4]: print('   draw',tuple(round(v,1) for v in r),'crop',tuple(round(v,1) for v in crop))
    doc.close()
print('done')
