"""Hangad phone freebies: 2027 lock-screen calendar (12) and line wallpapers (12). 1080x2400 PNG.
Dark background, clock area (top ~35%) and bottom shortcut area kept clear. FB link on every file.
Usage: python3 render_phone.py freebies.json out_dir
"""
import calendar, json, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = "/home/claude/hangad/"
W, H = 1080, 2400
BG = (20, 20, 20)
INK = (240, 236, 229)
DIM = (150, 144, 136)
FAINT = (90, 86, 80)


def font(name, size, style=None):
    f = ImageFont.truetype(HERE + name, size)
    if style:
        f.set_variation_by_name(style)
    return f


def mark(d, cx, cy, r, ink):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=ink, width=2)
    f = font("CormorantGaramond[wght].ttf", int(r * 0.62), "Medium")
    d.text((cx, cy - 2), "hangad", font=f, fill=ink, anchor="mm")


def footer(d):
    mark(d, W // 2, 2080, 34, DIM)
    f = font("Inter.ttf", 26, "Medium")
    d.text((W // 2, 2150), "facebook.com/HangadPoetry", font=f, fill=DIM, anchor="mm")


def fit_lines(d, lines, fname, style, size, max_w):
    while size > 30:
        f = font(fname, size, style)
        if max(d.textlength(l, font=f) for l in lines) <= max_w:
            return f, size
        size -= 2
    return font(fname, size, style), size


def centered_block(d, lines, f, size, top, fill, lh=1.45):
    y = top
    for l in lines:
        d.text((W // 2, y), l, font=f, fill=fill, anchor="ma")
        y += int(size * lh)
    return y


def wallpaper(text, credit, out):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    lines = text.split("|")
    f, size = fit_lines(d, lines, "Lora.ttf", "Regular", 64, W - 200)
    block_h = int(size * 1.45) * len(lines)
    top = 1240 - block_h // 2
    y = centered_block(d, lines, f, size, top, INK)
    if credit:
        cf = font("Lora-Italic.ttf", 30, "Italic")
        d.text((W // 2, y + 40), "mula sa “" + credit + "”", font=cf, fill=DIM, anchor="ma")
    footer(d)
    im.save(out)


def month_page(year, mi, name, text, out):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # month title
    tf = font("Lora.ttf", 46, "Medium")
    d.text((W // 2, 900), f"{name} {year}", font=tf, fill=INK, anchor="ma")
    lines = text.split("|")
    f, size = fit_lines(d, lines, "Lora-Italic.ttf", "Italic", 44, W - 200)
    centered_block(d, lines, f, size, 990, DIM, 1.4)
    # grid, Sunday first
    cal = calendar.Calendar(firstweekday=6)
    weeks = cal.monthdayscalendar(year, mi)
    gx, gw = 150, W - 300
    cw = gw / 7
    gy = 1210
    hf = font("Inter.ttf", 24, "SemiBold")
    for i, wd in enumerate(["L", "L", "M", "M", "H", "B", "S"]):
        d.text((gx + cw * i + cw / 2, gy), wd, font=hf, fill=FAINT, anchor="ma")
    df = font("Inter.ttf", 34, "Regular")
    for r, wk in enumerate(weeks):
        for c, day in enumerate(wk):
            if day:
                col = DIM if c == 0 else INK
                d.text((gx + cw * c + cw / 2, gy + 70 + r * 92), str(day), font=df, fill=col, anchor="ma")
    footer(d)
    im.save(out)


if __name__ == "__main__":
    data = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    light = len(sys.argv) > 3 and sys.argv[3] == "light"
    sfx = ""
    if light:
        BG, INK, DIM, FAINT = (246, 244, 240), (22, 22, 22), (107, 101, 92), (170, 164, 156)
        sfx = "-light"
        out = out + "/light"
    os.makedirs(out + "/calendar", exist_ok=True)
    os.makedirs(out + "/wallpapers", exist_ok=True)
    for i, (name, text) in enumerate(data["calendar"], 1):
        month_page(2027, i, name, text, f"{out}/calendar/hangad-2027-{i:02d}-{name.lower()}{sfx}.png")
    for slug, text, credit in data["wallpapers"]:
        wallpaper(text, credit, f"{out}/wallpapers/hangad-wallpaper-{slug}{sfx}.png")
    print("done")
