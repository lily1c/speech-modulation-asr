import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

NAVY = RGBColor(15, 39, 71)
BLUE = RGBColor(0, 102, 178)
SLATE = RGBColor(51, 65, 85)
LIGHT_BG = RGBColor(244, 247, 250)
WHITE = RGBColor(255, 255, 255)
AMBER_BG = RGBColor(255, 248, 225)
AMBER_TXT = RGBColor(146, 64, 14)

def init_prs():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs

def add_title_slide(prs, title, sub):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = NAVY
    tb = s.shapes.add_textbox(Inches(0.9), Inches(1.6), Inches(11.5), Inches(3.8)).text_frame
    tb.word_wrap = True
    p1 = tb.paragraphs[0]
    p1.text, p1.font.size, p1.font.bold, p1.font.color.rgb = title, Pt(34), True, WHITE
    p2 = tb.add_paragraph()
    p2.text, p2.font.size, p2.font.color.rgb = "\n" + sub, Pt(16), RGBColor(186, 230, 253)

def new_slide(prs, num, title, sub="", tag="EGR-4164 Communication Systems", cite=""):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = LIGHT_BG
    bar = s.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    p = s.shapes.add_textbox(Inches(0.6), Inches(0.28), Inches(9.5), Inches(0.55)).text_frame.paragraphs[0]
    p.text, p.font.size, p.font.bold, p.font.color.rgb = title, Pt(24), True, NAVY

    pt = s.shapes.add_textbox(Inches(9.8), Inches(0.32), Inches(2.9), Inches(0.4)).text_frame.paragraphs[0]
    pt.text, pt.font.size, pt.font.bold, pt.font.color.rgb = tag, Pt(11), True, BLUE

    if sub:
        ps = s.shapes.add_textbox(Inches(0.6), Inches(0.82), Inches(12.1), Inches(0.4)).text_frame.paragraphs[0]
        ps.text, ps.font.size, ps.font.color.rgb = sub, Pt(13), SLATE

    pf = s.shapes.add_textbox(Inches(0.6), Inches(7.05), Inches(10.8), Inches(0.35)).text_frame.paragraphs[0]
    pf.text, pf.font.size, pf.font.color.rgb = cite, Pt(9.5), SLATE

    pn = s.shapes.add_textbox(Inches(12.0), Inches(7.05), Inches(0.75), Inches(0.35)).text_frame.paragraphs[0]
    pn.text, pn.font.size, pn.font.bold, pn.font.color.rgb = f"{num} / 30", Pt(10), True, NAVY
    return s

def card(s, l, t, w, h, head, bullets):
    box = s.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = WHITE
    box.line.color.rgb = BLUE
    tf = s.shapes.add_textbox(Inches(l+0.18), Inches(t+0.12), Inches(w-0.36), Inches(h-0.24)).text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text, p0.font.size, p0.font.bold, p0.font.color.rgb = head, Pt(15), True, NAVY
    for b in bullets:
        p = tf.add_paragraph()
        p.text, p.font.size, p.font.color.rgb = f"• {b}", Pt(12.5), SLATE

def slot(s, l, t, w, h, label, img=None):
    if img and os.path.exists(img):
        pic = s.shapes.add_picture(img, Inches(l), Inches(t))
        nat_w = pic.width / 914400.0
        nat_h = pic.height / 914400.0
        scale = min(w / nat_w, h / nat_h)
        new_w, new_h = nat_w * scale, nat_h * scale
        pic.width = Inches(new_w)
        pic.height = Inches(new_h)
        pic.left = Inches(l + (w - new_w) / 2.0)
        pic.top = Inches(t + (h - new_h) / 2.0)
        return
    box = s.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = AMBER_BG
    box.line.color.rgb = AMBER_TXT
    tf = s.shapes.add_textbox(Inches(l+0.2), Inches(t+h/2-0.35), Inches(w-0.4), Inches(0.7)).text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text, p.font.size, p.font.bold, p.font.color.rgb = label, Pt(13), True, AMBER_TXT

def table(s, l, t, w, h, data):
    tbl = s.shapes.add_table(len(data), len(data[0]), Inches(l), Inches(t), Inches(w), Inches(h)).table
    for r, row in enumerate(data):
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.text = str(val)
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if r == 0 else (WHITE if r % 2 == 1 else LIGHT_BG)
            p = cell.text_frame.paragraphs[0]
            p.font.size, p.font.bold = Pt(11.5), (r == 0 or c == 0)
            p.font.color.rgb = WHITE if r == 0 else SLATE
