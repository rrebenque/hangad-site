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
