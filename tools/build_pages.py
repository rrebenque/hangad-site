"""Builds /kalendaryo-2027/, /wallpapers/, /panalangin/ pages into the repo."""
import html, json, os

R = "/home/claude/hangad-repo"
SITE = "https://hangad-site.pages.dev"
data = json.load(open("/home/claude/hangad/freebies.json"))


def page(path, title, desc, og_img, body):
    return f'''<!doctype html>
<html lang="tl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | Hangad</title>
<meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)} mula sa Hangad">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{SITE}{og_img}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}{path}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
</head>
<body>
<header class="top">
<div class="wrap">
<a class="back" href="/"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>Lahat ng downloads</a>
<a class="brand" href="/" aria-label="Hangad, home"><span class="mark" aria-hidden="true">hangad</span></a>
</div>
</header>
<main class="wrap">
{body}
</main>
<footer class="foot">
<div class="wrap">
<p>Libre ang lahat ng nasa site na ito para sa personal na gamit at pagpapadala. Pakiusap, huwag ibenta. © 2026 Hangad</p>
<a href="https://www.facebook.com/HangadPoetry" rel="noopener">Hangad sa Facebook →</a>
</div>
</footer>
<script src="/assets/share.js"></script>
</body>
</html>
'''


DL = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>'


def phone_item(label, alt, img, png):
    return f'''<figure class="phone">
<img src="{img}" alt="{html.escape(alt)}" width="432" height="960" loading="lazy">
<p class="label">{html.escape(label)}</p>
<div class="row"><a class="btn" href="{png}" download>I-download</a><button class="btn ghost" type="button" data-share="{png}">Ipadala</button></div>
</figure>'''


HOWTO = '''<section class="how">
<h2>Paano gawing wallpaper?</h2>
<p>I-download ang larawan. Sa Android: buksan sa Gallery, pindutin ang tatlong tuldok, tapos "Set as wallpaper" at piliin ang Lock screen. Sa iPhone: buksan sa Photos, pindutin ang Share, tapos "Use as Wallpaper".</p>
</section>'''

# calendar
items = []
for i, (name, text) in enumerate(data["calendar"], 1):
    n = f"hangad-2027-{i:02d}-{name.lower()}"
    items.append(phone_item(name, f"{name} 2027 lock screen calendar: {text.replace('|', ' ')}", f"/img/kalendaryo/{n}.jpg", f"/downloads/kalendaryo-2027/{n}.png"))
body = f'''<section class="section" style="padding-bottom:20px">
<h1>2027 Phone Calendar</h1>
<p class="lead">Isang kalendaryo bawat buwan para sa lock screen mo, may kasamang isang linya ng pag-asa. Madilim ang disenyo para hindi masilaw sa gabi.</p>
<a class="btn" href="/downloads/hangad-kalendaryo-2027.zip" download style="align-self:flex-start">{DL}I-download lahat (12 buwan, ZIP)</a>
</section>
<section class="phones" aria-label="Mga buwan">
{chr(10).join(items)}
</section>
{HOWTO}'''
os.makedirs(R + "/kalendaryo-2027", exist_ok=True)
open(R + "/kalendaryo-2027/index.html", "w").write(page("/kalendaryo-2027/", "2027 Phone Calendar", "Libreng 2027 lock screen calendar mula sa Hangad: 12 buwan, may isang linya ng pag-asa bawat buwan.", "/img/kalendaryo/thumb.jpg", body))

# wallpapers
items = []
for slug, text, credit in data["wallpapers"]:
    n = f"hangad-wallpaper-{slug}"
    label = text.split("|")[0].rstrip(",.")
    items.append(phone_item(label, "Phone wallpaper: " + text.replace("|", " ") + (f" (mula sa {credit})" if credit else ""), f"/img/wallpapers/{n}.jpg", f"/downloads/wallpapers/{n}.png"))
body = f'''<section class="section" style="padding-bottom:20px">
<h1>Phone Wallpapers</h1>
<p class="lead">Mga paboritong linya mula sa mga tula ng Hangad, para sa lock screen mo. Isang paalala tuwing bubuksan mo ang phone mo.</p>
<a class="btn" href="/downloads/hangad-wallpapers.zip" download style="align-self:flex-start">{DL}I-download lahat (12 wallpaper, ZIP)</a>
</section>
<section class="phones" aria-label="Mga wallpaper">
{chr(10).join(items)}
</section>
{HOWTO}'''
os.makedirs(R + "/wallpapers", exist_ok=True)
open(R + "/wallpapers/index.html", "w").write(page("/wallpapers/", "Phone Wallpapers", "Libreng phone wallpapers na may mga linya mula sa mga tula ng Hangad.", "/img/wallpapers/thumb.jpg", body))

# prayers
p1, p2 = data["prayers"][0], data["prayers"][8]
body = f'''<section class="section" style="padding-bottom:12px">
<h1>Panalangin sa Gabi</h1>
<p class="lead">15 maikling dasal bago matulog, sa isang PDF na madaling basahin sa phone o i-print.</p>
</section>
<section class="pdfbox">
<img src="/img/panalangin/cover.jpg" alt="Cover ng PDF na Panalangin sa Gabi" width="600" height="851">
<div class="col">
<div class="row" style="display:flex;flex-wrap:wrap;gap:10px">
<a class="btn" href="/downloads/hangad-panalangin-sa-gabi.pdf" download>{DL}I-download ang PDF</a>
<button class="btn ghost" type="button" data-share="/downloads/hangad-panalangin-sa-gabi.pdf">Ipadala</button>
</div>
<p class="note">PDF · 18 pahina · A5</p>
<div class="sample"><small>GABI 1</small>{html.escape(p1)}</div>
<div class="sample"><small>GABI 9</small>{html.escape(p2)}</div>
</div>
</section>'''
os.makedirs(R + "/panalangin", exist_ok=True)
open(R + "/panalangin/index.html", "w").write(page("/panalangin/", "Panalangin sa Gabi", "15 maikling dasal bago matulog, libreng PDF mula sa Hangad.", "/img/panalangin/cover.jpg", body))
print("pages ok")
