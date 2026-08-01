# -*- coding: utf-8 -*-
import json, os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

ROOT = r'C:\Users\sam09\AppData\Local\Temp\opencode'
CROPS = os.path.join(ROOT, 'crops')
OUT = os.path.join(r'C:\Users\sam09\OneDrive\文件\AiAgent\Jhigh', '國中會考數學幾何試題_109_115.pptx')

PAPERS = [
    dict(tag='109', title='109年國中教育會考', note='109 年（選擇題第 1~26 題、非選擇題）',
         geo=[('choice',5),('choice',9),('choice',12),('choice',15),('choice',17),
              ('choice',19),('choice',20),('choice',21),('choice',22),('choice',24),
              ('choice',26),('essay',2)]),
    dict(tag='110', title='110年國中教育會考', note='110 年',
         geo=[('choice',1),('choice',4),('choice',10),('choice',15),('choice',17),
              ('choice',19),('choice',21),('choice',23),('choice',25),('choice',26)]),
    dict(tag='111', title='111年國中教育會考', note='111 年',
         geo=[('choice',4),('choice',7),('choice',13),('choice',15),('choice',16),
              ('choice',17),('choice',19),('choice',20),('choice',21),('choice',23)]),
    dict(tag='111c', title='111年參考試題本', note='111 年參考試題本',
         geo=[('choice',1),('choice',7),('choice',8),('choice',12),('choice',13),
              ('choice',18),('choice',23),('essay',2)]),
    dict(tag='112', title='112年國中教育會考', note='112 年',
         geo=[('choice',3),('choice',7),('choice',8),('choice',13),('choice',14),
              ('choice',17),('choice',19),('choice',20),('choice',22),('choice',23),
              ('essay',2)]),
    dict(tag='113', title='113年國中教育會考', note='113 年',
         geo=[('choice',2),('choice',4),('choice',7),('choice',17),('choice',18),
              ('choice',20),('choice',21),('choice',22),('choice',23),('essay',2)]),
    dict(tag='114', title='114年國中教育會考', note='114 年',
         geo=[('choice',3),('choice',5),('choice',6),('choice',12),('choice',16),
              ('choice',17),('choice',20),('choice',22),('choice',23)]),
    dict(tag='115', title='115年國中教育會考', note='115 年',
         geo=[('choice',2),('choice',8),('choice',12),('choice',13),('choice',15),
              ('choice',16),('choice',18),('choice',19),('choice',21),('choice',22),
              ('essay',2)]),
]

with open(os.path.join(ROOT, 'math_answers.json'), encoding='utf-8') as fp:
    ANSWERS = json.load(fp)

ESSAY_ANSWERS = {
    '109': '(1) ∠AO₁F = 120°\n(2) 反光區域面積 = 540 + 4π − 12√3（平方單位）',
    '111c': '限高桿新位置應位於坡道 A 點正上方 √3.6 公尺（約 1.9 公尺）',
    '112': '(1) 正八邊形一個內角 = 135°\n(2) 無法套住半徑 8 公分的花瓶',
    '113': '(1) GF = 30 公分\n(2) CD 較 AB 長',
    '115': '(1) ∠CDE = 120°\n(2) 正六邊形邊長 = 30 + 120√3 公分',
}

SEC_NAME = {'choice': '選擇題', 'essay': '非選擇題'}

C_MAIN = RGBColor(0x1F, 0x3B, 0x63)
C_ACCENT = RGBColor(0xC0, 0x39, 0x2B)
C_TEXT = RGBColor(0x20, 0x20, 0x20)
C_LIGHT = RGBColor(0xF2, 0xF4, 0xF8)

FONT = 'Microsoft JhengHei'


def set_run(run, text, size=18, bold=False, color=C_TEXT, font=FONT):
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = rPr.makeelement(qn('a:ea'), {})
        rPr.append(ea)
    ea.set('typeface', font)


def add_text(slide, l, t, w, h, lines, size=18, bold=False, color=C_TEXT,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.0):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Pt(6)
    tf.margin_top = tf.margin_bottom = Pt(4)
    if isinstance(lines, str):
        lines = [lines]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        set_run(p.add_run(), ln, size=size, bold=bold, color=color)
    return tb


def add_rect(slide, l, t, w, h, fill=C_LIGHT, line=None):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
    shp.shadow.inherit = False
    return shp


def add_title_bar(slide, text, sub=None):
    add_rect(slide, 0, 0, 13.333, 1.0, fill=C_MAIN)
    add_text(slide, 0.5, 0.14, 12.3, 0.7, text, size=26, bold=True, color=RGBColor(255, 255, 255),
             anchor=MSO_ANCHOR.MIDDLE)
    if sub:
        add_text(slide, 0.5, 0.95, 12.3, 0.35, sub, size=13, color=RGBColor(0xD0, 0xD8, 0xE8))


def add_footer(slide, page, total):
    add_text(slide, 12.3, 7.08, 0.9, 0.3, f'{page} / {total}', size=10,
             color=RGBColor(0x90, 0x90, 0x90), align=PP_ALIGN.RIGHT)


def add_image_fit(slide, path, cx, cy, maxw, maxh):
    im = Image.open(path)
    w, h = im.size
    scale = min(maxw / w, maxh / h)
    w2, h2 = w * scale, h * scale
    left, top = cx - w2 / 2, cy - h2 / 2
    pic = slide.shapes.add_picture(path, Inches(left), Inches(top), Inches(w2), Inches(h2))
    return pic


prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]

total_slides = 1 + sum(1 + len(p['geo']) for p in PAPERS) + 1 + len(PAPERS)
# title + per paper (1 divider + questions) + answer divider + answer slides
page_no = 0


def next_page():
    global page_no
    page_no += 1
    return page_no


# ---------- title slide ----------
s = prs.slides.add_slide(blank)
add_rect(s, 0, 0, 13.333, 7.5, fill=C_MAIN)
add_text(s, 0.8, 2.1, 11.7, 1.6, '國中教育會考數學科\n歷屆幾何試題整理', size=44, bold=True,
         color=RGBColor(255, 255, 255), align=PP_ALIGN.CENTER, spacing=1.2)
add_text(s, 0.8, 4.2, 11.7, 0.6, '涵蓋 109–115 年（含 111 年參考試題本）幾何相關選擇題與非選擇題',
         size=20, color=RGBColor(0xD0, 0xD8, 0xE8), align=PP_ALIGN.CENTER)
add_text(s, 0.8, 6.3, 11.7, 0.5, '出處：國中教育會考心測中心歷屆試題（cap.rcpet.edu.tw）', size=14,
         color=RGBColor(0xA0, 0xB0, 0xC8), align=PP_ALIGN.CENTER)
next_page()

# ---------- question slides ----------
for paper in PAPERS:
    # divider
    s = prs.slides.add_slide(blank)
    add_rect(s, 0, 0, 13.333, 7.5, fill=C_LIGHT)
    add_text(s, 0.8, 3.0, 11.7, 1.2, paper['title'], size=48, bold=True, color=C_MAIN,
             align=PP_ALIGN.CENTER)
    add_text(s, 0.8, 4.3, 11.7, 0.6, paper['note'] + '　幾何相關題目', size=18,
             color=C_ACCENT, align=PP_ALIGN.CENTER)
    add_footer(s, next_page(), total_slides)

    items = sorted(paper['geo'])
    for sec, qno in items:
        s = prs.slides.add_slide(blank)
        add_title_bar(s, f"{paper['title']}　·　{SEC_NAME[sec]}　第 {qno} 題")
        img = os.path.join(CROPS, f"{paper['tag']}_{sec}_{qno}.png")
        if os.path.exists(img):
            add_image_fit(s, img, 6.667, 4.35, 12.3, 5.55)
        else:
            add_text(s, 5.0, 3.5, 3.3, 0.6, '(缺少圖片)', size=16, color=C_ACCENT)
        add_footer(s, next_page(), total_slides)

# ---------- answer section ----------
s = prs.slides.add_slide(blank)
add_rect(s, 0, 0, 13.333, 7.5, fill=C_LIGHT)
add_text(s, 0.8, 2.9, 11.7, 1.2, '參考答案', size=48, bold=True, color=C_MAIN, align=PP_ALIGN.CENTER)
add_text(s, 0.8, 4.3, 11.7, 0.6, '答案取自心測中心各年度官方參考答案，非選擇題另附參考答案要點',
         size=16, color=C_ACCENT, align=PP_ALIGN.CENTER)
add_footer(s, next_page(), total_slides)

for paper in PAPERS:
    s = prs.slides.add_slide(blank)
    add_title_bar(s, f"{paper['title']}　·　參考答案")
    items = sorted(paper['geo'])
    choice_items = [(q, ANSWERS[paper['tag']].get(str(q), '？')) for sec, q in items if sec == 'choice']
    essay_items = [q for sec, q in items if sec == 'essay']

    lines = []
    row = []
    for q, a in choice_items:
        row.append(f'第{q}題 ({a})')
        if len(row) == 3:
            lines.append('　　'.join(row))
            row = []
    if row:
        lines.append('　　'.join(row))
    body = '\n'.join(lines) if lines else '（本年份無選擇題收錄）'
    add_text(s, 0.7, 1.5, 12.0, 0.6, '選擇題（題號 (答案)）：', size=17, bold=True, color=C_MAIN)
    add_text(s, 0.7, 2.15, 12.0, 1.2, body, size=18, color=C_TEXT, spacing=1.35)

    if essay_items:
        add_text(s, 0.7, 3.7, 12.0, 0.5, '非選擇題：', size=17, bold=True, color=C_MAIN)
        ea = ESSAY_ANSWERS.get(paper['tag'], '（請參閱官方評分指引）')
        add_rect(s, 0.7, 4.3, 11.9, 2.2, fill=C_LIGHT)
        add_text(s, 0.9, 4.5, 11.5, 1.9, '第2題　' + ea, size=16, color=C_TEXT, spacing=1.3)
    add_footer(s, next_page(), total_slides)

prs.save(OUT)
print('saved', OUT)
print('slides', len(prs.slides.__iter__.__self__._sldIdLst))
