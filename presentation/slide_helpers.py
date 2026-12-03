import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

NAVY = RGBColor(15, 39, 71)
BLUE = RGBColor(0, 102, 178)
TEAL = RGBColor(15, 118, 110)
SLATE = RGBColor(51, 65, 85)
LIGHT_BG = RGBColor(244, 247, 250)
WHITE = RGBColor(255, 255, 255)
AMBER_BG = RGBColor(255, 248, 225)
AMBER_TXT = RGBColor(146, 64, 14)
DARK_CODE_BG = RGBColor(22, 33, 49)
CODE_CYAN = RGBColor(125, 211, 252)


def init_prs():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def set_notes(slide, text: str):
    if not text:
        return
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text.strip()


def add_title_slide(prs, title, sub, notes_text=""):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = NAVY
    tb = s.shapes.add_textbox(Inches(0.9), Inches(1.5), Inches(11.5), Inches(4.4)).text_frame
    tb.word_wrap = True
    p1 = tb.paragraphs[0]
    p1.text, p1.font.size, p1.font.bold, p1.font.color.rgb = title, Pt(33), True, WHITE
    p2 = tb.add_paragraph()
    p2.text, p2.font.size, p2.font.color.rgb = "\n" + sub, Pt(15.5), RGBColor(186, 230, 253)
    set_notes(s, notes_text)
    return s


def new_slide(prs, num, title, sub="", tag="EGR-4164 Communication Systems", cite="", total=35, notes_text=""):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = LIGHT_BG
    bar = s.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    p = s.shapes.add_textbox(Inches(0.6), Inches(0.24), Inches(9.4), Inches(0.52)).text_frame.paragraphs[0]
    p.text, p.font.size, p.font.bold, p.font.color.rgb = title, Pt(22.5), True, NAVY

    pt = s.shapes.add_textbox(Inches(9.9), Inches(0.28), Inches(2.85), Inches(0.4)).text_frame.paragraphs[0]
    pt.text, pt.font.size, pt.font.bold, pt.font.color.rgb = tag, Pt(10.5), True, BLUE

    if sub:
        ps = s.shapes.add_textbox(Inches(0.6), Inches(0.76), Inches(12.1), Inches(0.38)).text_frame.paragraphs[0]
        ps.text, ps.font.size, ps.font.color.rgb = sub, Pt(12.5), SLATE

    pf = s.shapes.add_textbox(Inches(0.6), Inches(7.07), Inches(11.1), Inches(0.32)).text_frame.paragraphs[0]
    pf.text, pf.font.size, pf.font.color.rgb = cite, Pt(9.5), SLATE

    pn = s.shapes.add_textbox(Inches(11.9), Inches(7.07), Inches(0.85), Inches(0.32)).text_frame.paragraphs[0]
    pn.text, pn.font.size, pn.font.bold, pn.font.color.rgb = f"{num} / {total}", Pt(10), True, NAVY
    set_notes(s, notes_text)
    return s


def card(s, l, t, w, h, head, bullets, font_pt=12.0, border_color=BLUE):
    box = s.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = WHITE
    box.line.color.rgb = border_color
    tf = s.shapes.add_textbox(Inches(l + 0.16), Inches(t + 0.10), Inches(w - 0.32), Inches(h - 0.20)).text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text, p0.font.size, p0.font.bold, p0.font.color.rgb = head, Pt(14), True, NAVY
    for b in bullets:
        p = tf.add_paragraph()
        p.space_before = Pt(3)
        if isinstance(b, tuple) and len(b) == 2:
            label, url = b
            r1 = p.add_run()
            r1.text = f"• {label}: "
            r1.font.size, r1.font.bold, r1.font.color.rgb = Pt(font_pt), True, SLATE
            r2 = p.add_run()
            r2.text = url
            r2.font.size, r2.font.underline, r2.font.color.rgb = Pt(max(9.5, font_pt - 1.5)), True, BLUE
            r2.hyperlink.address = url
        else:
            p.text, p.font.size, p.font.color.rgb = f"• {b}", Pt(font_pt), SLATE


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
    tf = s.shapes.add_textbox(Inches(l + 0.2), Inches(t + h / 2 - 0.35), Inches(w - 0.4), Inches(0.7)).text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text, p.font.size, p.font.bold, p.font.color.rgb = label, Pt(12.5), True, AMBER_TXT


def video_demo_box(s, l, t, w, h, heading, cmd, steps):
    """Render a clean video-embed drop zone paired with exact GNU Radio command & walkthrough."""
    # Left/Top Video Drop Frame
    vbox = s.shapes.add_shape(1, Inches(l), Inches(t), Inches(w * 0.56), Inches(h))
    vbox.fill.solid()
    vbox.fill.fore_color.rgb = DARK_CODE_BG
    vbox.line.color.rgb = BLUE
    vtf = s.shapes.add_textbox(Inches(l + 0.25), Inches(t + 1.15), Inches(w * 0.56 - 0.5), Inches(2.6)).text_frame
    vtf.word_wrap = True
    p1 = vtf.paragraphs[0]
    p1.text, p1.font.size, p1.font.bold, p1.font.color.rgb = "▶  SCREEN RECORDING / VIDEO EMBED SLOT", Pt(15), True, CODE_CYAN
    p2 = vtf.add_paragraph()
    p2.space_before = Pt(10)
    p2.text, p2.font.size, p2.font.color.rgb = heading, Pt(13.5), WHITE
    p3 = vtf.add_paragraph()
    p3.space_before = Pt(12)
    p3.text, p3.font.size, p3.font.color.rgb = (
        "Insert -> Video -> Movie from File (.mp4 / .mov)\nShows GNU Radio Companion GUI + live speech output",
        Pt(11.5),
        RGBColor(203, 213, 225),
    )

    # Right Side Command & Walkthrough Card
    rx = l + w * 0.58
    rw = w * 0.42
    card(
        s,
        rx,
        t,
        rw,
        1.55,
        "GNU Radio Launch Command",
        [cmd],
        font_pt=10.5,
        border_color=TEAL,
    )
    card(s, rx, t + 1.72, rw, h - 1.72, "What to Observe in the Video & Live Audio", steps, font_pt=11.5)


def table(s, l, t, w, h, data, font_pt=10.8):
    tbl = s.shapes.add_table(len(data), len(data[0]), Inches(l), Inches(t), Inches(w), Inches(h)).table
    for r, row in enumerate(data):
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.text = str(val)
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if r == 0 else (WHITE if r % 2 == 1 else LIGHT_BG)
            p = cell.text_frame.paragraphs[0]
            p.font.size, p.font.bold = Pt(font_pt), (r == 0 or c == 0)
            p.font.color.rgb = WHITE if r == 0 else SLATE
