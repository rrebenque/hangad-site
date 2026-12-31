"""Greeting cards, 1080x1350, 3 styles. python3 render_cards.py <occasion> [card-id ...]
Rebuilt Jan 1 2027 (the original script was lost) and tuned against the published cards.
Backgrounds: art/<occasion>/{watercolor,gold,paper}.png (kaarawan also has *-2.png = blue art). Texts: sets.json. Colors: COL below.
Writes out/<occasion>/hangad-<occasion>-<id>-<style>.jpg and updates out/<occasion>/meta.json (used by the site's add-a-name box)."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
H = "/home/claude/hangad/"; W, HH = 1080, 1350; S = 2
HEAD = {"bagong-taon": ("Manigong", "Bagong Taon!"), "pakikiramay": ("Taos-pusong", "Pakikiramay"), "paalis": ("Ingat ka", "sa Biyahe"),
 "puso": ("Maligayang", "Araw ng mga Puso"), "mothers-day": ("Maligayang", "Araw ng mga Ina"), "fathers-day": ("Maligayang", "Araw ng mga Ama"),
 "graduation": ("Congrats,", "Graduate!"), "teachers": ("Maligayang", "Araw ng mga Guro"), "anibersaryo": ("Maligayang", "Anibersaryo!"),
 "kasal": ("Mabuhay", "ang Bagong Kasal!"), "pagaling": ("Magpagaling", "ka!"), "salamat": ("Maraming", "Salamat!"),
 "binyag": ("Pagpalain ka", "sa iyong Binyag"), "bagong-bahay": ("Maligayang", "Bagong Tahanan!"), "retirement": ("Maligayang", "Pagreretiro!"),
 "kaarawan": ("Maligayang", "Kaarawan!")}
BDAY = {"nanay": "Nay", "tatay": "Tay", "mahal": "Mahal", "asawa": "Mahal", "kaibigan": "Kaibigan", "kapatid": "Kapatid", "anak": "Anak", "lolo-lola": "Lolo’t Lola", "ate": "Ate", "kuya": "Kuya",
        "tita": "Tita", "tito": "Tito", "sarili": "Self", "lolo": "Lolo", "inaanak": "Inaanak", "ninang": "Ninang", "kumare": "Mare", "pinsan": "Pinsan", "apo": "Apo"}
BLUE = {"tatay", "anak", "katrabaho", "kuya", "lolo", "asawa", "tito", "pinsan"}   # birthday cards on the blue art
TOP = {"watercolor": 105, "gold": 150, "paper": 120}; LABEL = {"watercolor": "Watercolor", "gold": "Gold", "paper": "Paper"}
P = dict(hs=112, sw=1.9, h1=62, lead=105, body=34, b1=248, blead=48)
def ft(n, s, v=None):
    f = ImageFont.truetype(H + n, int(s * S))
    if v:
        try: f.set_variation_by_name(v)
        except Exception: pass
    return f
def cover(im):
    w, h = im.size; r = W / HH
    if w / h > r: n = int(h * r); im = im.crop(((w - n) // 2, 0, (w - n) // 2 + n, h))
    else: n = int(w / r); im = im.crop((0, (h - n) // 2, w, (h - n) // 2 + n))
    return im.convert("RGB").resize((W, HH), Image.LANCZOS)
lum = lambda c: (.299 * c[0] + .587 * c[1] + .114 * c[2])
hexc = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def render(art, label, head, verse, color, top, p=P):
    im = cover(Image.open(art)); bg = im.resize((9, 9)).getpixel((4, 2)); dark = lum(bg) < 90
    ov = Image.new("RGBA", (W * S, HH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); cx = W * S // 2; col = hexc(color)
    f = ft("Inter.ttf", 21, "Regular"); t = label.upper(); ls = 0.3 * S
    tw = sum(d.textlength(c, font=f) for c in t) + ls * (len(t) - 1); pw = round(tw / S + 46); y0 = top * S
    d.rounded_rectangle((cx - pw * S / 2, y0, cx + pw * S / 2, y0 + 46 * S), 23 * S, fill=col); x = cx - tw / 2; tc = (30, 34, 52) if lum(col) > 150 else (255, 255, 255)
    for c in t: d.text((x, y0 + 23 * S), c, font=f, fill=tc, anchor="lm"); x += d.textlength(c, font=f) + ls
    hs = p["hs"]
    while max(d.textlength(l, font=ft("GreatVibes.ttf", hs)) for l in head) > 930 * S: hs -= 2
    g = ft("GreatVibes.ttf", hs)
    for i, l in enumerate(head): d.text((cx, y0 + (p["h1"] + i * p["lead"]) * S), l, font=g, fill=col, anchor="mt" if 0 else "ma", stroke_width=round(p["sw"] * S / 2), stroke_fill=col)
    b = ft("Lora.ttf", p["body"], "Regular"); ink = (250, 246, 236) if dark else (52, 42, 40)
    for i, l in enumerate(verse.split("\n")): d.text((cx, y0 + (p["b1"] + 0 + i * p["blead"]) * S + 80 * S), l, font=b, fill=ink, anchor="mm")
    f2 = ft("Inter.ttf", 21, "Regular"); d.rounded_rectangle((cx - 209 * S, 1290 * S, cx + 209 * S, 1330 * S), 20 * S, fill=(255, 253, 249, 235)); d.text((cx, 1310 * S), "facebook.com/HangadPoetry  ·  hangad", font=f2, fill=(70, 62, 58), anchor="mm")
    im.paste(ov.resize((W, HH), Image.LANCZOS), (0, 0), ov.resize((W, HH), Image.LANCZOS)); return im, pw
def head_for(k, cid):
    a, b = HEAD[k]; n = BDAY.get(cid) if k == "kaarawan" else None
    return (a, f"Kaarawan, {n}!" if n else b)
def main(k, ids):
    sets = json.load(open(H + "sets.json")); mp = f"{H}out/{k}/meta.json"; M = json.load(open(mp)) if os.path.exists(mp) else {}
    for c in sets[k]["cards"]:
        if ids and c["id"] not in ids: continue
        old = {m["style"]: m for m in M.get(c["id"], [])}; ref = {m["style"]: m for m in next(iter(M.values()), [])}; new = []
        for st in ("watercolor", "gold", "paper"):
            col = (old.get(st) or ref.get(st) or {"color": "#926A22"})["color"]; a = f"{H}art/{k}/{st}.png"
            if k == "kaarawan" and os.path.exists(f"{H}art/{k}/{st}-2.png") and c["id"] in BLUE: a = f"{H}art/{k}/{st}-2.png"
            im, pw = render(a, c["label"], head_for(k, c["id"]), c["verse"], col, TOP[st], dict(P, hs=109, h1=59, lead=102, b1=239) if st == "paper" else P); im.save(f"{H}out/{k}/hangad-{k}-{c['id']}-{st}.jpg", quality=93, subsampling=0)
            new.append(dict(style=st, label=LABEL[st], pill=str(pw), color=col, top=TOP[st]))
        M[c["id"]] = new + [m for m in M.get(c["id"], []) if m["style"] not in TOP]; print(k, c["id"])
    json.dump(M, open(mp, "w"), ensure_ascii=False, indent=1)
if __name__ == "__main__": main(sys.argv[1], sys.argv[2:])
