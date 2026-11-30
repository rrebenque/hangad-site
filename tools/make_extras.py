"""Hangad extras: Facebook cover photos, 8x10 poem prints (+A4 PDF), A4 2027 wall calendar PDF."""
import calendar, json, os
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

H = "/home/claude/hangad/"
OUT = H + "extras/"
PAPER, INK, MUTED = (246, 244, 240), (22, 22, 22), (107, 101, 92)
os.makedirs(OUT + "covers", exist_ok=True)
os.makedirs(OUT + "prints", exist_ok=True)


def font(name, size, style=None):
    f = ImageFont.truetype(H + name, size)
    if style:
        f.set_variation_by_name(style)
    return f


def mark(d, cx, cy, r, ink, w=2):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=ink, width=w)
    d.text((cx, cy - 2), "hangad", font=font("CormorantGaramond[wght].ttf", int(r * 0.62), "Medium"), fill=ink, anchor="mm")


def fit(d, lines, fname, style, size, max_w, min_size=24):
    while size > min_size:
        f = font(fname, size, style)
        if max(d.textlength(l, font=f) for l in lines) <= max_w:
            return f, size
        size -= 2
    return font(fname, size, style), size


# ---------- Facebook covers (1640x624; text kept in the centre so phones don't crop it)
COVERS = [
    ("pasko/malayo", "Hindi pala mabigat ang layo,|kapag may naghihintay.", "Bago Lumayo ang Bus"),
    ("bagong-taon/sarili", "Hindi ka nahuhuli.|May sarili kang oras, at hindi pa ito tapos.", ""),
    ("pasko/kaibigan", "Kung pipili akong muli,|ikaw pa rin, ikaw pa rin.", "Sa Kaibigang Hindi Umalis"),
    ("kaarawan/nanay", "Busog kami lagi noon.|Si Mama pala ang laging huling kumakain.", ""),
    ("bagong-taon/mahal", "Hindi pala nawawala ang kilig,|natututo lang tumahimik.", "Kinikilig Pa Rin Ako Sa'yo"),
    ("pasko/katrabaho", "Trabaho lang ang pinasok ko,|pero kaibigan ang naiuwi ko.", "Para Sa Katrabahong Naging Kaibigan"),
    ("kaarawan/sarili", "Hindi ko kailangang manalo,|para malaman kong sapat ako.", "Hindi Na Ako Makikipagtalo"),
    ("bagong-taon/pamilya", "Hindi tayo laging magkasundo,|pero lagi tayong magkakampi.", "Hindi Laging Magkasundo"),
]


def cover(i, photo, text, credit):
    W, Hh = 1640, 624
    im = Image.open(H + "photos/" + photo + ".png").convert("L")
    im = ImageOps.fit(im, (W, Hh), Image.LANCZOS, centering=(0.5, 0.4))
    im = ImageEnhance.Brightness(im).enhance(0.42).convert("RGB")
    d = ImageDraw.Draw(im)
    lines = text.split("|")
    f, size = fit(d, lines, "Lora.ttf", "Regular", 54, 900)
    lh = int(size * 1.35)
    y = Hh // 2 - (lh * len(lines)) // 2 - 30
    for l in lines:
        d.text((W // 2, y), l, font=f, fill=(244, 240, 233), anchor="ma")
        y += lh
    if credit:
        d.text((W // 2, y + 14), "mula sa “" + credit + "”", font=font("Lora-Italic.ttf", 24, "Italic"), fill=(200, 194, 186), anchor="ma")
    d.text((W // 2, Hh - 54), "hangad  ·  facebook.com/HangadPoetry", font=font("Inter.ttf", 20, "Medium"), fill=(200, 194, 186), anchor="ma")
    out = f"{OUT}covers/hangad-fb-cover-{i:02d}.png"
    im.save(out)
    return out


# ---------- 8x10 prints (2400x3000 @300dpi)
PRINTS = [
    ("tahanan", "Hindi man kumpleto ang handa,|basta buo tayo sa mesa.", ""),
    ("nanay", "Ikaw ang unang pag-ibig|na nakilala ko.", ""),
    ("pamilya", "Hipag kita sa papel lang,|kapatid kita sa puso.", "Para Sa Hipag Kong Naging Kapatid"),
    ("kapit-lang", "Hindi mo kailangang maging|matapang buong araw.|Kapit lang.", "Kapit Lang"),
    ("sapat-ako", "Hindi ko kailangang manalo,|para malaman kong sapat ako.", "Hindi Na Ako Makikipagtalo"),
    ("ingat-ka", "Hindi pala mabigat ang layo,|kapag may naghihintay.", "Bago Lumayo ang Bus"),
]


def poem_print(slug, text, credit):
    W, Hh = 2400, 3000
    im = Image.new("RGB", (W, Hh), PAPER)
    d = ImageDraw.Draw(im)
    lines = text.split("|")
    f, size = fit(d, lines, "Lora.ttf", "Regular", 130, W - 520)
    lh = int(size * 1.4)
    y = Hh // 2 - (lh * len(lines)) // 2 - 120
    for l in lines:
        d.text((W // 2, y), l, font=f, fill=INK, anchor="ma")
        y += lh
    if credit:
        d.text((W // 2, y + 50), "mula sa “" + credit + "”", font=font("Lora-Italic.ttf", 56, "Italic"), fill=MUTED, anchor="ma")
    mark(d, W // 2, Hh - 420, 80, MUTED, 4)
    d.text((W // 2, Hh - 290), "facebook.com/HangadPoetry", font=font("Inter.ttf", 48, "Medium"), fill=MUTED, anchor="ma")
    out = f"{OUT}prints/hangad-print-{slug}-8x10.png"
    im.save(out, dpi=(300, 300))
    return out


def prints_pdf(paths):
    c = canvas.Canvas(OUT + "hangad-poem-prints-a4.pdf", pagesize=A4)
    c.setTitle("Hangad poem prints (A4)")
    W, Hh = A4
    for p in paths:
        iw = W - 72
        ih = iw * 3000 / 2400
        c.drawImage(p, 36, (Hh - ih) / 2, iw, ih)
        c.showPage()
    c.save()


# ---------- A4 2027 wall calendar
def wall_calendar(data):
    for n, f in [("Lora", "Lora.ttf"), ("LoraI", "Lora-Italic.ttf"), ("Inter", "Inter.ttf"), ("Corm", "CormorantGaramond[wght].ttf")]:
        pdfmetrics.registerFont(TTFont(n, H + f))
    W, Hh = A4
    c = canvas.Canvas(OUT + "hangad-2027-wall-calendar-a4.pdf", pagesize=A4)
    c.setTitle("Hangad 2027 Calendar (A4)")
    ink, muted, line = (22 / 255, 22 / 255, 22 / 255), (107 / 255, 101 / 255, 92 / 255), (221 / 255, 216 / 255, 208 / 255)

    def bg():
        c.setFillColorRGB(246 / 255, 244 / 255, 240 / 255)
        c.rect(0, 0, W, Hh, stroke=0, fill=1)

    def foot():
        c.setFillColorRGB(*muted); c.setFont("Inter", 9)
        c.drawCentredString(W / 2, 30, "hangad  ·  facebook.com/HangadPoetry  ·  hangad-site.pages.dev")

    bg()
    c.setStrokeColorRGB(*ink); c.setLineWidth(0.8); c.circle(W / 2, Hh - 230, 30)
    c.setFillColorRGB(*ink); c.setFont("Corm", 18); c.drawCentredString(W / 2, Hh - 236, "hangad")
    c.setFont("Lora", 44); c.drawCentredString(W / 2, Hh / 2 + 40, "2027")
    c.setFont("LoraI", 15); c.setFillColorRGB(*muted); c.drawCentredString(W / 2, Hh / 2 + 6, "Isang linya ng pag-asa bawat buwan")
    foot(); c.showPage()
    cal = calendar.Calendar(firstweekday=6)
    days = ["Linggo", "Lunes", "Martes", "Miyerkules", "Huwebes", "Biyernes", "Sabado"]
    for mi, (name, text) in enumerate(data["calendar"], 1):
        bg()
        c.setFillColorRGB(*ink); c.setFont("Lora", 40); c.drawString(54, Hh - 100, name)
        c.setFont("Lora", 18); c.setFillColorRGB(*muted); c.drawRightString(W - 54, Hh - 96, "2027")
        c.setFont("LoraI", 15)
        y = Hh - 145
        for l in text.split("|"):
            c.drawString(54, y, l); y -= 21
        gx, gw, gy = 54, W - 108, Hh - 250
        cw = gw / 7
        c.setFont("Inter", 8.5)
        for i, dname in enumerate(days):
            c.drawString(gx + cw * i + 6, gy, dname.upper())
        weeks = cal.monthdayscalendar(2027, mi)
        rh = (gy - 90) / len(weeks)
        c.setStrokeColorRGB(*line); c.setLineWidth(0.6)
        top = gy - 10
        for r, wk in enumerate(weeks):
            for col, day in enumerate(wk):
                x0, y0 = gx + cw * col, top - (r + 1) * rh
                c.rect(x0, y0, cw, rh, stroke=1, fill=0)
                if day:
                    c.setFillColorRGB(*(muted if col == 0 else ink)); c.setFont("Lora", 14)
                    c.drawString(x0 + 7, y0 + rh - 19, str(day))
        foot(); c.showPage()
    c.save()


if __name__ == "__main__":
    data = json.load(open(H + "freebies.json"))
    cv = [cover(i, *x) for i, x in enumerate(COVERS, 1)]
    pr = [poem_print(*x) for x in PRINTS]
    prints_pdf(pr)
    wall_calendar(data)
    print(len(cv), len(pr))
