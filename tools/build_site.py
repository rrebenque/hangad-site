"""Builds the whole Hangad site into the repo (pages, assets, previews, zips, sitemap).
Run after rendering. Inputs in /home/claude/hangad: sets.json, freebies.json, hugot.json, poems.json, out/, extras/.
Usage: python3 build_site.py [repo_dir]
"""
import glob, html, json, os, re, shutil, sys, zipfile
from datetime import date
from PIL import Image

H = "/home/claude/hangad/"
R = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/hangad-repo"
SITE = "https://hangad-site.pages.dev"
FB = "https://www.facebook.com/HangadPoetry"
AMAZON = "https://www.amazon.com/dp/B0HKYKTRD8"
TODAY = date.today().isoformat()
E = html.escape

sets = json.load(open(H + "sets.json"))
fb = json.load(open(H + "freebies.json"))
hugot = json.load(open(H + "hugot.json"))
poems = json.load(open(H + "poems.json"))
PAGES = []  # for sitemap

# sets that are complete (all card renders present) get published
def set_ready(k):
    return all(os.path.exists(f"{H}out/{k}/hangad-{k}-{c['id']}.png") for c in sets[k]["cards"])
READY = [k for k in sets if set_ready(k)]
NEW = {"puso", "pakikiramay", "paalis", "printables", "facebook-covers", "libro", "tula", "para-kanino"}

def slug(s):
    s = s.lower().replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def ensure(p):
    os.makedirs(os.path.dirname(p), exist_ok=True)

def write(path, text):
    p = os.path.join(R, path.lstrip("/"))
    if p.endswith("/"):
        p += "index.html"
    ensure(p)
    open(p, "w").write(text)

def preview(src, rel, size):
    """jpg + webp preview; returns rel path without extension."""
    base = os.path.join(R, rel)
    ensure(base)
    jpg, webp = base + ".jpg", base + ".webp"
    if not (os.path.exists(jpg) and os.path.exists(webp) and os.path.getmtime(jpg) >= os.path.getmtime(src)) or os.path.abspath(src) == os.path.abspath(jpg):
        im = Image.open(src).convert("RGB")
        im.thumbnail(size, Image.LANCZOS)
        im.save(jpg, quality=82, optimize=True)
        im.save(webp, quality=78, method=5)
    return "/" + rel

def pic(rel, alt, w, h, cls="", lazy=True):
    l = ' loading="lazy"' if lazy else ""
    c = f' class="{cls}"' if cls else ""
    return f'<picture><source srcset="{rel}.webp" type="image/webp"><img src="{rel}.jpg" alt="{E(alt)}" width="{w}" height="{h}"{l}{c}></picture>'

def copy(src, rel):
    dst = os.path.join(R, rel.lstrip("/"))
    ensure(dst)
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        shutil.copy2(src, dst)
    return "/" + rel.lstrip("/")

def make_zip(files, rel):
    dst = os.path.join(R, rel.lstrip("/"))
    ensure(dst)
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, os.path.basename(f))
    return "/" + rel.lstrip("/")

DL = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>'

TOP_AD = f'<!--AD:top--><div class="ad-top">May bagong tula araw-araw. <a href="{FB}" rel="noopener">Bisitahin ang Hangad sa Facebook</a></div><!--/AD:top-->'
BANNER = f'''<!--AD:banner--><a class="ad-banner" href="{FB}" rel="noopener">
<img src="/img/banner-fb.jpg" alt="" width="480" height="480" loading="lazy">
<div class="in"><small>Hangad sa Facebook</small><b>Isang tula araw-araw, para sa mga taong mahalaga sa'yo.</b><span>Doon unang lumalabas ang bawat bagong tula at libreng download.</span><span class="go">Bisitahin ang page</span></div>
</a><!--/AD:banner-->'''

NAV = [("/", "Downloads"), ("/cards/", "Cards"), ("/para-kanino/", "Para kanino?"), ("/tula/", "Mga Tula"), ("/hugot-lines/", "Hugot Lines"), ("/libro/", "Libro")]

def page(path, title, desc, og, body, crumbs=True, jsonld=None, full_title=None, parent=None):
    PAGES.append(path)
    nav = "".join(f'<a href="{u}"{" aria-current=\"page\"" if u == path or (u != "/" and path.startswith(u)) else ""}>{t}</a>' for u, t in NAV)
    back = '' if path == "/" or not crumbs else '<p class="crumb"><a href="/">← Lahat ng libreng downloads</a></p>'
    if parent and crumbs:
        back = f'<p class="crumb"><a href="/">Downloads</a> / <a href="{parent[0]}">{E(parent[1])}</a></p>'
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    t = full_title or f"{title} | Hangad"
    return f'''<!doctype html>
<html lang="tl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(t)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{SITE}{og}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:site_name" content="Hangad">
<meta name="theme-color" content="#161616">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/icon-180.png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="preload" href="/assets/fonts/lora-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css">
{ld}
</head>
<body>
{TOP_AD}
<header class="top">
<div class="wrap">
<a class="brand" href="/"><span class="mark" aria-hidden="true">hangad</span><b>Hangad</b></a>
<nav class="nav" aria-label="Pangunahing menu">{nav}</nav>
</div>
</header>
<main class="wrap">
{back}
{body}
<section class="sharebar" aria-label="Ibahagi ang page">
<p>Ibahagi ang page na ito sa taong makikinabang dito:</p>
<div class="row"><button class="btn ghost" type="button" data-pageshare>Ipadala ang link</button><button class="btn ghost" type="button" data-copylink>Kopyahin ang link</button></div>
</section>
{BANNER}
</main>
<footer class="foot">
<div class="wrap">
<p>Libre ang lahat ng nasa site na ito para sa personal na gamit at pagpapadala. Pakiusap, huwag ibenta. © 2026 Hangad</p>
<nav class="footnav" aria-label="Iba pang page"><a href="/tungkol/">Tungkol sa Hangad</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a><a href="{FB}" rel="noopener">Hangad sa Facebook →</a></nav>
</div>
</footer>
<script src="/assets/site.js"></script>
</body>
</html>
'''

def badge(key):
    return '<span class="new">Bago</span>' if key in NEW else ""

ITEMS = []  # home grid: (key, url, img_rel, alt, title, desc, meta)

# ---------------- card sets (all under /cards/<set>/)
CARD_SETS = []
PREFIX = {}
for k in READY:
    s = sets[k]
    d = s.get("dir", k)
    files, figs = [], []
    for c in s["cards"]:
        src = f"{H}out/{k}/hangad-{k}-{c['id']}.png"
        png = copy(src, f"downloads/{d}/hangad-{k}-{c['id']}.png")
        files.append(src)
        prev = preview(src, f"img/{k}/{c['id']}", (720, 900))
        v = c["verse"].replace("\n", " / ")
        figs.append(f'''<figure class="card" id="{k}-{c['id']}" data-png="{png}" data-file="hangad-{k}-{c['id']}">
<p class="label">{E(c['label'])}</p>
{pic(prev, f"{s['title']}, {c['label']}: {v}", 720, 900)}
<label class="pname"><span>Ilagay ang pangalan (opsyonal)</span><input type="text" maxlength="28" placeholder="hal. Mama Lorna" autocomplete="off"></label>
<div class="row">
<a class="btn" href="{png}" download data-dl>I-download</a>
<button class="btn ghost" type="button" data-share="{png}">Ipadala</button>
</div>
</figure>''')
    z = make_zip(files, f"downloads/{s['zip']}")
    n = len(s["cards"])
    body = f'''<section class="section" style="padding-bottom:16px">
<h1>{E(s['title'])}</h1>
<p class="lead">{E(s['lead'])}</p>
<p class="note">Bago, puwede mo nang ilagay ang pangalan ng padadalhan mo. Isulat ito sa ilalim ng card, tapos i-download o ipadala. Sa phone mo lang ito ginagawa; walang naise-save sa amin.</p>
<a class="btn" href="{z}" download style="align-self:flex-start">{DL}I-download lahat ({n} card, ZIP)</a>
</section>
<section class="cards" aria-label="Mga card">
{chr(10).join(figs)}
</section>
<section class="how">
<h2>Paano ipadala sa Messenger?</h2>
<p>Pindutin ang "Ipadala" sa ilalim ng card, piliin ang Messenger, tapos ang taong gusto mong batiin. Kung walang lumabas, pindutin ang "I-download", tapos i-attach ang larawan mula sa Gallery o Photos.</p>
</section>'''
    write(f"/cards/{k}/", page(f"/cards/{k}/", s["title"], s["desc"], f"/img/{k}/{s['cards'][0]['id']}.jpg", body, parent=("/cards/", "Cards")))
    CARD_SETS.append((k, n))
    ITEMS.append((k, f"/cards/{k}/", f"/img/{k}/{s['cards'][0]['id']}", s["title"], s["title"], s["lead"].split(".")[0] + ".", f"{n} larawan · PNG · may pangalan"))

# ---------------- phone freebies (calendar, wallpapers; dark + light)
def phone_fig(label, alt, src, rel_dir, name):
    png = copy(src, f"downloads/{rel_dir}/{name}.png")
    prev = preview(src, f"img/{rel_dir}/{name}", (432, 960))
    return f'''<figure class="phone">
{pic(prev, alt, 432, 960)}
<p class="label">{E(label)}</p>
<div class="row"><a class="btn" href="{png}" download>I-download</a><button class="btn ghost" type="button" data-share="{png}">Ipadala</button></div>
</figure>'''

HOWTO = '''<section class="how">
<h2>Paano gawing wallpaper?</h2>
<p>I-download ang larawan. Sa Android: buksan sa Gallery, pindutin ang tatlong tuldok, tapos "Set as wallpaper" at piliin ang Lock screen. Sa iPhone: buksan sa Photos, pindutin ang Share, tapos "Use as Wallpaper".</p>
</section>'''

def tabs(dark_html, light_html, zd, zl, what):
    return f'''<div class="tabs" role="tablist">
<button class="tab" role="tab" aria-selected="true" data-tab="dark">Madilim</button>
<button class="tab" role="tab" aria-selected="false" data-tab="light">Maliwanag</button>
</div>
<div data-panel="dark"><p class="dlall"><a class="btn" href="{zd}" download>{DL}I-download lahat ({what}, madilim, ZIP)</a></p><section class="phones">{dark_html}</section></div>
<div data-panel="light" hidden><p class="dlall"><a class="btn" href="{zl}" download>{DL}I-download lahat ({what}, maliwanag, ZIP)</a></p><section class="phones">{light_html}</section></div>'''

cal_d, cal_l, fd, fl = [], [], [], []
for i, (name, text) in enumerate(fb["calendar"], 1):
    n = f"hangad-2027-{i:02d}-{name.lower()}"
    sd, sl = f"{H}out/calendar/{n}.png", f"{H}out/light/calendar/{n}-light.png"
    alt = f"{name} 2027 lock screen calendar: {text.replace('|', ' ')}"
    cal_d.append(phone_fig(name, alt, sd, "kalendaryo-2027", n)); fd.append(sd)
    cal_l.append(phone_fig(name, alt + " (maliwanag)", sl, "kalendaryo-2027", n + "-light")); fl.append(sl)
zd = make_zip(fd, "downloads/hangad-kalendaryo-2027.zip"); zl = make_zip(fl, "downloads/hangad-kalendaryo-2027-light.zip")
pdfcal = copy(H + "extras/hangad-2027-wall-calendar-a4.pdf", "downloads/hangad-2027-wall-calendar-a4.pdf")
body = f'''<section class="section" style="padding-bottom:16px">
<h1>2027 Phone Calendar</h1>
<p class="lead">Isang kalendaryo bawat buwan para sa lock screen mo, may kasamang isang linya ng pag-asa. Pumili ng madilim o maliwanag.</p>
<p class="note">Gusto mo ng nakasabit sa pader? <a href="{pdfcal}" download>I-download ang A4 wall calendar (PDF, 13 pahina)</a>.</p>
</section>
{tabs("".join(cal_d), "".join(cal_l), zd, zl, "12 buwan")}
{HOWTO}'''
write("/kalendaryo-2027/", page("/kalendaryo-2027/", "2027 Phone Calendar", "Libreng 2027 lock screen calendar mula sa Hangad: 12 buwan, madilim o maliwanag, may linya ng pag-asa bawat buwan. May A4 wall calendar din.", "/img/kalendaryo-2027/hangad-2027-01-enero.jpg", body))
ITEMS.append(("kalendaryo-2027", "/kalendaryo-2027/", "/img/kalendaryo-2027/hangad-2027-01-enero", "2027 Phone Calendar", "2027 Calendar", "Para sa lock screen, at A4 para sa pader.", "12 buwan · madilim o maliwanag"))

wp_d, wp_l, fd, fl = [], [], [], []
for sl_, text, credit in fb["wallpapers"]:
    n = f"hangad-wallpaper-{sl_}"
    sd, sl = f"{H}out/wallpapers/{n}.png", f"{H}out/light/wallpapers/{n}-light.png"
    label = text.split("|")[0].rstrip(",.")
    alt = "Phone wallpaper: " + text.replace("|", " ") + (f" (mula sa {credit})" if credit else "")
    wp_d.append(phone_fig(label, alt, sd, "wallpapers", n)); fd.append(sd)
    wp_l.append(phone_fig(label, alt + " (maliwanag)", sl, "wallpapers", n + "-light")); fl.append(sl)
zd = make_zip(fd, "downloads/hangad-wallpapers.zip"); zl = make_zip(fl, "downloads/hangad-wallpapers-light.zip")
nw = len(fb["wallpapers"])
body = f'''<section class="section" style="padding-bottom:16px">
<h1>Phone Wallpapers</h1>
<p class="lead">{nw} paboritong linya mula sa mga tula ng Hangad, para sa lock screen mo. Isang paalala tuwing bubuksan mo ang phone mo.</p>
</section>
{tabs("".join(wp_d), "".join(wp_l), zd, zl, f"{nw} wallpaper")}
{HOWTO}'''
write("/wallpapers/", page("/wallpapers/", "Phone Wallpapers", f"{nw} libreng phone wallpapers na may mga linya mula sa mga tula ng Hangad, madilim o maliwanag.", "/img/wallpapers/hangad-wallpaper-hindi-ka-nahuhuli.jpg", body))
ITEMS.append(("wallpapers", "/wallpapers/", "/img/wallpapers/hangad-wallpaper-hindi-ka-nahuhuli", "Phone Wallpapers", "Phone Wallpapers", "Mga linya mula sa mga tula ng Hangad.", f"{nw} larawan · madilim o maliwanag"))

# ---------------- prayers
pdf = copy(H + "out/hangad-panalangin-sa-gabi.pdf", "downloads/hangad-panalangin-sa-gabi.pdf")
np_ = len(fb["prayers"])
cov = preview(H + "out/panalangin-cover.png", "img/panalangin/cover", (600, 900))
samples = "".join(f'<div class="sample"><small>GABI {i + 1}</small>{E(fb["prayers"][i])}</div>' for i in (0, 8, 15))
body = f'''<section class="section" style="padding-bottom:12px">
<h1>Panalangin sa Gabi</h1>
<p class="lead">{np_} maikling dasal bago matulog, isa para sa bawat gabi ng buwan. Madaling basahin sa phone, o i-print.</p>
</section>
<section class="pdfbox">
{pic(cov, "Cover ng PDF na Panalangin sa Gabi", 600, 851)}
<div class="col">
<div class="row" style="display:flex;flex-wrap:wrap;gap:10px">
<a class="btn" href="{pdf}" download>{DL}I-download ang PDF</a>
<button class="btn ghost" type="button" data-share="{pdf}">Ipadala</button>
</div>
<p class="note">PDF · {np_ + 3} pahina · A5</p>
{samples}
</div>
</section>'''
write("/panalangin/", page("/panalangin/", "Panalangin sa Gabi", f"{np_} maikling dasal bago matulog, libreng PDF mula sa Hangad.", "/img/panalangin/cover.jpg", body))
ITEMS.append(("panalangin", "/panalangin/", "/img/panalangin/cover", "Panalangin sa Gabi", "Panalangin sa Gabi", f"{np_} maikling dasal bago matulog.", f"PDF · {np_ + 3} pahina"))

# ---------------- hugot lines
secs, n = [], 0
for name, lines in hugot:
    items = []
    for text, credit in lines:
        n += 1
        cr = f'<cite>mula sa “{E(credit)}”</cite>' if credit else ""
        items.append(f'<li class="hugot"><p>{E(text)}</p>{cr}<button class="copy" type="button" data-copy="{E(text)}">Kopyahin</button></li>')
    secs.append(f'<section class="hgroup" id="{slug(name)}"><h2>{E(name)}</h2><ul>{"".join(items)}</ul></section>')
chips = "".join(f'<a class="chip" href="#{slug(nm)}">{E(nm)}</a>' for nm, _ in hugot)
body = f'''<section class="section" style="padding-bottom:12px">
<h1>Hugot Lines Tagalog</h1>
<p class="lead">{n} hugot lines mula sa mga tula ng Hangad, tungkol sa pamilya, pag-ibig, kaibigan, at sa sarili. Pindutin ang "Kopyahin" para magamit sa caption o ipadala sa taong naiisip mo.</p>
<div class="tools"><label class="search"><span class="sr">Hanapin</span><input type="search" placeholder="Hanapin: Nanay, Ate, kaibigan..." data-hsearch></label><button class="btn ghost" type="button" data-hrandom>Bigyan mo ako ng isa</button></div>
<div class="chips">{chips}</div>
<div class="randombox" data-hout hidden></div>
</section>
{chr(10).join(secs)}
<p class="note">Gusto mo ng mas mahaba? <a href="/tula/">Basahin ang buong tula</a>, o kunin ang <a href="/wallpapers/">wallpaper</a> ng paborito mong linya.</p>'''
write("/hugot-lines/", page("/hugot-lines/", "Hugot Lines Tagalog", f"{n} hugot lines sa Tagalog mula sa mga tula ng Hangad: pamilya, pag-ibig, kaibigan, breadwinner, at sarili.", "/img/hugot-og.jpg", body, full_title="Hugot Lines Tagalog: mga linya mula sa mga tula ng Hangad"))
preview(H + "extras/hugot-thumb.png", "img/hugot-thumb", (720, 900))
ITEMS.append(("hugot-lines", "/hugot-lines/", "/img/hugot-thumb", "Hugot Lines", "Hugot Lines", "Mga linya mula sa mga tula ng Hangad, handang kopyahin.", f"{n} linya · kopyahin"))

# ---------------- poems (topic pages)
TOPICS = [
    ("ina", "Tula para sa Ina", "Mga tula para kay Nanay, Mama, at sa bawat inang tahimik na nagmamahal.", "tula para sa ina, tula para kay nanay"),
    ("pamilya", "Tula tungkol sa Pamilya", "Mga tula para kay Ate, Lolo, Papa, inaanak, at sa buong pamilya.", "tula tungkol sa pamilya"),
    ("pag-ibig", "Tula tungkol sa Pag-ibig", "Mga tula tungkol sa pagmamahal na buo, sa kilig na hindi nawawala, at sa pagbitaw.", "tula tungkol sa pag-ibig"),
    ("kaibigan", "Tula para sa Kaibigan", "Mga tula para sa kaibigan, katrabaho, at kapitbahay na naging pamilya.", "tula para sa kaibigan"),
    ("sarili", "Tula para sa Sarili", "Mga tula para sa pagod, sa breadwinner, at sa sarili mong hindi sumusuko.", "tula para sa sarili"),
]

def poem_html(p):
    st = [s.split(" / ") for s in p["text"].split(" // ")]
    body = "".join("<p>" + "<br>".join(E(l) for l in s) + "</p>" for s in st)
    plain = p["title"] + "\n\n" + "\n\n".join("\n".join(s) for s in st)
    return f'''<article class="poem" id="{slug(p['title'])}">
<h2>{E(p['title'])}</h2>
<div class="verse">{body}</div>
<p class="pmeta">Unang lumabas sa <a href="{FB}" rel="noopener">Hangad sa Facebook</a></p>
<button class="copy" type="button" data-copy="{E(plain)}">Kopyahin ang tula</button>
</article>'''

idx = []
for t, title, lead, kw in TOPICS:
    ps = [p for p in sorted(poems, key=lambda x: x["date"], reverse=True) if t in p["topics"]]
    other = "".join(f'<a class="chip" href="/tula/{tt}/">{E(tl)}</a>' for tt, tl, *_ in TOPICS if tt != t)
    body = f'''<section class="section" style="padding-bottom:8px">
<h1>{E(title)}</h1>
<p class="lead">{E(lead)}</p>
<div class="chips">{other}</div>
</section>
{''.join(poem_html(p) for p in ps)}
<p class="note">Bawat linggo, may bagong tula na idinadagdag dito. Para sa pinakabago, sundan ang <a href="{FB}" rel="noopener">Hangad sa Facebook</a>.</p>'''
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "inLanguage": "tl",
          "hasPart": [{"@type": "CreativeWork", "name": p["title"], "author": {"@type": "Organization", "name": "Hangad"}, "inLanguage": "tl"} for p in ps]}
    write(f"/tula/{t}/", page(f"/tula/{t}/", title, f"{title}: {len(ps)} orihinal na tulang Tagalog mula sa Hangad. {lead}", "/img/hugot-og.jpg", body, jsonld=ld, full_title=f"{title} | Mga Tagalog na Tula ng Hangad"))
    idx.append(f'<a class="topic" href="/tula/{t}/"><b>{E(title)}</b><span>{len(ps)} tula</span></a>')
body = f'''<section class="section">
<h1>Mga Tula ng Hangad</h1>
<p class="lead">Mga orihinal na tulang Tagalog na unang lumabas sa Hangad sa Facebook. Pumili ng paksa.</p>
<div class="topics">{''.join(idx)}</div>
</section>'''
write("/tula/", page("/tula/", "Mga Tula ng Hangad", "Mga orihinal na tulang Tagalog tungkol sa ina, pamilya, pag-ibig, kaibigan, at sa sarili.", "/img/hugot-og.jpg", body, full_title="Mga Tagalog na Tula: para sa ina, pamilya, pag-ibig, kaibigan | Hangad"))

# ---------------- printables + facebook covers + libro
prints = sorted(glob.glob(H + "extras/prints/*.png"))
pf = []
for p in prints:
    nm = os.path.basename(p)[:-4]
    png = copy(p, f"downloads/printables/{nm}.png")
    prev = preview(p, f"img/printables/{nm}", (480, 600))
    pf.append(f'<figure class="card">{pic(prev, "Poem print " + nm, 480, 600)}<div class="row"><a class="btn" href="{png}" download>I-download (8x10)</a></div></figure>')
pdfp = copy(H + "extras/hangad-poem-prints-a4.pdf", "downloads/hangad-poem-prints-a4.pdf")
zp = make_zip(prints, "downloads/hangad-poem-prints-8x10.zip")
body = f'''<section class="section" style="padding-bottom:16px">
<h1>Para i-print</h1>
<p class="lead">Mga linya ng tula na pwedeng i-frame sa bahay o iregalo. Malaki ang file (8x10, 300 dpi) para malinaw kahit naka-print.</p>
<div class="row" style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn" href="{zp}" download>{DL}Lahat ng 8x10 (ZIP)</a><a class="btn ghost" href="{pdfp}" download>Lahat sa A4 (PDF)</a><a class="btn ghost" href="{pdfcal}" download>2027 wall calendar (A4 PDF)</a></div>
</section>
<section class="cards">{''.join(pf)}</section>'''
write("/printables/", page("/printables/", "Para i-print", "Libreng poem prints ng Hangad (8x10 at A4) at 2027 wall calendar na pwedeng i-print at i-frame.", "/img/printables/" + os.path.basename(prints[0])[:-4] + ".jpg", body))
ITEMS.append(("printables", "/printables/", "/img/printables/" + os.path.basename(prints[3])[:-4], "Para i-print", "Para i-print", "Mga linyang pwedeng i-frame, at A4 wall calendar.", "8x10 · A4 PDF"))

covers = sorted(glob.glob(H + "extras/covers/*.png"))
cf = []
for p in covers:
    nm = os.path.basename(p)[:-4]
    png = copy(p, f"downloads/facebook-covers/{nm}.png")
    prev = preview(p, f"img/facebook-covers/{nm}", (820, 312))
    cf.append(f'<figure class="cover">{pic(prev, "Facebook cover photo " + nm, 820, 312)}<div class="row"><a class="btn" href="{png}" download>I-download</a></div></figure>')
zc = make_zip(covers, "downloads/hangad-facebook-covers.zip")
body = f'''<section class="section" style="padding-bottom:16px">
<h1>Facebook Cover Photos</h1>
<p class="lead">Mga linya ng tula para sa cover photo mo sa Facebook. Nasa gitna ang sulat para hindi maputol sa phone.</p>
<a class="btn" href="{zc}" download style="align-self:flex-start">{DL}I-download lahat ({len(covers)}, ZIP)</a>
</section>
<section class="covers">{''.join(cf)}</section>
<section class="how"><h2>Paano gawing cover photo?</h2><p>I-download ang larawan. Sa Facebook, pumunta sa profile mo, pindutin ang camera icon sa cover photo, tapos "Upload photo" at piliin ang na-download mo.</p></section>'''
write("/facebook-covers/", page("/facebook-covers/", "Facebook Cover Photos", "Libreng Facebook cover photos na may mga linya mula sa mga tula ng Hangad.", "/img/facebook-covers/" + os.path.basename(covers[0])[:-4] + ".jpg", body))
preview(H + "extras/covers-thumb.png", "img/facebook-covers/thumb", (720, 900))
ITEMS.append(("facebook-covers", "/facebook-covers/", "/img/facebook-covers/thumb", "Facebook Cover Photos", "Facebook Covers", "Linya ng tula para sa cover photo mo.", f"{len(covers)} larawan · PNG"))

body = f'''<section class="section">
<h1>Mga Libro ng Hangad</h1>
<p class="lead">Ang Hangad Poetry Collection: mga tula ng Hangad sa Filipino, may kasamang bersyon sa English.</p>
<div class="book">
<a href="{AMAZON}" rel="noopener" class="cover-img"><img src="/img/books/kapit-lang.jpg" alt="Cover ng librong Kapit Lang: Hold On, Hangad Poetry Collection Book 1" width="400" height="640"></a>
<div class="text">
<h2>Kapit Lang: Hold On</h2>
<p>Book 1. Mga tula ng pag-asa, pananampalataya at lakas, sa Filipino at English. Kindle, paperback at hardcover.</p>
<div class="row" style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn" href="{AMAZON}" rel="noopener">Tingnan sa Amazon</a></div>
<p class="note">Darating din ang mga susunod na libro. Abangan sa Hangad sa Facebook.</p>
</div>
</div>
</section>'''
write("/libro/", page("/libro/", "Mga Libro ng Hangad", "Kapit Lang: Hold On, Hangad Poetry Collection Book 1. Mga tula ng pag-asa sa Filipino at English, sa Amazon.", "/img/books/kapit-lang.jpg", body))
preview(H + "extras/libro-thumb.png", "img/books/thumb", (720, 900))
ITEMS.append(("libro", "/libro/", "/img/books/thumb", "Kapit Lang, Hangad Poetry Collection Book 1", "Mga Libro ng Hangad", "Kapit Lang: mga tula ng pag-asa, sa Filipino at English.", "Kindle · paperback · hardcover"))

# ---------------- para kanino
WHO = [
    ("Nanay", lambda k, i: i == "nanay" and k != "pakikiramay"),
    ("Tatay", lambda k, i: i == "tatay" and k != "pakikiramay"),
    ("Ate", lambda k, i: i == "ate"),
    ("Kuya", lambda k, i: i == "kuya"),
    ("Kapatid", lambda k, i: i == "kapatid"),
    ("Asawa o mahal", lambda k, i: i in ("mahal", "asawa") and k != "pakikiramay"),
    ("Anak", lambda k, i: i == "anak" and k != "pakikiramay"),
    ("Lolo at Lola", lambda k, i: i in ("lolo-lola", "lolo")),
    ("Kaibigan", lambda k, i: i == "kaibigan" and k != "pakikiramay"),
    ("Katrabaho", lambda k, i: i == "katrabaho"),
    ("Tita, Ninang, Inaanak", lambda k, i: i in ("tita", "ninang", "inaanak")),
    ("Kumare at kapitbahay", lambda k, i: i in ("kumare", "kapitbahay")),
    ("Teacher", lambda k, i: i == "teacher"),
    ("OFW at nasa malayo", lambda k, i: i in ("malayo", "ofw") or k == "paalis"),
    ("Single mom", lambda k, i: i == "single-mom"),
    ("Sarili", lambda k, i: i == "sarili"),
    ("Nagluluksa o may pinagdadaanan", lambda k, i: k == "pakikiramay" or i == "pinagdadaanan"),
]
groups, chips = [], []
for who, f in WHO:
    hits = [(k, c) for k in READY for c in sets[k]["cards"] if f(k, c["id"])]
    if not hits:
        continue
    sid = slug(who)
    chips.append(f'<a class="chip" href="#{sid}">{E(who)}</a>')
    tiles = "".join(f'<a class="tile" href="/cards/{k}/#{k}-{c["id"]}">{pic(f"/img/{k}/{c["id"]}", c["label"], 720, 900)}<span>{E(sets[k]["title"])}</span></a>' for k, c in hits)
    groups.append(f'<section class="who" id="{sid}"><h2>Para kay/sa {E(who)}</h2><div class="tiles">{tiles}</div></section>')
body = f'''<section class="section" style="padding-bottom:8px">
<h1>Para kanino?</h1>
<p class="lead">Piliin kung para kanino, at makikita mo ang lahat ng card para sa kanya, mula Pasko hanggang kaarawan.</p>
<div class="chips">{''.join(chips)}</div>
</section>
{''.join(groups)}
<p class="note">May mga hugot lines at tula din para sa kanila: <a href="/hugot-lines/">Hugot Lines</a> · <a href="/tula/">Mga Tula</a></p>'''
write("/para-kanino/", page("/para-kanino/", "Para kanino?", "Hanapin ang libreng card para kay Nanay, Tatay, Ate, Kuya, asawa, anak, kaibigan, katrabaho, OFW, at iba pa.", "/img/pasko/nanay.jpg", body))

# ---------------- cards hub
CARD_ORDER = ["pasko", "bagong-taon", "kaarawan", "puso", "paalis", "pakikiramay"]
by0 = {i[0]: i for i in ITEMS}
corder = [k for k in CARD_ORDER if k in by0] + [k for k, _ in CARD_SETS if k not in CARD_ORDER]
ctiles = []
for k in corder:
    _, url, img, alt, title, desc, meta = by0[k]
    ctiles.append(f'<a class="item" href="{url}">{badge(k)}{pic(img, alt, 720, 900)}<div class="in"><b>{E(title)}</b><span>{E(desc)}</span><small>{E(meta)}</small></div></a>')
total = sum(n for _, n in CARD_SETS)
body = f'''<section class="section" style="padding-bottom:8px">
<h1>Cards</h1>
<p class="lead">Mga card na may maikling tula para sa bawat okasyon. Pumili ng okasyon, ilagay ang pangalan kung gusto mo, tapos i-download o ipadala.</p>
<div class="chips">{"".join(f'<a class="chip" href="/cards/{k}/">{E(sets[k]["title"])}</a>' for k in corder)}</div>
</section>
<section class="section" aria-label="Mga okasyon">
<div class="grid">{"".join(ctiles)}</div>
</section>
<p class="note">Hanapin ayon sa tao: <a href="/para-kanino/">Para kanino?</a></p>'''
write("/cards/", page("/cards/", "Cards", f"{total} libreng card na may maikling tula: Pasko, Bagong Taon, kaarawan, pag-ibig, paalam at pakikiramay. May pangalan pa.", f"/img/pasko/{sets['pasko']['cards'][0]['id']}.jpg", body))
ITEMS.append(("cards", "/cards/", f"/img/pasko/{sets['pasko']['cards'][0]['id']}", "Cards", "Cards", "Pasko, Bagong Taon, kaarawan, pag-ibig, paalam at pakikiramay.", f"{len(corder)} okasyon · {total} card · may pangalan"))

# old card URLs (before /cards/) keep working
open(os.path.join(R, "_redirects"), "w").write("".join(f"/{k}/ /cards/{k}/ 301\n/{k} /cards/{k}/ 301\n" for k, _ in CARD_SETS))
for k, _ in CARD_SETS:
    old = os.path.join(R, k, "index.html")
    if os.path.exists(old):
        os.remove(old)
        try: os.rmdir(os.path.join(R, k))
        except OSError: pass

# ---------------- home
preview(H + "photos/pasko/malayo.png", "img/pasko/hero", (1200, 800))
preview(H + "extras/hugot-thumb.png", "img/hugot-thumb", (720, 900))
preview(H + "extras/kapit-lang-cover.jpg", "img/books/kapit-lang", (400, 640))
order = ["cards", "hugot-lines", "kalendaryo-2027", "wallpapers", "panalangin", "facebook-covers", "printables"]
by = {i[0]: i for i in ITEMS}
grid = []
for k in order:
    if k not in by:
        continue
    _, url, img, alt, title, desc, meta = by[k]
    w, h = (720, 900)
    grid.append(f'<a class="item" href="{url}">{badge(k)}{pic(img, alt, w, h)}<div class="in"><b>{E(title)}</b><span>{E(desc)}</span><small>{E(meta)}</small></div></a>')
latest = [by[k] for k in corder + order if k in by and k in NEW]
strip = "".join(f'<a href="{u}">{E(t)}</a>' for _, u, _, _, t, _, _ in latest)
who_chips = "".join(f'<a class="chip" href="/para-kanino/#{slug(w)}">{E(w)}</a>' for w, _ in WHO[:10])
body = f'''<section class="hero">
<div class="text">
<p class="eyebrow">Libreng downloads</p>
<h1>Mga tula para sa mga taong mahalaga sa'yo.</h1>
<p class="lead">I-save, gamitin, o ipadala. Libre lahat, walang sign-up. Puwede mo pang ilagay ang pangalan ng padadalhan mo.</p>
</div>
<div class="feature">
{pic("/img/pasko/hero", "Itim at puting larawan ng mesa ng Noche Buena na may bakanteng upuan", 1200, 800, lazy=False)}
<div class="in">
<span class="tag">Ngayong Disyembre</span>
<h2>Pasko 2026 Cards</h2>
<p>{len(sets["pasko"]["cards"])} maiikling tula para kay Nanay, Tatay, Ate, sa kaibigan, sa nasa malayo, at sa may pinagdadaanan.</p>
<a class="btn light" href="/cards/pasko/" style="align-self:flex-start">Tingnan ang mga card</a>
</div>
</div>
</section>
<section class="latest" aria-label="Bago sa site"><b>Bago:</b> {strip}</section>
<section class="section" aria-labelledby="kanino" style="padding-bottom:8px">
<h2 id="kanino">Para kanino?</h2>
<div class="chips">{who_chips}<a class="chip" href="/para-kanino/">Iba pa →</a></div>
</section>
<section class="section" aria-labelledby="lahat">
<h2 id="lahat">Lahat ng libreng downloads</h2>
<div class="grid">{''.join(grid)}</div>
</section>
<section class="quote">
<p class="q">"Trabaho lang ang pinasok ko,<br>pero kaibigan ang naiuwi ko."</p>
<small>mula sa "<a href="/tula/kaibigan/#para-sa-katrabahong-naging-kaibigan">Para Sa Katrabahong Naging Kaibigan</a>"</small>
</section>
<section class="book" id="libro">
<a href="{AMAZON}" rel="noopener" class="cover-img"><img src="/img/books/kapit-lang.jpg" alt="Cover ng librong Kapit Lang: Hold On, Hangad Poetry Collection Book 1" width="400" height="640" loading="lazy"></a>
<div class="text">
<h2>Gusto mo pa ng tula?</h2>
<p>Hangad Poetry Collection, Book 1: <i>Kapit Lang</i>. Mga tula ng pag-asa, sa Filipino at English. Kindle, paperback at hardcover.</p>
<p><a href="{AMAZON}" rel="noopener" style="font-weight:600">Tingnan sa Amazon →</a></p>
</div>
</section>'''
ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "Hangad", "url": SITE + "/", "inLanguage": "tl",
      "publisher": {"@type": "Organization", "name": "Hangad", "sameAs": [FB]}}
write("/", page("/", "Hangad: Libreng Downloads", "Libreng Pasko, Bagong Taon, birthday at iba pang card na may maikling tula, phone wallpapers, hugot lines, at dasal mula sa Hangad. May pangalan pa.", "/img/og-pasko.jpg", body, jsonld=ld, full_title="Hangad: libreng card, wallpaper at hugot lines sa Tagalog"))

# ---------------- about / privacy / terms / 404
write("/tungkol/", page("/tungkol/", "Tungkol sa Hangad", "Ang Hangad ay Facebook page ng mga orihinal na tulang Filipino tungkol sa pamilya, pag-ibig, pagkakaibigan at sa sarili.", "/img/og-pasko.jpg", f'''<section class="section prose">
<h1>Tungkol sa Hangad</h1>
<p>Ang Hangad ay isang Facebook page ng mga orihinal na tulang Filipino: para kay Nanay at Tatay, sa Ate na breadwinner, sa kaibigang hindi umalis, sa OFW na binibilang ang mga tulog bago umuwi, at sa sarili mong pagod pero lumalaban pa rin.</p>
<p>Ang site na ito ang tahanan ng mga libreng download ng Hangad: mga card na may maikling tula, wallpaper, hugot lines, dasal at iba pa. Libre lahat, at walang kailangang sign-up.</p>
<p>Ang mga tula ay may kasamang libro na rin: ang <a href="/libro/">Hangad Poetry Collection</a>.</p>
<h2>Makipag-ugnayan</h2>
<p>Mag-message sa <a href="{FB}" rel="noopener">Hangad sa Facebook</a>.</p>
<h2>QR code ng site</h2>
<p>Para sa mga gustong magbahagi nang naka-print: <a href="/img/qr-hangad-site.png" download>i-download ang QR code</a>.</p>
<img src="/img/qr-hangad-site.png" alt="QR code papunta sa hangad-site.pages.dev" width="240" height="240" style="width:180px">
</section>'''))
write("/privacy/", page("/privacy/", "Privacy", "Paano pinangangalagaan ng site ng Hangad ang privacy mo.", "/img/og-pasko.jpg", '''<section class="section prose">
<h1>Privacy</h1>
<p>Walang account, walang sign-up, at hindi kami humihingi ng email.</p>
<p><b>Pangalan sa card.</b> Kapag naglagay ka ng pangalan sa card, sa phone o computer mo lang ginagawa ang larawan. Hindi ito ipinapadala o sine-save sa amin.</p>
<p><b>Cookies.</b> Hindi gumagamit ang site ng sarili nitong cookies o ng advertising trackers.</p>
<p><b>Hosting.</b> Naka-host ang site sa Cloudflare Pages. Gaya ng lahat ng website, may teknikal na record ang server ng mga pagbisita (hal. oras at uri ng browser) para gumana at maprotektahan ang site.</p>
<p><b>Mga link.</b> May mga link papunta sa Facebook at Amazon. May sariling privacy policy ang mga site na iyon.</p>
<p>Huling na-update: ''' + TODAY + '''</p>
</section>'''))
write("/terms/", page("/terms/", "Terms", "Mga patakaran sa paggamit ng libreng downloads ng Hangad.", "/img/og-pasko.jpg", '''<section class="section prose">
<h1>Terms</h1>
<p><b>Libre para sa personal na gamit.</b> Puwede mong i-download, i-print, gamiting wallpaper o cover photo, at ipadala sa pamilya at kaibigan ang lahat ng nasa site na ito.</p>
<p><b>Huwag ibenta.</b> Bawal ibenta o gamitin sa produkto (hal. damit, tasa, naka-print na card na ibinebenta) ang mga tula, larawan at file nang walang pahintulot ng Hangad.</p>
<p><b>Huwag alisin ang credit.</b> Pakiusap, huwag tanggalin ang "hangad" at facebook.com/HangadPoetry sa mga file. Kapag nagkopya ng tula o hugot line, isama ang "Hangad".</p>
<p>© 2026 Hangad. Lahat ng tula ay orihinal na akda ng Hangad.</p>
<p>Huling na-update: ''' + TODAY + '''</p>
</section>'''))
nf = page("/404.html", "Hindi mahanap", "Hindi mahanap ang page.", "/img/og-pasko.jpg", '''<section class="section">
<h1>Hindi mahanap ang pahinang ito.</h1>
<p class="lead">Baka nailipat na. Narito ang mga pinakabinibisita:</p>
<div class="chips"><a class="chip" href="/cards/">Cards</a><a class="chip" href="/cards/pasko/">Pasko cards</a><a class="chip" href="/cards/kaarawan/">Birthday cards</a><a class="chip" href="/hugot-lines/">Hugot lines</a><a class="chip" href="/wallpapers/">Wallpapers</a><a class="chip" href="/para-kanino/">Para kanino?</a></div>
</section>''', crumbs=False)
PAGES.remove("/404.html")
open(os.path.join(R, "404.html"), "w").write(nf)

# ---------------- manifest, robots, sitemap
open(os.path.join(R, "manifest.webmanifest"), "w").write(json.dumps({
    "name": "Hangad: Libreng Downloads", "short_name": "Hangad", "start_url": "/", "display": "standalone",
    "background_color": "#F6F4F0", "theme_color": "#161616", "lang": "tl",
    "icons": [{"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, ensure_ascii=False, indent=1))
open(os.path.join(R, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
urls = "".join(f"<url><loc>{SITE}{p}</loc><lastmod>{TODAY}</lastmod></url>" for p in sorted(set(PAGES)))
open(os.path.join(R, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
print("built", len(PAGES), "pages; sets:", READY)
