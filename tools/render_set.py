"""Render one card set from sets.json. Photos at photos/<key>/<id>.png. Output out/<key>/hangad-<key>-<id>.png + sheet."""
import json, os, sys
sys.path.insert(0, "/home/claude/hangad")
from render_card import render
from PIL import Image

key = sys.argv[1]
s = json.load(open("/home/claude/hangad/sets.json"))[key]
os.makedirs(f"/home/claude/hangad/out/{key}", exist_ok=True)
outs = []
for c in s["cards"]:
    o = f"/home/claude/hangad/out/{key}/hangad-{key}-{c['id']}.png"
    render(f"/home/claude/hangad/photos/{key}/{c['id']}.png", c["label"], c["verse"], o, s["footer"])
    outs.append(o)
ims = [Image.open(o).resize((360, 450)) for o in outs]
rows = (len(ims) + 3) // 4
sheet = Image.new("RGB", (4 * 370 + 10, rows * 460 + 10), (40, 40, 40))
for i, im in enumerate(ims):
    sheet.paste(im, (10 + (i % 4) * 370, 10 + (i // 4) * 460))
sheet.save(f"/home/claude/hangad/sheet_{key}.jpg", quality=85)
print("ok", key)
