"""Hangad Pasko card: B&W photo on top, paper panel with verse below. 1080x1350 PNG.
Usage: python3 render_card.py photo.png "Para kay Nanay" "line1\nline2\nline3\nline4" out.png
"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = "/home/claude/hangad/"
W, H = 1080, 1350
PHOTO_H = 720
PAPER = (246, 244, 240)
INK = (22, 22, 22)
MUTED = (107, 101, 92)


def font(path, size, style=None):
    f = ImageFont.truetype(HERE + path, size)
    if style:
        f.set_variation_by_name(style)
    return f


def mark(size, ink):
    im = Image.new("RGBA", (size * 4, size * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    S = size * 4
    ring = max(2, S // 90)
    d.ellipse((ring, ring, S - ring - 1, S - ring - 1), outline=ink, width=ring)
    f = font("CormorantGaramond[wght].ttf", int(S * 0.27), "Medium")
    bbox = d.textbbox((0, 0), "hangad", font=f)
    x = (S - (bbox[2] - bbox[0])) / 2 - bbox[0]
    y = (S - (bbox[3] - bbox[1])) / 2 - bbox[1] - S * 0.01
    d.text((x, y), "hangad", font=f, fill=ink)
    return im.resize((size, size), Image.LANCZOS)


def render(photo, label, verse, out, footer_text="Maligayang Pasko"):
    canvas = Image.new("RGB", (W, H), PAPER)
    ph = Image.open(photo).convert("L")
    ph = ImageOps.fit(ph, (W, PHOTO_H), Image.LANCZOS, centering=(0.5, 0.45))
    ph = ph.point(lambda v: int(255 * (v / 255) ** 0.9))
    canvas.paste(ph.convert("RGB"), (0, 0))
    d = ImageDraw.Draw(canvas)

    left = 96
    y = PHOTO_H + 62
    lf = font("Inter.ttf", 24, "SemiBold")
    d.text((left, y), label.upper(), font=lf, fill=MUTED)
    y += 58

    vf = font("Lora.ttf", 42, "Regular")
    for line in verse.split("\n"):
        d.text((left, y), line, font=vf, fill=INK)
        y += 62
    y += 22
    itf = font("Lora-Italic.ttf", 32, "Italic")
    if footer_text.split()[0] not in verse:
        d.text((left, y), footer_text, font=itf, fill=MUTED)

    m = mark(118, INK + (255,))
    my = H - 118 - 56
    canvas.paste(m, (W - 118 - 64, my), m)
    # Hangad FB link on every file
    d.line((left, my + 30, W - 118 - 64 - 40, my + 30), fill=(221, 216, 208), width=2)
    lk = font("Inter.ttf", 26, "Medium")
    d.text((left, my + 56), "facebook.com/HangadPoetry", font=lk, fill=MUTED)
    canvas.save(out)
    print("saved", out, "text bottom", y + 40)


if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2], sys.argv[3].replace("\\n", "\n"), sys.argv[4])
