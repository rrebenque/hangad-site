"""Panalangin sa Gabi: 15 short bedtime prayers as an A5 PDF. FB link on every page."""
import json, sys
from reportlab.lib.pagesizes import A5
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit

H_ = "/home/claude/hangad/"
pdfmetrics.registerFont(TTFont("Lora", H_ + "Lora.ttf"))
pdfmetrics.registerFont(TTFont("LoraI", H_ + "Lora-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Inter", H_ + "Inter.ttf"))
pdfmetrics.registerFont(TTFont("Corm", H_ + "CormorantGaramond[wght].ttf"))

W, H = A5
PAPER = (246/255, 244/255, 240/255)
INK = (22/255, 22/255, 22/255)
MUTED = (107/255, 101/255, 92/255)
LINE = (221/255, 216/255, 208/255)


def bg(c):
    c.setFillColorRGB(*PAPER); c.rect(0, 0, W, H, stroke=0, fill=1)


def mark(c, x, y, r):
    c.setStrokeColorRGB(*INK); c.setLineWidth(0.7); c.circle(x, y, r)
    c.setFillColorRGB(*INK); c.setFont("Corm", r * 0.62); c.drawCentredString(x, y - r * 0.18, "hangad")


def footer(c, n=None):
    c.setStrokeColorRGB(*LINE); c.setLineWidth(0.6); c.line(40, 52, W - 40, 52)
    c.setFillColorRGB(*MUTED); c.setFont("Inter", 8.5)
    c.drawString(40, 36, "facebook.com/HangadPoetry")
    if n:
        c.drawRightString(W - 40, 36, str(n))


def para(c, text, font, size, x, y, width, lead, color=INK, center=False):
    c.setFont(font, size); c.setFillColorRGB(*color)
    for line in simpleSplit(text, font, size, width):
        if center:
            c.drawCentredString(W / 2, y, line)
        else:
            c.drawString(x, y, line)
        y -= lead
    return y


def build(prayers, out):
    c = canvas.Canvas(out, pagesize=A5)
    c.setTitle("Panalangin sa Gabi | Hangad"); c.setAuthor("Hangad (facebook.com/HangadPoetry)")
    # cover
    bg(c); mark(c, W / 2, H - 150, 26)
    c.setFillColorRGB(*INK); c.setFont("Lora", 30); c.drawCentredString(W / 2, H / 2 + 20, "Panalangin sa Gabi")
    para(c, f"{len(prayers)} maikling dasal bago matulog", "LoraI", 13, 0, H / 2 - 12, W, 18, MUTED, True)
    footer(c); c.showPage()
    # intro
    bg(c)
    y = para(c, "Para sa'yo", "Lora", 18, 52, H - 110, W - 104, 24)
    intro = ("Hindi kailangang mahaba ang dasal. Minsan, sapat na ang ilang tapat na salita bago pumikit. "
             "Ang mga panalanging ito ay para sa pagod, sa nag-aalala, sa nagpapasalamat, at sa may "
             "pinagdadaanan. Basahin ang isa bawat gabi, o ang kung ano ang kailangan mo ngayon.")
    para(c, intro, "Lora", 12, 52, y - 18, W - 104, 19, INK)
    footer(c); c.showPage()
    # prayers
    for i, p in enumerate(prayers, 1):
        bg(c)
        c.setFillColorRGB(*MUTED); c.setFont("Inter", 9); c.drawCentredString(W / 2, H - 150, f"GABI {i}")
        lines = simpleSplit(p, "Lora", 15, W - 120)
        y = H / 2 + len(lines) * 12
        for ln in lines:
            c.setFont("Lora", 15); c.setFillColorRGB(*INK); c.drawCentredString(W / 2, y, ln); y -= 25
        footer(c, i + 2); c.showPage()
    # closing
    bg(c); mark(c, W / 2, H - 170, 22)
    y = para(c, "Salamat sa pagbasa.", "Lora", 18, 0, H / 2 + 60, W, 24, INK, True)
    y = para(c, "May bagong tula araw-araw sa Hangad.", "LoraI", 12, 0, y - 6, W, 18, MUTED, True)
    c.setFont("Inter", 12); c.setFillColorRGB(*INK); c.drawCentredString(W / 2, y - 22, "facebook.com/HangadPoetry")
    y = para(c, "Libro: Kapit Lang (Hangad Poetry Collection, Book 1), mabibili sa Amazon.", "LoraI", 10.5, 0, y - 70, W, 15, MUTED, True)
    para(c, "Libre ito para sa personal na gamit at pagpapadala. Pakiusap, huwag ibenta.", "Inter", 8.5, 0, 84, W, 12, MUTED, True)
    footer(c); c.showPage()
    c.save()


if __name__ == "__main__":
    build(json.load(open(sys.argv[1]))["prayers"], sys.argv[2])
    print("ok")


DAYS_TL = ["Lunes", "Martes", "Miyerkules", "Huwebes", "Biyernes", "Sabado", "Linggo"]


def build_month(key, m, out):
    """Monthly prayer PDF: cover, intro, one prayer per day with its date."""
    import datetime
    y, mo = map(int, key.split("-"))
    month_tl = m["name"].split()[0]
    days = m["days"]
    c = canvas.Canvas(out, pagesize=A5)
    c.setTitle(f"{m['title']} | Hangad"); c.setAuthor("Hangad (facebook.com/HangadPoetry)")
    bg(c); mark(c, W / 2, H - 150, 26)
    c.setFillColorRGB(*INK); c.setFont("Lora", 26); c.drawCentredString(W / 2, H / 2 + 34, "Panalangin sa")
    c.drawCentredString(W / 2, H / 2 + 2, m["name"])
    para(c, f"{len(days)} maikling dasal, isa bawat araw. {m['theme']}.", "LoraI", 12, 0, H / 2 - 30, W - 100, 17, MUTED, True)
    footer(c); c.showPage()
    for i, (p,) in enumerate(days, 1):
        d = datetime.date(y, mo, i)
        bg(c)
        c.setFillColorRGB(*MUTED); c.setFont("Inter", 9)
        c.drawCentredString(W / 2, H - 150, f"{month_tl.upper()} {i}  ·  {DAYS_TL[d.weekday()].upper()}")
        lines = simpleSplit(p, "Lora", 14, W - 110)
        yy = H / 2 + len(lines) * 11
        for ln in lines:
            c.setFont("Lora", 14); c.setFillColorRGB(*INK); c.drawCentredString(W / 2, yy, ln); yy -= 23
        c.setFont("LoraI", 11); c.setFillColorRGB(*MUTED); c.drawCentredString(W / 2, yy - 14, "Amen.")
        footer(c, i + 1); c.showPage()
    bg(c); mark(c, W / 2, H - 170, 22)
    yy = para(c, "Hanggang sa susunod na buwan.", "Lora", 17, 0, H / 2 + 60, W, 24, INK, True)
    yy = para(c, "May bagong buwanang panalangin at tula sa Hangad.", "LoraI", 12, 0, yy - 6, W, 18, MUTED, True)
    c.setFont("Inter", 12); c.setFillColorRGB(*INK); c.drawCentredString(W / 2, yy - 22, "facebook.com/HangadPoetry")
    para(c, "Libre ito para sa personal na gamit at pagpapadala. Pakiusap, huwag ibenta.", "Inter", 8.5, 0, 84, W, 12, MUTED, True)
    footer(c); c.showPage(); c.save()


# ---- v2 (Dec 2): photo booklet, each day = "Sa araw na ito" + "Bago matulog" (from the 30 Sa Gabi prayers, looped)
GOLD = (0.62, 0.48, 0.28)


def _photo(spec):
    p = H_ + (f"hugot_bg/{spec[3:]}.png" if spec.startswith("hb:") else f"photos/{spec}.png")
    return p


def _band(spec, frac, fade=True, centering=(0.5, 0.45)):
    """Soft-color photo (0.6, like the cards) fitted to the page width, fading into the paper at the bottom."""
    from PIL import Image, ImageOps, ImageEnhance
    pw = 1000; ph = int(pw * H * frac / W)
    im = ImageOps.fit(Image.open(_photo(spec)).convert("RGB"), (pw, ph), Image.LANCZOS, centering=centering)
    im = ImageEnhance.Color(im).enhance(0.6)
    if fade:
        paper = Image.new("RGB", (pw, ph), tuple(int(v * 255) for v in PAPER))
        mask = Image.new("L", (1, ph))
        for y in range(ph):
            t = y / ph
            mask.putpixel((0, y), int(255 * (1 if t < 0.6 else max(0, 1 - (t - 0.6) / 0.4))))
        im = Image.composite(im, paper, mask.resize((pw, ph)))
    import io
    from reportlab.lib.utils import ImageReader
    b = io.BytesIO(); im.save(b, "JPEG", quality=78, optimize=True); b.seek(0)
    return ImageReader(b)


def _sun(c, x, y):
    import math
    c.setStrokeColorRGB(*GOLD); c.setFillColorRGB(*GOLD); c.circle(x, y, 3.2, stroke=0, fill=1); c.setLineWidth(0.8)
    for k in range(8):
        a = k * math.pi / 4; c.line(x + 5 * math.cos(a), y + 5 * math.sin(a), x + 7.5 * math.cos(a), y + 7.5 * math.sin(a))


def _moon(c, x, y):
    c.setFillColorRGB(*GOLD); c.circle(x, y, 5, stroke=0, fill=1)
    c.setFillColorRGB(*PAPER); c.circle(x + 2.6, y + 1.6, 4.4, stroke=0, fill=1)


def _block(c, icon, label, text, y, size, lead):
    tw = c.stringWidth(label, "Inter", 8.5)
    icon(c, W / 2 - tw / 2 - 12, y + 3)
    c.setFillColorRGB(*GOLD); c.setFont("Inter", 8.5); c.drawCentredString(W / 2, y, label); y -= 24
    for ln in simpleSplit(text, "Lora", size, W - 104):
        c.setFont("Lora", size); c.setFillColorRGB(*INK); c.drawCentredString(W / 2, y, ln); y -= lead
    c.setFont("LoraI", 10); c.setFillColorRGB(*MUTED); c.drawCentredString(W / 2, y - 4, "Amen.")
    return y - 4


def build_month2(key, m, night, out):
    import datetime
    y, mo = map(int, key.split("-"))
    month_tl = m["name"].split()[0]
    days = m["days"]
    c = canvas.Canvas(out, pagesize=A5)
    c.setTitle(f"{m['title']} | Hangad"); c.setAuthor("Hangad (facebook.com/HangadPoetry)")
    # cover: photo on the top 58%, title below
    bg(c); c.drawImage(_band(m["cover_photo"], 0.58), 0, H * 0.42, W, H * 0.58)
    c.setFillColorRGB(*INK); c.setFont("Lora", 25); c.drawCentredString(W / 2, H * 0.42 - 4, "Panalangin sa")
    c.drawCentredString(W / 2, H * 0.42 - 34, m["name"])
    para(c, f"Isang dasal bawat araw, at isang dasal bago matulog. {m['theme']}.", "LoraI", 11.5, 0, H * 0.42 - 64, W - 100, 16, MUTED, True)
    mark(c, W / 2, 96, 16)
    footer(c); c.showPage()
    for i, (p,) in enumerate(days, 1):
        d = datetime.date(y, mo, i)
        night_p = night[(i - 1) % len(night)]
        bg(c); c.drawImage(_band(m["photos"][i - 1], 0.36), 0, H * 0.64, W, H * 0.36)
        y0 = H * 0.64 - 8
        c.setFillColorRGB(*INK); c.setFont("Lora", 34); c.drawCentredString(W / 2, y0, str(i))
        c.setFillColorRGB(*MUTED); c.setFont("Inter", 8.5); c.drawCentredString(W / 2, y0 - 18, f"{month_tl.upper()}  ·  {DAYS_TL[d.weekday()].upper()}")
        size, lead, nsize, nlead = 12.5, 19.5, 11.5, 18
        n1 = len(simpleSplit(p, "Lora", size, W - 104)); n2 = len(simpleSplit(night_p, "Lora", nsize, W - 104))
        if n1 * lead + n2 * nlead > 230:   # long day: tighten a little so both fit above the footer
            size, lead, nsize, nlead = 11.5, 17.5, 10.8, 16.5
        yy = _block(c, _sun, "SA ARAW NA ITO", p, y0 - 52, size, lead)
        c.setStrokeColorRGB(*LINE); c.setLineWidth(0.6); c.line(W / 2 - 34, yy - 18, W / 2 + 34, yy - 18)
        yy = _block(c, _moon, "BAGO MATULOG", night_p, yy - 46, nsize, nlead)
        assert yy > 62, f"day {i} overflows ({yy})"
        footer(c, i + 1); c.showPage()
    bg(c); mark(c, W / 2, H - 170, 22)
    yy = para(c, "Hanggang sa susunod na buwan.", "Lora", 17, 0, H / 2 + 60, W, 24, INK, True)
    yy = para(c, "May bagong buwanang panalangin sa Hangad.", "LoraI", 12, 0, yy - 6, W, 18, MUTED, True)
    c.setFont("Inter", 12); c.setFillColorRGB(*INK); c.drawCentredString(W / 2, yy - 22, "facebook.com/HangadPoetry")
    para(c, "Libre ito para sa personal na gamit at pagpapadala. Pakiusap, huwag ibenta.", "Inter", 8.5, 0, 84, W, 12, MUTED, True)
    footer(c); c.showPage(); c.save()
