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
SUBSTACK = "https://hangadpoetry.substack.com/"
AMAZON = "https://www.amazon.com/dp/B0HKYKTRD8"
AMAZON2 = "https://www.amazon.com/dp/B0HQ1TTZK8"  # Tahanan, Book 2 (live Dec 2, 2026)
AMAZON3 = "https://www.amazon.com/dp/B0HY3CNMZL"  # Ikaw Pa Rin, Book 3 paperback (live Dec 28, 2026)
AMAZON_SERIES = "https://www.amazon.com/dp/B0H4W5JWXW"  # series page, all books
TODAY = date.today().isoformat()
E = html.escape

sets = json.load(open(H + "sets.json"))
fb = json.load(open(H + "freebies.json"))
hugot = json.load(open(H + "hugot.json"))
poems = json.load(open(H + "poems.json"))
PAGES = []  # for sitemap

# sets that are complete (all card renders present) get published
def card_meta(k):
    mp = f"{H}out/{k}/meta.json"
    return json.load(open(mp)) if os.path.exists(mp) else {}

def card_files(k, cid):
    """[(design info or None, source path)] for one card."""
    m = card_meta(k).get(cid)
    if m:
        return [(d, f"{H}out/{k}/hangad-{k}-{cid}-{d['style']}.jpg") for d in m]
    return [(None, f"{H}out/{k}/hangad-{k}-{cid}.png")]

def has_card(k, cid):
    return all(os.path.exists(f) for _, f in card_files(k, cid))

def set_ready(k):
    return all(has_card(k, c["id"]) for c in sets[k]["cards"])
if os.environ.get("PARTIAL"):  # test builds while photos are still coming in: publish only rendered cards
    for k in sets:
        sets[k]["cards"] = [c for c in sets[k]["cards"] if has_card(k, c["id"])]
READY = [k for k in sets if sets[k]["cards"] and set_ready(k)]
NEW = {"wall-art", "printables", "wallpapers", "facebook-covers", "panalangin", "binyag", "bagong-bahay", "retirement", "bagong-taon", "komiks"}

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
</a><!--/AD:banner-->
<p class="substack-line">Gusto mo ring basahin ang mga tula sa English? <a href="{SUBSTACK}" rel="noopener">Nasa Substack ang Hangad →</a></p>'''

NAV = [("/cards/", "Greeting Cards"), ("/para-kanino/", "Para kanino?"), ("/libro/", "Libro")]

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
<link rel="stylesheet" href="/assets/style.css?v=20261229d">
{ld}
</head>
<body{' class="home"' if path == "/" else ""}>
{"" if path == "/" else TOP_AD}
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
<p>I-share ang page na ito sa taong makikinabang:</p>
<div class="row"><button class="btn ghost" type="button" data-pageshare>Share link</button><button class="btn ghost" type="button" data-copylink>Copy link</button></div>
</section>
{BANNER}
</main>
<footer class="foot">
<div class="wrap">
<p>Libre ang lahat ng nasa site na ito para sa personal na gamit at pagpapadala. Pakiusap, huwag ibenta. © 2026 Hangad</p>
<nav class="footnav" aria-label="Iba pang page"><a href="/tungkol/">Tungkol sa Hangad</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a><a href="{FB}" rel="noopener">Hangad sa Facebook →</a><a href="{SUBSTACK}" rel="noopener">Hangad sa Substack →</a></nav>
</div>
</footer>
<script src="/assets/site.js?v=20261229d"></script>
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
    files, figs, by_style = [], [], {}
    for c in s["cards"]:
        v = c["verse"].replace("\n", " / ")
        designs = []
        for i, (m, src) in enumerate(card_files(k, c["id"])):
            fn = os.path.basename(src)
            url = copy(src, f"downloads/{d}/{fn}")
            sfx = f"-{m['style']}" if m and i else ""
            prev = preview(src, f"img/{k}/{c['id']}{sfx}", (720, 900))
            attr = f' data-pill="{m["pill"]},{m["color"]},{m["top"]}"' if m else ""
            designs.append(dict(m=m, src=src, url=url, prev=prev, attr=attr, file=os.path.splitext(fn)[0]))
            if m and m["style"] != "painted":
                by_style.setdefault((m["style"], m["label"]), []).append(src)
            elif not m:
                files.append(src)
        first = designs[0]
        chips = ""
        if len(designs) > 1:
            btns = []
            for i, x in enumerate(designs):
                th = preview(x["src"], f"img/{k}/thumb/{c['id']}-{x['m']['style']}", (144, 180))
                btns.append(f'<button type="button" class="sty" aria-pressed="{"true" if not i else "false"}" data-png="{x["url"]}" data-prev="{x["prev"]}" data-file="{x["file"]}"{x["attr"].replace("data-pill", "data-pill")}><img src="{th}.jpg" alt="" width="144" height="180" loading="lazy"><span>{E(x["m"]["label"])}</span></button>')
            chips = f'<div class="styles" role="group" aria-label="Pumili ng disenyo">{"".join(btns)}</div>\n'
        figs.append(f'''<figure class="card" id="{k}-{c['id']}" data-png="{first['url']}" data-file="{first['file']}"{first['attr']}>
<p class="label">{E(c['label'])}</p>
{pic(first['prev'], f"{s['title']}, {c['label']}: {v}", 720, 900)}
{chips}<label class="pname"><span>Lagyan ng pangalan (optional)</span><input type="text" maxlength="28" placeholder="hal. Mama Lorna" autocomplete="off"></label>
<div class="row">
<a class="btn" href="{first['url']}" download data-dl>I-download</a>
<button class="btn ghost" type="button" data-share="{first['url']}">Share</button>
</div>
</figure>''')
    if by_style:
        base = s["zip"][:-4]
        zbtns = []
        for i, ((st, lab), fs) in enumerate(sorted(by_style.items(), key=lambda kv: ["watercolor", "gold", "paper"].index(kv[0][0]))):
            zz = make_zip(sorted(fs), f"downloads/{base}{'' if not i else '-' + st}.zip")
            zbtns.append(f'<a class="btn{" ghost" if i else ""}" href="{zz}" download>{DL}{lab} ({len(fs)} cards, ZIP)</a>')
        zips_html = '<p class="note">I-download lahat ng card sa isang disenyo:</p>\n<div style="display:flex;flex-wrap:wrap;gap:10px">' + "".join(zbtns) + '</div>'
    else:
        z = make_zip(files, f"downloads/{s['zip']}")
        zips_html = f'<a class="btn" href="{z}" download style="align-self:flex-start">{DL}I-download lahat ({len(s["cards"])} cards, ZIP)</a>'
    n = len(s["cards"])
    body = f'''<section class="section" style="padding-bottom:16px">
<h1>{E(s['title'])}</h1>
<p class="lead">{E(s['lead'])}</p>
<p class="note">Bago, puwede mo nang ilagay ang pangalan ng padadalhan mo. Isulat ito sa ilalim ng card, tapos i-download o ipadala. Sa phone mo lang ito ginagawa; walang naise-save sa amin.</p>
{zips_html}
</section>
<section class="cards" aria-label="Mga card">
{chr(10).join(figs)}
</section>
<section class="how">
<h2>Paano ipadala sa Messenger?</h2>
<p>I-tap ang "Share" sa ilalim ng card, piliin ang Messenger, tapos ang taong gusto mong batiin. Kung walang lumabas, i-tap ang "I-download", tapos i-attach ang larawan mula sa Gallery o Photos.</p>
</section>'''
    write(f"/cards/{k}/", page(f"/cards/{k}/", s["title"], s["desc"], f"/img/{k}/{s['cards'][0]['id']}.jpg", body, parent=("/cards/", "Greeting Cards")))
    CARD_SETS.append((k, n))
    ITEMS.append((k, f"/cards/{k}/", f"/img/{k}/{s['cards'][0]['id']}", s["title"], s["title"], s["lead"].split(".")[0] + ".", f"{n} cards · lagyan ng pangalan"))

# ---------------- phone freebies (calendar, wallpapers; dark + light)
def phone_fig(label, alt, src, rel_dir, name):
    png = copy(src, f"downloads/{rel_dir}/{name}{os.path.splitext(src)[1]}")
    prev = preview(src, f"img/{rel_dir}/{name}", (432, 960))
    return f'''<figure class="phone">
{pic(prev, alt, 432, 960)}
<p class="label">{E(label)}</p>
<div class="row"><a class="btn" href="{png}" download>I-download</a><button class="btn ghost" type="button" data-share="{png}">Share</button></div>
</figure>'''

HOWTO = '''<section class="how">
<h2>Paano gawing wallpaper?</h2>
<p>I-download ang image. Sa Android: buksan sa Gallery, i-tap ang three dots, tapos "Set as wallpaper" at piliin ang Lock screen. Sa iPhone: buksan sa Photos, pindutin ang Share, tapos "Use as Wallpaper".</p>
</section>'''

# ---------------- mockups (Dec 3): ChatGPT scenes with a green placeholder + real designs, made by /home/claude/hangad/mock_comp.py
MK = H + "mockups/out/"
def mock_tile(name):
    src = MK + name + ".jpg"; im = Image.open(src).convert("RGB"); w, h = im.size
    tw = min(w, int(h * 0.8)); th = int(tw / 0.8); l = (w - tw) // 2; t = max(0, (h - th) // 2)
    cp = MK + "tile-" + name + ".jpg"; im.crop((l, t, l + tw, t + th)).save(cp, quality=90)
    return preview(cp, "img/mockups/tile-" + name, (720, 900))
def mock_hero(names, alt):
    figs = ""
    for n in names:
        rel = preview(MK + n + ".jpg", "img/mockups/" + n, (1000, 1250)); w_, h_ = Image.open(R + rel + ".jpg").size
        figs += f'<figure class="mock">{pic(rel, alt, w_, h_)}</figure>'

    return f'<div class="mockrow n{len(names)}">{figs}</div>'
MOCKS = {"cards": (["share-send"], "Halimbawa: ipinapadala kay Nanay ang birthday card ng Hangad sa chat"),
         "wall-art": (["wa_sala", "wa_kwarto", "wa_kainan"], "Halimbawa: wall art ng Hangad na naka-frame sa sala, kwarto at kainan"),
         "printables": (["calendar", "planner"], "Halimbawa: 2027 wall calendar at planner ng Hangad"),
         "wallpapers": (["phone"], "Halimbawa: phone wallpaper ng Hangad sa isang phone"),
         "panalangin": (["tablet"], "Halimbawa: isang araw ng Panalangin booklet ng Hangad sa tablet, may rosaryo at kape"),
         "facebook-covers": (["laptop"], "Halimbawa: Facebook cover ng Hangad sa isang laptop")}
MOCKHERO = {k: mock_hero(*v) for k, v in MOCKS.items()}
MOCKTILE = {k: mock_tile(v[0][0]) for k, v in MOCKS.items()}

def tabs(dark_html, light_html, zd, zl, what, photo_html="", zp="", ph_label="Photo"):
    ph_tab = f'<button class="tab" role="tab" aria-selected="false" data-tab="photo">{ph_label}</button>' if photo_html else ""
    ph_panel = f'''<div data-panel="photo" hidden><p class="dlall"><a class="btn" href="{zp}" download>{DL}I-download lahat ({what}, {ph_label.lower()}, ZIP)</a></p><section class="phones">{photo_html}</section></div>''' if photo_html else ""
    return f'''<div class="tabs" role="tablist">
<button class="tab" role="tab" aria-selected="true" data-tab="dark">Dark</button>
<button class="tab" role="tab" aria-selected="false" data-tab="light">Light</button>
{ph_tab}
</div>{ph_panel}
<div data-panel="dark"><p class="dlall"><a class="btn" href="{zd}" download>{DL}I-download lahat ({what}, dark, ZIP)</a></p><section class="phones">{dark_html}</section></div>
<div data-panel="light" hidden><p class="dlall"><a class="btn" href="{zl}" download>{DL}I-download lahat ({what}, light, ZIP)</a></p><section class="phones">{light_html}</section></div>'''

cal_a, fa = [], []
for i, (name, text) in enumerate(fb["calendar"], 1):
    sa = f"{H}phone2/lsc/hangad-2027-{i:02d}-{name.lower()}-liwayway.jpg"
    alt = f"{name} 2027 lock screen calendar: {text.replace('|', ' ')}"
    cal_a.append(phone_fig(name, alt, sa, "kalendaryo-2027", f"hangad-2027-{i:02d}-{name.lower()}-liwayway")); fa.append(sa)
za = make_zip(fa, "downloads/hangad-kalendaryo-2027.zip")
cal_d = cal_a
body = f'''<section class="section" style="padding-bottom:16px">
<h1>2027 Lock Screen Calendar</h1>
<p class="lead">Isang kalendaryo bawat buwan para sa lock screen mo, may painted na tanawin, isang linya ng pag-asa at mga holiday sa Pilipinas.</p>
<p class="dlall"><a class="btn" href="{za}" download>{DL}I-download lahat (12 buwan, ZIP)</a></p>
<p class="note">Gusto mo ng naka-print? Nasa <a href="/printables/">Calendars at Planners</a> ang mga A4 wall calendar.</p>
</section>
<section class="phones">{"".join(cal_a)}</section>
{HOWTO}'''
write("/wallpapers/kalendaryo-2027/", page("/wallpapers/kalendaryo-2027/", "2027 Lock Screen Calendar", "Libreng 2027 lock screen calendar mula sa Hangad: 12 buwan, dark o light, may linya ng pag-asa bawat buwan. ", "/img/kalendaryo-2027/hangad-2027-01-enero-liwayway.jpg", body, parent=("/wallpapers/", "Phone Wallpapers")))
CAL_PREV = "".join((cal_a or cal_d)[:4])
ITEMS.append(("kalendaryo-2027", "/wallpapers/kalendaryo-2027/", "/img/kalendaryo-2027/hangad-2027-01-enero-liwayway", "2027 Phone Calendar", "2027 Calendar", "Para sa lock screen, plus A4 wall calendar.", "12 months · painted"))

WG = []
WG_LEAD = {"Pag-asa at Lakas": "Para sa mga araw na gusto mo nang sumuko.", "Pamilya": "Para kay Nanay, Tatay, sa kapatid at sa buong tahanan.",
           "Pag-ibig": "Para sa mahal mo, at sa minsang minahal.", "Pananampalataya": "Maikling dasal at paalala na hindi ka nag-iisa.",
           "Pasko": "Mga linya para sa Kapaskuhan.", "Para sa Sarili": "Paalala na sapat ka, at puwede kang magpahinga."}
WP_SHOW = 4
hub_secs, nw = [], 0
for g in WG:
    ws = [w for w in fb["wallpapers"] if (w[3] if len(w) > 3 else "Lahat") == g]
    if not ws:
        continue
    sg = slug(g)
    wp_d, wp_l, fd, fl, hub = [], [], [], [], []
    wp_p, fp = [], []
    for w in ws:
        sl_, text, credit = w[0], w[1], w[2]
        n = f"hangad-wallpaper-{sl_}"
        sd, sl = f"{H}out/wallpapers/{n}.png", f"{H}out/light/wallpapers/{n}-light.png"
        label = text.split("|")[0].rstrip(",.")
        alt = "Phone wallpaper: " + text.replace("|", " ") + (f" (mula sa {credit})" if credit else "")
        fig = phone_fig(label, alt, sd, "wallpapers", n)
        wp_d.append(fig); fd.append(sd)
        wp_l.append(phone_fig(label, alt + " (maliwanag)", sl, "wallpapers", n + "-light")); fl.append(sl)
        sp = f"{H}out/photo/wallpapers/{n}-photo.jpg"
        if os.path.exists(sp):
            wp_p.append(phone_fig(label, alt + " (may larawan)", sp, "wallpapers", n + "-photo")); fp.append(sp)
        if len(hub) < WP_SHOW:
            hub.append(fig)
    zd = make_zip(fd, f"downloads/hangad-wallpapers-{sg}.zip"); zl = make_zip(fl, f"downloads/hangad-wallpapers-{sg}-light.zip")
    zp = make_zip(fp, f"downloads/hangad-wallpapers-{sg}-photo.zip") if fp else ""
    others = "".join(f'<a class="chip" href="/wallpapers/{slug(o)}/">{E(o)}</a>' for o in WG if o != g)
    body = f'''<section class="section" style="padding-bottom:16px">
<h1>Wallpapers: {E(g)}</h1>
<p class="lead">{len(ws)} phone wallpapers. {E(WG_LEAD.get(g, ""))} Dark, light o may photo, ikaw ang bahala.</p>
</section>
{tabs("".join(wp_d), "".join(wp_l), zd, zl, f"{len(ws)} wallpapers", "".join(wp_p), zp)}
<section class="section"><h2>Iba pang wallpapers</h2><div class="chips">{others}</div></section>
{HOWTO}'''
    first = f"hangad-wallpaper-{ws[0][0]}"
    write(f"/wallpapers/{sg}/", page(f"/wallpapers/{sg}/", f"Wallpapers: {g}", f"{len(ws)} libreng phone wallpaper ng Hangad: {g.lower()}. Dark, light o may photo.", f"/img/wallpapers/{first}.jpg", body, parent=("/wallpapers/", "Phone Wallpapers")))
    hub_secs.append(f'''<section class="section wgroup"><div class="subhead"><h2><a href="/wallpapers/{sg}/">{E(g)}</a> <span class="sub-count">{len(ws)}</span></h2><a href="/wallpapers/{sg}/" class="more">See more →</a></div>
<p class="note" style="margin-top:0">{E(WG_LEAD.get(g, ""))}</p>
<section class="phones">{"".join(hub)}</section></section>''')
# ---- new sets (Dec 2): abstract, Pasko at Bagong Taon, home screen (made by /home/claude/hangad/phone2.py)
WPMAP = {w[0]: w for w in fb["wallpapers"]}
def set_label(f):
    b = os.path.basename(f)[:-4]
    if b.startswith("hangad-homescreen-"):
        pt, pal = b[len("hangad-homescreen-"):].split("-")
        return {"arches": "Arches", "hills": "Hills", "leaves": "Leaves"}[pt] + " · " + pal.capitalize(), f"Home screen wallpaper: {pt}, {pal}"
    sl = b[len("hangad-wallpaper-"):]
    for suf in ("-bagong-taon", "-pasko", "-abstract", "-painterly", "-liwayway"):
        if sl.endswith(suf): sl = sl[:-len(suf)]
    t = WPMAP[sl][1]
    return t.split("|")[0].rstrip(",."), "Phone wallpaper: " + t.replace("|", " ")
P2 = H + "phone2/"
NEWSETS = [("liwayway", "Liwayway", "Mga painted na tanawin ng liwayway at hapon, kapareho ng Wall Art. Walang teksto, larawan lang.", "liwayway/*.jpg"),
]
new_secs = []
for sg, title, lead, pat in NEWSETS:
    files = sorted(glob.glob(P2 + pat))
    if not files: continue
    figs = []
    for f in files:
        lab, alt = set_label(f); figs.append(phone_fig(lab, alt, f, "wallpapers/" + sg, os.path.basename(f)[:-4]))
    z = make_zip(files, f"downloads/hangad-wallpapers-{sg}.zip")
    body = f'''<section class="section" style="padding-bottom:16px">
<h1>Wallpapers: {E(title)}</h1>
<p class="lead">{len(files)} phone wallpapers. {E(lead)}</p>
<p class="dlall"><a class="btn" href="{z}" download>{DL}I-download lahat ({len(files)}, ZIP)</a></p>
</section>
<section class="phones">{"".join(figs)}</section>
{HOWTO}'''
    write(f"/wallpapers/{sg}/", page(f"/wallpapers/{sg}/", f"Wallpapers: {title}", f"{len(files)} libreng phone wallpaper ng Hangad: {title.lower()}. {lead}", f"/img/wallpapers/{sg}/{os.path.basename(files[0])[:-4]}.jpg", body, parent=("/wallpapers/", "Phone Wallpapers")))
    new_secs.append(f'''<section class="section wgroup"><div class="subhead"><h2><a href="/wallpapers/{sg}/">{E(title)}</a> <span class="sub-count">{len(files)}</span></h2><a href="/wallpapers/{sg}/" class="more">See more →</a></div>
<p class="note" style="margin-top:0">{E(lead)}</p>
<section class="phones">{"".join(figs[:4])}</section></section>''')
    nw += len(files)
chips = "".join(f'<a class="chip" href="/wallpapers/{slug(g)}/">{E(g)}</a>' for g in WG)
body = f'''<section class="section" style="padding-bottom:8px">
<h1>Phone Wallpapers</h1>
<p class="lead">{nw} painted wallpapers (Liwayway collection) at 2027 lock screen calendar.</p>
{MOCKHERO["wallpapers"]}
<div class="chips"><a class="chip" href="/wallpapers/kalendaryo-2027/">2027 Calendar</a>{"".join(f'<a class="chip" href="/wallpapers/{sg}/">{E(t)}</a>' for sg, t, *_ in NEWSETS)}{chips}</div>
</section>
<section class="section wgroup"><div class="subhead"><h2><a href="/wallpapers/kalendaryo-2027/">2027 Lock Screen Calendar</a> <span class="sub-count">12</span></h2><a href="/wallpapers/kalendaryo-2027/" class="more">See more →</a></div>
<p class="note" style="margin-top:0">Isang kalendaryo bawat buwan, may linya ng pag-asa at mga holiday..</p>
<section class="phones">{CAL_PREV}</section></section>
{"".join(new_secs)}
{"".join(hub_secs)}
{HOWTO}'''
write("/wallpapers/", page("/wallpapers/", "Phone Wallpapers", f"Libreng 2027 lock screen calendar at {nw} painted phone wallpapers ng Hangad (Liwayway collection).", "/img/wallpapers/liwayway/hangad-wallpaper-hindi-ka-nahuhuli-liwayway.jpg", body))
ITEMS.append(("wallpapers", "/wallpapers/", "/img/wallpapers/liwayway/hangad-wallpaper-hindi-ka-nahuhuli-liwayway", "Phone Wallpapers at lock screen calendar", "Phone Wallpapers", "Wallpapers at 2027 lock screen calendar.", f"{nw} wallpapers · 12-month calendar"))

# ---------------- prayers: hub + monthly (current and next month only) + Panalangin sa Gabi
import datetime as _dt
MP = json.load(open(H + "monthly_prayers.json"))
_t = _dt.date.today(); _cur = f"{_t.year}-{_t.month:02d}"; _nxt = f"{_t.year + (_t.month == 12)}-{(_t.month % 12) + 1:02d}"
live = [k for k in sorted(MP) if k in (_cur, _nxt)]
DAYS_TL = ["Lunes", "Martes", "Miyerkules", "Huwebes", "Biyernes", "Sabado", "Linggo"]
cards = []
for k in live:
    m = MP[k]; sg = slug(m["name"]); y_, mo_ = map(int, k.split("-"))
    pdf = copy(f"{H}out/hangad-panalangin-{k}.pdf", f"downloads/panalangin/hangad-panalangin-{sg}.pdf")
    cov = preview(f"{H}out/panalangin-{k}-cover.png", f"img/panalangin/{sg}", (600, 900))
    lis = []
    for i, (p_,) in enumerate(m["days"], 1):
        d_ = _dt.date(y_, mo_, i); n_ = fb["prayers"][(i - 1) % len(fb["prayers"])]   # bedtime prayer: the 30 Sa Gabi prayers, looped
        lis.append(f'<li class="hugot prayer" id="araw-{i}" data-date="{d_.isoformat()}"><small>{E(m["name"].split()[0])} {i} · {DAYS_TL[d_.weekday()]}</small><p><b class="plabel">Sa araw na ito</b><br>{E(p_)}</p><p><b class="plabel">Bago matulog</b><br>{E(n_)}</p><button class="copy" type="button" data-copy="{E(p_)} Amen.">Copy</button></li>')
    body = f'''<section class="section" style="padding-bottom:12px">
<h1>{E(m["title"])}</h1>
<p class="lead">Isang dasal bawat araw, at isang dasal bago matulog. {E(m["theme"])}. Basahin dito, o i-download ang PDF booklet.</p>
<div class="row" style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn" href="{pdf}" download>{DL}I-download ang PDF</a><button class="btn ghost" type="button" data-share="{pdf}">Share</button><a class="btn ghost" href="#" data-today>Panalangin ngayong araw</a></div>
</section>
<section class="hgroup"><ul>{"".join(lis)}</ul></section>
<p class="note"><a href="/panalangin/">Lahat ng panalangin</a></p>'''
    write(f"/panalangin/{sg}/", page(f"/panalangin/{sg}/", m["title"], f"{len(m['days'])} maikling dasal para sa bawat araw ng {m['name']}, libreng PDF mula sa Hangad.", f"/img/panalangin/{sg}.jpg", body, parent=("/panalangin/", "Panalangin")))
    cards.append(f'<a class="item" href="/panalangin/{sg}/">{pic(cov, "Cover ng " + m["title"], 600, 851)}<div class="in"><b>{E(m["name"])}</b><span>{E(m["theme"])}.</span><small>{len(m["days"])} araw · may dasal bago matulog · PDF</small></div></a>')
if False:  # Panalangin sa Gabi page removed Dec 2 (user): its 30 prayers are now the "Bago matulog" part of each monthly booklet (moved to /panalangin/sa-gabi/)
    pdf = copy(H + "out/hangad-panalangin-sa-gabi.pdf", "downloads/hangad-panalangin-sa-gabi.pdf")
    np_ = len(fb["prayers"])
    cov = preview(H + "out/panalangin-cover.png", "img/panalangin/cover", (600, 900))
    lis = "".join(f'<li class="hugot prayer"><small>Gabi {i}</small><p>{E(p_)}</p><button class="copy" type="button" data-copy="{E(p_)}">Copy</button></li>' for i, p_ in enumerate(fb["prayers"], 1))
    body = f'''<section class="section" style="padding-bottom:12px">
    <h1>Panalangin sa Gabi</h1>
    <p class="lead">{np_} maikling dasal bago matulog. Madaling basahin sa phone, o i-print.</p>
    <div class="row" style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn" href="{pdf}" download>{DL}I-download ang PDF</a><button class="btn ghost" type="button" data-share="{pdf}">Share</button></div>
    </section>
    <section class="hgroup"><ul>{lis}</ul></section>'''
    write("/panalangin/sa-gabi/", page("/panalangin/sa-gabi/", "Panalangin sa Gabi", f"{np_} maikling dasal bago matulog, libreng PDF mula sa Hangad.", "/img/panalangin/cover.jpg", body, parent=("/panalangin/", "Panalangin")))
    cards.append(f'<a class="item" href="/panalangin/sa-gabi/">{pic(cov, "Cover ng Panalangin sa Gabi", 600, 851)}<div class="in"><b>Panalangin sa Gabi</b><span>Maikling dasal bago matulog.</span><small>{np_} panalangin · PDF</small></div></a>')
body = f'''<section class="section" style="padding-bottom:8px">
<h1>Panalangin</h1>
<p class="lead">Buwanang booklet: isang dasal bawat araw, at isang dasal bago matulog. Laging may panalangin para sa buwang ito at sa susunod.</p>
{MOCKHERO["panalangin"]}
</section>
<section class="section"><div class="grid">{"".join(cards)}</div></section>'''
write("/panalangin/", page("/panalangin/", "Panalangin", "Libreng buwanang panalangin mula sa Hangad: isang dasal bawat araw at isang dasal bago matulog, PDF booklet.", f"/img/panalangin/{slug(MP[live[0]]['name'])}.jpg" if live else "/img/panalangin/cover.jpg", body))
ITEMS.append(("panalangin", "/panalangin/", f"/img/panalangin/{slug(MP[live[0]]['name'])}" if live else "/img/panalangin/cover", "Panalangin", "Panalangin", "Isang dasal bawat araw ng buwan, at dasal bago matulog.", " · ".join(MP[k]["name"] for k in live)))

# ---------------- hugot lines (main page: a few per group + "See more" to /hugot-lines/<group>/)
HUGOT_SHOW = 3
HBG_DIR = H + "hugot_bg/"   # <group-slug>_<n>.png from ChatGPT, published as /img/hugot-bg/<group-slug>-<n>.jpg (1080x1920)
HBG = {}
if os.path.isdir(HBG_DIR):
    from PIL import Image as _Im, ImageOps as _IO
    os.makedirs(os.path.join(R, "img/hugot-bg"), exist_ok=True)
    for f in sorted(os.listdir(HBG_DIR)):
        if not f.endswith(".png"):
            continue
        g_, n_ = f[:-4].rsplit("_", 1)
        out_ = os.path.join(R, f"img/hugot-bg/{g_}-{n_}.jpg")
        if not os.path.exists(out_) or os.path.getmtime(out_) < os.path.getmtime(HBG_DIR + f):
            _IO.fit(_Im.open(HBG_DIR + f).convert("RGB"), (1080, 1920), method=_Im.LANCZOS).save(out_, quality=82, optimize=True, progressive=True)
        HBG.setdefault(g_, []).append(int(n_))
HBG_JS = f'<script>window.HBG={json.dumps(HBG)}</script>'
from PIL import ImageDraw as _Dr, ImageFont as _Ft
def _font(name, size, style=None):
    f = _Ft.truetype(H + name, size)
    if style:
        try: f.set_variation_by_name(style)
        except Exception: pass
    return f
def hugot_image(text, credit, bg_png, out, W=1080, Hh=1350):
    """Same look as the browser's 'Gawing larawan' (photo + 48% dark overlay, white Lora text, Hangad mark)."""
    from PIL import Image as _I, ImageOps as _O
    im = _O.fit(_I.open(bg_png).convert("RGB"), (W, Hh), method=_I.LANCZOS)
    im = _I.blend(im, _I.new("RGB", (W, Hh), (0, 0, 0)), 0.48)
    d = _Dr.Draw(im)
    size = 72
    while True:
        f = _font("Lora.ttf", size, "Regular")
        words, lines, cur = text.split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) > W - 220 and cur:
                lines.append(cur); cur = w
            else:
                cur = t
        lines.append(cur)
        if len(lines) * size * 1.45 <= Hh * 0.5 or size <= 40:
            break
        size -= 4
    lh = int(size * 1.45); y = Hh // 2 - (len(lines) * lh) // 2 - 40
    for l in lines:
        d.text((W // 2, y), l, font=f, fill=(255, 255, 255), anchor="ma"); y += lh
    mut = (220, 216, 210)
    if credit:
        d.text((W // 2, y + 20), credit, font=_font("Lora-Italic.ttf", 34, "Italic"), fill=mut, anchor="ma")
    cy = Hh - 215
    d.ellipse((W // 2 - 58, cy - 58, W // 2 + 58, cy + 58), outline=mut, width=3)
    d.text((W // 2, cy), "hangad", font=_font("Lora-Italic.ttf", 26, "Italic"), fill=mut, anchor="mm")
    d.text((W // 2, Hh - 110), "facebook.com/HangadPoetry", font=_font("Inter.ttf", 30, "Medium"), fill=mut, anchor="ma")
    ensure(out); im.save(out)
    return out
def hugot_li(text, credit, extra=False, g=""):
    cr = f'<cite>mula sa “{E(credit)}”</cite>' if credit else ""
    cls = "hugot extra" if extra else "hugot"
    hid = " hidden" if extra else ""
    return f'<li class="{cls}" data-g="{g}"{hid}><p>{E(text)}</p>{cr}<div class="hbtns"><button class="copy" type="button" data-copy="{E(text)}">Copy</button><button class="copy" type="button" data-img>Gawing picture</button></div></li>'
TOOLS = '<div class="tools"><label class="search"><span class="sr">Hanapin</span><input type="search" placeholder="{ph}" data-hsearch></label><button class="btn ghost" type="button" data-hrandom>Random line</button></div>'
secs, n = [], 0
SHOW_TEXT = False  # user, Dec 2: site is downloads only; hugot lines and poems removed (old URLs 301 to /)
if SHOW_TEXT:
    for name, lines in hugot:
        sg = slug(name)
        n += len(lines)
        items = [hugot_li(t, c, i >= HUGOT_SHOW, sg) for i, (t, c) in enumerate(lines)]
        more = f'<p class="more"><a href="/hugot-lines/{sg}/">See more: lahat ng {len(lines)} linya →</a></p>' if len(lines) > HUGOT_SHOW else ""
        secs.append(f'<section class="hgroup" id="{sg}"><h2><a href="/hugot-lines/{sg}/">{E(name)}</a> <small>{len(lines)}</small></h2><ul>{"".join(items)}</ul>{more}</section>')
        others = "".join(f'<a class="chip" href="/hugot-lines/{slug(nm)}/">{E(nm)}</a>' for nm, _ in hugot if nm != name)
        sub = f'''<section class="section" style="padding-bottom:12px">
    <h1>Hugot Lines: {E(name)}</h1>
    <p class="lead">{len(lines)} hugot lines mula sa mga tula ng Hangad. I-tap ang "Copy" para sa caption, o "Gawing picture" para sa post o My Day.</p>
    {TOOLS.format(ph="Search sa " + E(name) + "...")}
    <div class="randombox" data-hout hidden></div>
    </section>
    <section class="hgroup"><ul>{"".join(hugot_li(t, c, False, sg) for t, c in lines)}</ul></section>{HBG_JS}
    <section class="section"><h2>Iba pang hugot lines</h2><div class="chips">{others}</div></section>'''
        write(f"/hugot-lines/{sg}/", page(f"/hugot-lines/{sg}/", f"Hugot Lines: {name}", f"{len(lines)} hugot lines sa Tagalog tungkol sa {name.lower()}, mula sa mga tula ng Hangad.", "/img/hugot-og.jpg", body=sub, parent=("/hugot-lines/", "Hugot Lines"), full_title=f"Hugot Lines Tagalog: {name} | Hangad"))
    chips = "".join(f'<a class="chip" href="#{slug(nm)}">{E(nm)}</a>' for nm, _ in hugot)
    body = f'''<section class="section" style="padding-bottom:12px">
    <h1>Hugot Lines Tagalog</h1>
    <p class="lead">{n} hugot lines mula sa mga tula ng Hangad, nakaayos ayon sa paksa. I-tap ang "Copy" para sa caption, o "Gawing picture" para sa post o My Day.</p>
    {TOOLS.format(ph="Search: Nanay, Ate, kaibigan...")}
    <div class="chips">{chips}</div>
    <div class="randombox" data-hout hidden></div>
    </section>
    {chr(10).join(secs)}
    {HBG_JS}
    <p class="note">Gusto mo ng mas mahaba? <a href="/tula/">Basahin ang buong tula</a>, o kunin ang <a href="/wallpapers/">wallpaper</a> ng paborito mong linya.</p>'''
    write("/hugot-lines/", page("/hugot-lines/", "Hugot Lines Tagalog", f"{n} hugot lines sa Tagalog mula sa mga tula ng Hangad: pamilya, pag-ibig, kaibigan, breadwinner, sarili, pag-asa, pananampalataya, OFW at paalam.", "/img/hugot-og.jpg", body, full_title="Hugot Lines Tagalog: mga linya mula sa mga tula ng Hangad"))
    _thumb_bg = HBG_DIR + "pamilya_1.png"
    if os.path.exists(_thumb_bg):
        hugot_image("Hindi ka kalahating magulang, doble ka pa nga.", "mula sa “Ikaw Ang Nanay At Tatay Niya”", _thumb_bg, H + "extras/hugot-thumb-photo.png")
        preview(H + "extras/hugot-thumb-photo.png", "img/hugot-thumb-photo", (720, 900))
        _hthumb = "/img/hugot-thumb-photo"
    else:
        preview(H + "extras/hugot-thumb.png", "img/hugot-thumb", (720, 900)); _hthumb = "/img/hugot-thumb"
    ITEMS.append(("hugot-lines", "/hugot-lines/", _hthumb, "Hugot Lines", "Hugot Lines", "Mga linya mula sa mga tula ng Hangad, ready i-copy o i-post.", f"{n} lines · copy o gawing picture"))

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
<button class="copy" type="button" data-copy="{E(plain)}">Copy poem</button>
</article>'''

if SHOW_TEXT:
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

# ---------------- Calendars at Planners (Dec 2 redesign; PDFs made by /home/claude/hangad/cal_build.py)
CP = H + "calplan/"; CT = CP + "thumbs/"
def cp_card(title, desc, thumb, btns, wh=(480, 679)):
    prev = preview(CT + thumb, "img/calplan/" + thumb[:-4], wh)
    links = "".join(f'<a class="btn{" ghost" if i else ""}" href="{copy(CP + f, "downloads/calplan/" + f)}" download>{lab}</a>' for i, (lab, f) in enumerate(btns))
    return f'<figure class="card cp">{pic(prev, title, *wh)}<p class="label"><b>{E(title)}</b><br><span>{E(desc)}</span></p><div class="row wsz">{links}</div></figure>'
CAL3 = [("Terracotta", "terracotta"), ("Sage", "sage"), ("Dusk", "dusk")]
cal_cards = [
    cp_card("2027 Wall Calendar: Abstract", "13 pages, A4. Isang buwan bawat pahina, may linya ng pag-asa at mga holiday.", "w_abstract_01.jpg", [("I-download (PDF)", "hangad-2027-wall-calendar-abstract.pdf")]),
    cp_card("2027 Wall Calendar: Photo", "13 pages, A4. May larawan ng pamilya bawat buwan.", "w_photo_05.jpg", [("I-download (PDF)", "hangad-2027-wall-calendar-photo.pdf")]),
    cp_card("2027 Wall Calendar: Minimal", "13 pages, A4. Malinis at simple.", "w_minimal_04.jpg", [("I-download (PDF)", "hangad-2027-wall-calendar-minimal.pdf")]),
    cp_card("2027 sa Isang Pahina", "Buong taon sa isang A4, may lahat ng holiday sa Pilipinas.", "y_terracotta.jpg", [(n, f"hangad-2027-isang-pahina-{k}.pdf") for n, k in CAL3], (679, 480)),
    cp_card("Desk Calendar 2027", "12 maliit na card, 2 bawat A4. Gupitin at ilagay sa stand o CD case.", "d_terracotta_01.jpg", [(n, f"hangad-2027-desk-calendar-{k}.pdf") for n, k in CAL3], (679, 452)),
]
plan_cards = [
    cp_card("Budget Planner", "Hati sa kinsenas at katapusan. Isang pahina, A4.", "b_abstract.jpg", [("Abstract", "hangad-budget-planner-abstract.pdf"), ("Minimal", "hangad-budget-planner-minimal.pdf")]),
    cp_card("Ulam Planner", "Almusal, tanghalian at hapunan sa buong linggo, may listahan para sa palengke.", "m_abstract.jpg", [("Abstract", "hangad-ulam-planner-abstract.pdf"), ("Minimal", "hangad-ulam-planner-minimal.pdf")], (679, 480)),
    cp_card("2027 Planner", "Buwanan at lingguhan, may mga holiday. A4 landscape.", "pl_abstract_m03.jpg", [("Abstract", "hangad-2027-planner-abstract.pdf"), ("Minimal", "hangad-2027-planner-minimal.pdf")], (679, 480)),
    cp_card("Pasasalamat Journal", "30 araw ng pasasalamat at dasal. A4.", "j_abstract_00.jpg", [("Abstract", "hangad-pasasalamat-journal-abstract.pdf"), ("Minimal", "hangad-pasasalamat-journal-minimal.pdf")]),
]
ptotal = len(cal_cards) + len(plan_cards)
body = f'''<section class="section" style="padding-bottom:8px">
<h1>Calendars at Planners</h1>
<p class="lead">2027 calendars na may mga holiday sa Pilipinas (Proclamation No. 1427), at mga planner para sa budget, ulam, buong taon at pasasalamat. Libre lahat, PDF na handang i-print.</p>
{MOCKHERO["printables"]}
<div class="chips"><a class="chip" href="#calendars">Calendars</a><a class="chip" href="#planners">Planners</a></div>
</section>
<section class="section" id="calendars"><h2>Calendars 2027</h2><section class="cards">{"".join(cal_cards)}</section></section>
<section class="section" id="planners"><h2>Planners</h2><section class="cards">{"".join(plan_cards)}</section></section>
<p class="note">Gusto mo ng calendar sa phone? Nasa <a href="/wallpapers/kalendaryo-2027/">Phone Wallpapers</a> ang 2027 lock screen calendar.</p>'''
write("/printables/", page("/printables/", "Calendars at Planners", "Libreng 2027 wall calendar (abstract, photo, minimal), desk calendar, buong taon sa isang pahina na may PH holidays, budget planner, ulam planner, 2027 planner at pasasalamat journal.", "/img/calplan/w_abstract_01.jpg", body))
ITEMS.append(("printables", "/printables/", "/img/calplan/w_abstract_01", "Calendars at Planners", "Calendars at Planners", "2027 calendars na may PH holidays, at mga planner.", f"{ptotal} downloads · PDF"))

# ---------------- Wall Art (abstract posters, Dec 2): 12 posters x 3 colorways x 3 sizes, made by wallart3.py
WA = json.load(open(H + "wallart3/posters.json")); WA_PAL = [("liwayway", "Liwayway", "#d9a07a")]
WA_SZ = [("8x10", "8x10"), ("a4", "A4"), ("11x14", "11x14")]
figs, zips = [], []
for pal, pname, _ in WA_PAL:
    for sz, lab in WA_SZ:   # Cloudflare Pages limit is 25 MB a file, so each size is split into zips under ~21 MB
        files = [f"{H}wallart5/hangad-wallart-{w['slug']}-{pal}-{sz}.jpg" for w in WA]; parts, cur, tot = [], [], 0
        for f in files:
            fs_ = os.path.getsize(f)
            if cur and tot + fs_ > 21_000_000: parts.append(cur); cur, tot = [], 0
            cur.append(f); tot += fs_
        parts.append(cur)
        for n, part in enumerate(parts, 1):
            zips.append(((f"{pname} " if len(WA_PAL) > 1 else "") + f"{lab}" + (f" (bahagi {n} ng {len(parts)})" if len(parts) > 1 else ""), len(part), make_zip(part, f"downloads/wall-art/hangad-wall-art-{pal}-{sz}-{n}.zip")))
WAT = json.load(open(H + "wallart_text.json")); _wt = {i[0]: i for g in WAT for i in g["items"]}
assert set(_wt) == {w["slug"] for w in WA}, "wallart_text.json must cover every poster"
wfig = {}
for w in WA:
    _, wtitle, wtext = _wt[w["slug"]]
    alt = f"{wtitle}, Liwayway wall art"
    panels, sw = [], []
    for j, (pal, pname, hexc) in enumerate(WA_PAL):
        prev = preview(f"{H}wallart5/hangad-wallart-{w['slug']}-{pal}-8x10.jpg", f"img/wall-art/{w['slug']}-{pal}", (480, 600))
        links = "".join(f'<a class="btn{" ghost" if k else ""}" href="{copy(H + "wallart5/hangad-wallart-" + w["slug"] + "-" + pal + "-" + sz + ".jpg", "downloads/wall-art/hangad-wallart-" + w["slug"] + "-" + pal + "-" + sz + ".jpg")}" download>{lab}</a>' for k, (sz, lab) in enumerate(WA_SZ))
        panels.append(f'<div data-wpal="{pal}"{" hidden" if j else ""}>{pic(prev, alt + " (" + pname + ")", 480, 600)}<div class="row wsz">{links}</div></div>')
        sw.append(f'<button type="button" class="swatch" data-sw="{pal}" aria-pressed="{"false" if j else "true"}" title="{pname}" style="background:{hexc}"><span class="sr">{pname}</span></button>')
    wfig[w["slug"]] = (f'<figure class="card wart" id="{slug(wtitle)}">{"".join(panels).replace('<div class="row wsz">', f'<figcaption class="plaque"><b>{E(wtitle)}</b><small>Liwayway collection, 2026 · Digital art</small><p>{E(wtext)}</p></figcaption><div class="row wsz">')}{'<div class="swatches">' + "".join(sw) + '</div>' if len(WA_PAL) > 1 else ""}</figure>')
zbtn = "".join(f'<a class="btn{" ghost" if i else ""}" href="{z}" download>{DL}{n}: {c} posters (ZIP)</a>' for i, (n, c, z) in enumerate(zips))
body = f'''<section class="section" style="padding-bottom:16px">
<h1>Wall Art</h1>
<p class="lead">{len(WA)} posters mula sa Liwayway collection: mga painted na tanawin ng pagsikat at paglubog ng araw, gawa para sa pader mo. May 8x10, A4 at 11x14, 300 dpi para malinaw kahit naka-print.</p>
{MOCKHERO["wall-art"]}
<div class="row" style="display:flex;flex-wrap:wrap;gap:10px">{zbtn}</div>
</section>
<section class="section" id="liwayway" style="padding-bottom:0"><h2>Liwayway</h2><p class="lead">Mga tanawin sa pagsikat at paglubog ng araw, sa malalambot na kulay ng peach, rosas at lila.</p>
<div class="chips">{"".join(f'<a class="chip" href="#{g["id"]}">{E(g["name"])} ({len(g["items"])})</a>' for g in WAT)}</div></section>
{"".join(f'<section class="wgroup" id="{g["id"]}"><h3>{E(g["name"])}</h3><p>{E(g["lead"])}</p><div class="cards">{"".join(wfig[i[0]] for i in g["items"])}</div></section>' for g in WAT)}
<section class="how"><h2>Paano i-print?</h2><p>Dalhin sa photo print shop o i-print sa bahay. Ang 8x10 ay bagay sa karaniwang frame, ang A4 sa bond o photo paper, at ang 11x14 sa mas malaking frame. Piliin ang "fit to page" kapag magpi-print.</p></section>'''
write("/wall-art/", page("/wall-art/", "Wall Art", f"{len(WA)} libreng wall art posters mula sa Liwayway collection, mga painted na tanawin. 8x10, A4 at 11x14.", f"/img/wall-art/{WA[0]['slug']}-liwayway.jpg", body))
ITEMS.append(("wall-art", "/wall-art/", f"/img/wall-art/{WA[0]['slug']}-liwayway", "Wall Art", "Wall Art", "Liwayway collection: painted na tanawin.", f"{len(WA)} posters · 8x10, A4, 11x14"))


covers = sorted(glob.glob(H + "extras/covers/*.png"))
cf = []
for p in covers:
    nm = os.path.basename(p)[:-4]
    png = copy(p, f"downloads/facebook-covers/{nm}.png")
    prev = preview(p, f"img/facebook-covers/{nm}", (820, 312))
    cf.append(f'<figure class="cover">{pic(prev, "Facebook cover photo " + nm, 820, 312)}<div class="row"><a class="btn" href="{png}" download>I-download</a></div></figure>')
_fest = [c for c in covers if "-00-" in c]; _year = [c for c in covers if "-00-" not in c]
zc1 = make_zip(_fest, "downloads/hangad-facebook-covers-pasko-bagong-taon.zip"); zc2 = make_zip(_year, "downloads/hangad-facebook-covers-buong-taon.zip")
body = f'''<section class="section" style="padding-bottom:16px">
<h1>Facebook Cover Photos</h1>
<p class="lead">Mga painted na tanawin mula sa Liwayway collection para sa cover photo mo sa Facebook. Walang teksto, larawan lang, kaya bagay sa kahit anong profile.</p>
{MOCKHERO["facebook-covers"]}
<div class="row" style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn" href="{zc2}" download>{DL}Buong taon ({len(_year)}, ZIP)</a><a class="btn ghost" href="{zc1}" download>{DL}Bagong Taon at Pasko ({len(_fest)}, ZIP)</a></div>
</section>
<section class="section" style="padding:8px 0 0"><h2>Bagong Taon</h2></section>
<section class="covers">{''.join(c for c, p in zip(cf, covers) if "-00-b-" in p)}</section>
<section class="section" style="padding:24px 0 0"><h2>Buong taon</h2></section>
<section class="covers">{''.join(c for c, p in zip(cf, covers) if "-00-" not in p)}</section>
<section class="section" style="padding:24px 0 0"><h2>Pasko</h2></section>
<section class="covers">{''.join(c for c, p in zip(cf, covers) if "-00-a-" in p)}</section>
<section class="how"><h2>Paano gawing cover photo?</h2><p>I-download ang image. Sa Facebook, pumunta sa profile mo, i-tap ang camera icon sa cover photo, tapos "Upload photo" at piliin ang na-download mo.</p></section>'''
write("/facebook-covers/", page("/facebook-covers/", "Facebook Cover Photos", "Libreng Facebook cover photos mula sa Liwayway collection ng Hangad: mga painted na tanawin.", "/img/facebook-covers/" + "hangad-fb-cover-01" + ".jpg", body))
preview(H + "extras/covers-thumb.png", "img/facebook-covers/thumb", (720, 900))
ITEMS.append(("facebook-covers", "/facebook-covers/", "/img/facebook-covers/thumb", "Facebook Cover Photos", "Facebook Covers", "Painted na tanawin para sa cover photo mo, may Bagong Taon set.", f"{len(covers)} covers · PNG"))

# ---------------- Komiks (Dec 11): complete story #1 as a free PDF
kpdf = copy(H + "extras/komiks/hangad-komiks-ang-silid-sa-dulo-ng-pasilyo.pdf", "downloads/komiks/hangad-komiks-ang-silid-sa-dulo-ng-pasilyo.pdf")
kcov = preview(H + "extras/komiks/cover-silid.jpg", "img/komiks/silid", (720, 900))
kpdf2 = copy(H + "extras/komiks/hangad-komiks-siyam-na-gabi.pdf", "downloads/komiks/hangad-komiks-siyam-na-gabi.pdf")
kcov2 = preview(H + "extras/komiks/cover-siyam.jpg", "img/komiks/siyam", (720, 900))
body = f'''<section class="section" style="padding-bottom:12px">
<h1>Komiks</h1>
<p class="lead">Dalawang kumpletong kuwento ng Hangad Komiks, bawat isa sa isang libreng PDF. Basahin sa phone o i-save para mamaya.</p>
</section>
<section class="section"><div class="grid"><a class="item" href="{kpdf}" download>{pic(kcov, "Cover ng komiks na Ang Silid sa Dulo ng Pasilyo", 720, 900)}<div class="in"><b>Ang Silid sa Dulo ng Pasilyo</b><span>Barrio, 1974. May silid na hindi dapat buksan.</span><small>10 kabanata · 35 pahina · PDF</small></div></a><a class="item" href="{kpdf2}" download>{pic(kcov2, "Cover ng komiks na Siyam na Gabi", 720, 900)}<div class="in"><b>Siyam na Gabi</b><span>Barrio Talisay, Disyembre 1986. Isang anak na hindi pa umuuwi.</span><small>10 kabanata · 33 pahina · PDF</small></div></a></div></section>
<section class="section" style="padding-top:0"><a class="btn" href="{kpdf}" download>{DL}Ang Silid sa Dulo ng Pasilyo (PDF)</a> &nbsp; <a class="btn" href="{kpdf2}" download>{DL}Siyam na Gabi (PDF)</a> &nbsp; <button class="btn ghost" type="button" data-share="{kpdf}">Share</button></section>
<p class="note">Kathang-isip ang kuwento. Mas marami pang tula at kuwento sa <a href="https://facebook.com/HangadPoetry" rel="noopener">facebook.com/HangadPoetry</a>.</p>'''
write("/komiks/", page("/komiks/", "Komiks", "Libreng PDF ng dalawang kumpletong komiks: Ang Silid sa Dulo ng Pasilyo at Siyam na Gabi, 10 kabanata bawat isa.", "/img/komiks/silid.jpg", body))
ITEMS.append(("komiks", "/komiks/", "/img/komiks/silid", "Cover ng komiks na Ang Silid sa Dulo ng Pasilyo", "Komiks", "2 kumpletong kuwento: Ang Silid sa Dulo ng Pasilyo at Siyam na Gabi.", "2 kuwento · libreng PDF"))

body = f'''<section class="section">
<h1>Mga Libro ng Hangad</h1>
<p class="lead">Ang Hangad Poetry Collection: mga tula ng Hangad sa Filipino, may kasamang bersyon sa English.</p>
<a class="series-banner" href="{AMAZON_SERIES}" rel="noopener" style="display:block;margin:18px 0 26px;border-radius:12px;overflow:hidden"><img src="/img/books/hangad-3-libro-1640.jpg" srcset="/img/books/hangad-3-libro-820.jpg 820w, /img/books/hangad-3-libro-1640.jpg 1640w" sizes="(max-width: 1120px) 100vw, 1080px" alt="Ang tatlong libro ng Hangad Poetry Collection: Kapit Lang, Tahanan at Ikaw Pa Rin, available na sa Amazon" width="1640" height="924" style="display:block;width:100%;height:auto"></a>
<div class="book">
<a href="{AMAZON3}" rel="noopener" class="cover-img"><img src="/img/books/ikaw-pa-rin.jpg" alt="Cover ng librong Ikaw Pa Rin: Still You, Hangad Poetry Collection Book 3" width="400" height="640"></a>
<div class="text">
<p class="note" style="font-weight:600">Bagong labas</p>
<h2>Ikaw Pa Rin: Still You</h2>
<p>Book 3. Mga tula ng pag-ibig: kilig, palihim na pagmamahal, paghihintay, at ang pag-ibig na pinipili pa rin. Sa Filipino at English. Kindle, paperback at hardcover.</p>
<div class="row" style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn" href="{AMAZON3}" rel="noopener">Tingnan sa Amazon</a></div>
</div>
</div>
<div class="book">
<a href="{AMAZON2}" rel="noopener" class="cover-img"><img src="/img/books/tahanan.jpg" alt="Cover ng librong Tahanan: Home, Hangad Poetry Collection Book 2" width="400" height="640"></a>
<div class="text">
<h2>Tahanan: Home</h2>
<p>Book 2. Mga tula tungkol sa pamilya: kay Nanay at Tatay, sa mga anak, sa malayo, at sa mga wala na. Sa Filipino at English. Kindle, paperback at hardcover.</p>
<div class="row" style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn" href="{AMAZON2}" rel="noopener">Tingnan sa Amazon</a></div>
</div>
</div>
<div class="book">
<a href="{AMAZON}" rel="noopener" class="cover-img"><img src="/img/books/kapit-lang.jpg" alt="Cover ng librong Kapit Lang: Hold On, Hangad Poetry Collection Book 1" width="400" height="640" loading="lazy"></a>
<div class="text">
<h2>Kapit Lang: Hold On</h2>
<p>Book 1. Mga tula ng pag-asa, pananampalataya at lakas, sa Filipino at English. Kindle, paperback at hardcover.</p>
<div class="row" style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn" href="{AMAZON}" rel="noopener">Tingnan sa Amazon</a></div>
<p class="note">Darating din ang mga susunod na libro. Abangan sa Hangad sa Facebook.</p>
</div>
</div>
</section>'''
write("/libro/", page("/libro/", "Mga Libro ng Hangad", "Hangad Poetry Collection sa Amazon: Book 3 Ikaw Pa Rin (mga tula ng pag-ibig), Book 2 Tahanan (mga tula ng pamilya) at Book 1 Kapit Lang (mga tula ng pag-asa), sa Filipino at English.", "/img/books/hangad-3-libro-1640.jpg", body))
preview(H + "extras/libro-thumb.png", "img/books/thumb", (720, 900))
ITEMS.append(("libro", "/libro/", "/img/books/thumb", "Ikaw Pa Rin, Tahanan at Kapit Lang, Hangad Poetry Collection Books 1 hanggang 3", "Mga Libro ng Hangad", "Bago: Ikaw Pa Rin, mga tula ng pag-ibig. Kasama ang Tahanan at Kapit Lang.", "3 libro · Kindle · paperback · hardcover"))

# ---------------- para kanino
WHO = [
    ("Nanay", lambda k, i: i == "nanay" and k != "pakikiramay"),
    ("Tatay", lambda k, i: i == "tatay" and k != "pakikiramay"),
    ("Ate", lambda k, i: i == "ate"),
    ("Kuya", lambda k, i: i == "kuya"),
    ("Kapatid", lambda k, i: i == "kapatid"),
    ("Asawa o mahal", lambda k, i: i in ("mahal", "asawa") and k != "pakikiramay"),
    ("Anak", lambda k, i: i == "anak" and k != "pakikiramay"),
    ("Lolo at Lola", lambda k, i: i in ("lolo-lola", "lolo", "lola", "apo")),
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
<p class="lead">Piliin kung para kanino, at makikita mo ang lahat ng card para sa kanya, mula Bagong Taon hanggang kaarawan.</p>
<div class="chips">{''.join(chips)}</div>
</section>
{''.join(groups)}'''
write("/para-kanino/", page("/para-kanino/", "Para kanino?", "Hanapin ang libreng card para kay Nanay, Tatay, Ate, Kuya, asawa, anak, kaibigan, katrabaho, OFW, at iba pa.", "/img/bagong-taon/nanay.jpg", body))

# ---------------- cards hub
CARD_ORDER = ["bagong-taon", "kaarawan", "puso", "anibersaryo", "kasal", "binyag", "bagong-bahay", "graduation", "mothers-day", "fathers-day", "teachers", "retirement", "salamat", "pagaling", "paalis", "pakikiramay"]
by0 = {i[0]: i for i in ITEMS}
corder = [k for k in CARD_ORDER if k in by0] + [k for k, _ in CARD_SETS if k not in CARD_ORDER]
ctiles = []
for k in corder:
    _, url, img, alt, title, desc, meta = by0[k]
    ctiles.append(f'<a class="item" href="{url}">{badge(k)}{pic(img, alt, 720, 900)}<div class="in"><b>{E(title)}</b><span>{E(desc)}</span><small>{E(meta)}</small></div></a>')
total = sum(n for _, n in CARD_SETS)
body = f'''<section class="section" style="padding-bottom:8px">
<h1>Greeting Cards</h1>
<p class="lead">Mga card na may maikling tula para sa bawat okasyon. Pumili ng okasyon, lagyan ng pangalan kung gusto mo, tapos i-download o i-share.</p>
{MOCKHERO["cards"]}
<div class="chips">{"".join(f'<a class="chip" href="/cards/{k}/">{E(sets[k]["title"])}</a>' for k in corder)}</div>
</section>
<section class="section" aria-label="Mga okasyon">
<div class="grid">{"".join(ctiles)}</div>
</section>
<p class="note">Hanapin ayon sa tao: <a href="/para-kanino/">Para kanino?</a></p>'''
write("/cards/", page("/cards/", "Greeting Cards", f"{total} libreng card na may maikling tula: Bagong Taon, kaarawan, anibersaryo, kasal, binyag, bagong bahay, graduation, Mother's Day, Father's Day, Teacher's Day, retirement, salamat, get well, paalam at pakikiramay. May pangalan pa.", f"/img/bagong-taon/{sets['bagong-taon']['cards'][0]['id']}.jpg", body))
ITEMS.append(("cards", "/cards/", f"/img/bagong-taon/{sets['bagong-taon']['cards'][0]['id']}", "Greeting Cards", "Greeting Cards", "Bagong Taon, kaarawan, kasal, binyag, bagong bahay, graduation, retirement, salamat, at iba pa.", f"{len(corder)} okasyon · {total} cards · lagyan ng pangalan"))

# old card URLs (before /cards/) keep working
open(os.path.join(R, "_redirects"), "w").write("".join(f"/{k}/ /cards/{k}/ 301\n/{k} /cards/{k}/ 301\n" for k, _ in CARD_SETS)
    + "/cards/pasko/ /cards/ 301\n/cards/pasko /cards/ 301\n/pasko/ /cards/ 301\n/pasko /cards/ 301\n"
    + "".join(f"/wallpapers/{x}/ /wallpapers/ 301\n/wallpapers/{x} /wallpapers/ 301\n" for x in ("home-screen","pag-asa-at-lakas","pag-ibig","pamilya","pananampalataya","para-sa-sarili","pasko","pasko-at-bagong-taon")) + "/wallpapers/abstract/ /wallpapers/liwayway/ 301\n/wallpapers/abstract /wallpapers/liwayway/ 301\n/wallpapers/painterly/ /wallpapers/liwayway/ 301\n/wallpapers/painterly /wallpapers/liwayway/ 301\n/kalendaryo-2027/* /wallpapers/kalendaryo-2027/ 301\n/kalendaryo-2027 /wallpapers/kalendaryo-2027/ 301\n/printables/wall-art/* /wall-art/ 301\n/printables/kalendaryo-planner/* /printables/ 301\n/printables/kalendaryo-planner /printables/ 301\n/printables/wall-art /wall-art/ 301\n/printables/bahay/* /printables/ 301\n/printables/kuwarto-ng-bata/* /printables/ 301\n/panalangin/sa-gabi/ /panalangin/ 301\n/panalangin/sa-gabi /panalangin/ 301\n/downloads/hangad-panalangin-sa-gabi.pdf /panalangin/ 301\n" + ("" if SHOW_TEXT else "/hugot-lines/* /wallpapers/ 301\n/hugot-lines /wallpapers/ 301\n/tula/* / 301\n/tula / 301\n"))
for k, _ in CARD_SETS:
    old = os.path.join(R, k, "index.html")
    if os.path.exists(old):
        os.remove(old)
        try: os.rmdir(os.path.join(R, k))
        except OSError: pass

# ---------------- home
# "Hugot ngayong araw": 3 lines as photo images (groups that have background photos), changes with each build day
import random as _rnd, datetime as _dt2
_rng = _rnd.Random(_dt2.date.today().toordinal())
_pool = [(slug(nm), t, c) for nm, ls in hugot for t, c in ls if slug(nm) in HBG and len(t) < 95] if SHOW_TEXT else []
_rng.shuffle(_pool); _pick, _seen = [], set()
for g_, t_, c_ in _pool:
    if g_ in _seen: continue
    _seen.add(g_); _pick.append((g_, t_, c_))
    if len(_pick) == 4: break
_hl = []
for i_, (g_, t_, c_) in enumerate(_pick, 1):
    n_ = _rng.choice(HBG[g_]); cr_ = f"mula sa “{c_}”" if c_ else ""
    png_ = hugot_image(t_, cr_, f"{HBG_DIR}{g_}_{n_}.png", f"{H}extras/home-hugot-{i_}.png")
    rel_ = preview(png_, f"img/home/hugot-{i_}", (720, 900))
    _hl.append(f'<li class="hugot himg" data-g="{g_}">{pic(rel_, t_ + (" (" + cr_ + ")" if cr_ else ""), 720, 900)}<p class="sr">{E(t_)}</p>{f"<cite class=sr>{E(cr_)}</cite>" if cr_ else ""}<div class="hbtns"><button class="copy" type="button" data-copy="{E(t_)}">Copy</button><button class="copy" type="button" data-img>Gawing picture</button></div></li>')
home_hugot = (f'''<section class="section" aria-labelledby="hugot-araw"><div class="subhead"><h2 id="hugot-araw">Hugot ngayong araw</h2><a class="more" href="/hugot-lines/">Lahat ng {sum(len(l) for _, l in hugot)} hugot lines →</a></div>
<ul class="himgs">{"".join(_hl)}</ul></section>{HBG_JS}''' if _hl else "")
preview(H + "photos/bagong-taon/pamilya.png", "img/bagong-taon/hero", (1200, 800))
preview(H + "extras/hugot-thumb.png", "img/hugot-thumb", (720, 900))
preview(H + "extras/kapit-lang-cover.jpg", "img/books/kapit-lang", (400, 640))
preview(H + "extras/tahanan-cover.jpg", "img/books/tahanan", (400, 640))
ITEMS = [(it[0], it[1], MOCKTILE.get(it[0], it[2])) + tuple(it[3:]) for it in ITEMS]
order = ["cards", "wall-art", "printables", "wallpapers", "panalangin", "facebook-covers", "komiks"]
by = {i[0]: i for i in ITEMS}
HOME_DESC = {"cards": "Para sa Bagong Taon, kaarawan at iba pa.", "wall-art": "Painted posters para sa dingding.", "printables": "2027 calendars at planners.",
             "wallpapers": "Painted wallpapers at lock screen calendar.", "panalangin": "Dasal bawat araw at bago matulog.", "facebook-covers": "Painted covers para sa profile mo.", "komiks": "2 kumpletong kuwento, libreng basahin."}
grid = []
for k in order:
    if k not in by:
        continue
    _, url, img, alt, title, desc, meta = by[k]
    w, h = (720, 900)
    desc = HOME_DESC.get(k, desc)
    grid.append(f'<a class="item" href="{url}">{pic(img, alt, w, h)}<div class="in"><b>{E(title)}</b><span>{E(desc)}</span><small>{E(meta)}</small></div></a>')
latest = [by[k] for k in corder + order if k in by and k in NEW]
strip = "".join(f'<a href="{u}">{E(t)}</a>' for _, u, _, _, t, _, _ in latest)
who_chips = "".join(f'<a class="chip" href="/para-kanino/#{slug(w)}">{E(w)}</a>' for w, _ in WHO[:10])
body = f'''<section class="hero">
<div class="text">
<p class="eyebrow">Libreng downloads</p>
<h1>Mga tula at larawan para sa mga taong mahalaga sa'yo.</h1>
<p class="lead">I-save, gamitin, o ipadala. Libre lahat, walang sign-up. Puwede mo pang ilagay ang pangalan ng padadalhan mo.</p>
</div>
<div class="feature">
{pic("/img/bagong-taon/hero", "Pamilyang nagsasaya sa hapag habang may fireworks sa Bagong Taon", 1200, 800, lazy=False)}
<div class="in">
<span class="tag">Salubong sa 2027</span>
<h2>Bagong Taon 2027 Cards</h2>
<p>{len(sets["bagong-taon"]["cards"])} maiikling tula para kay Nanay, Tatay, Ate, sa kaibigan, sa nasa malayo, at sa may pinagdadaanan.</p>
<a class="btn light" href="/cards/bagong-taon/" style="align-self:flex-start">Tingnan ang mga card</a>
</div>
</div>
</section>

<section class="section" aria-labelledby="lahat">
<h2 id="lahat">Lahat ng libreng downloads</h2>
<div class="grid">{''.join(grid)}</div>
</section>
<section class="section" aria-labelledby="kanino">
<h2 id="kanino">Para kanino?</h2>
<div class="chips swipe">{who_chips}<a class="chip" href="/para-kanino/">Iba pa →</a></div>
</section>
{home_hugot}
<section class="book" id="libro">
<a href="{AMAZON3}" rel="noopener" class="cover-img"><img src="/img/books/ikaw-pa-rin.jpg" alt="Cover ng librong Ikaw Pa Rin: Still You, Hangad Poetry Collection Book 3" width="400" height="640" loading="lazy"></a>
<div class="text">
<h2>Bagong libro: Ikaw Pa Rin</h2>
<p>Hangad Poetry Collection, Book 3: <i>Ikaw Pa Rin</i>. 60 tula ng pag-ibig: kilig, paghihintay, at ang pag-ibig na pinipili pa rin. Sa Filipino at English. Kindle, paperback at hardcover.</p>
<p><a href="{AMAZON3}" rel="noopener" style="font-weight:600">Tingnan sa Amazon →</a> &nbsp; <a href="/libro/">Lahat ng libro →</a></p>
</div>
</section>'''
ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "Hangad", "url": SITE + "/", "inLanguage": "tl",
      "publisher": {"@type": "Organization", "name": "Hangad", "sameAs": [FB]}}
write("/", page("/", "Hangad: Libreng Downloads", "Libreng Bagong Taon, birthday at iba pang card na may maikling tula, phone wallpapers, printables at dasal mula sa Hangad. May pangalan pa.", "/img/og-hangad.jpg", body, jsonld=ld, full_title="Hangad: libreng card, wallpaper at printables sa Tagalog"))

# ---------------- about / privacy / terms / 404
write("/tungkol/", page("/tungkol/", "Tungkol sa Hangad", "Ang Hangad ay Facebook page ng mga orihinal na tulang Filipino tungkol sa pamilya, pag-ibig, pagkakaibigan at sa sarili.", "/img/og-hangad.jpg", f'''<section class="section prose">
<h1>Tungkol sa Hangad</h1>
<p>Ang Hangad ay isang Facebook page ng mga orihinal na tulang Filipino: para kay Nanay at Tatay, sa Ate na breadwinner, sa kaibigang hindi umalis, sa OFW na binibilang ang mga tulog bago umuwi, at sa sarili mong pagod pero lumalaban pa rin.</p>
<p>Ang site na ito ang tahanan ng mga libreng download ng Hangad: mga card na may maikling tula, wallpaper, printables, dasal at iba pa. Libre lahat, at walang kailangang sign-up.</p>
<p>Ang mga tula ay may kasamang libro na rin: ang <a href="/libro/">Hangad Poetry Collection</a>.</p>
<h2>Makipag-ugnayan</h2>
<p>Mag-message sa <a href="{FB}" rel="noopener">Hangad sa Facebook</a>.</p>
<h2>QR code ng site</h2>
<p>Para sa mga gustong magbahagi nang naka-print: <a href="/img/qr-hangad-site.png" download>i-download ang QR code</a>.</p>
<img src="/img/qr-hangad-site.png" alt="QR code papunta sa hangad-site.pages.dev" width="240" height="240" style="width:180px">
</section>'''))
write("/privacy/", page("/privacy/", "Privacy", "Paano pinangangalagaan ng site ng Hangad ang privacy mo.", "/img/og-hangad.jpg", '''<section class="section prose">
<h1>Privacy</h1>
<p>Walang account, walang sign-up, at hindi kami humihingi ng email.</p>
<p><b>Pangalan sa card.</b> Kapag naglagay ka ng pangalan sa card, sa phone o computer mo lang ginagawa ang larawan. Hindi ito ipinapadala o sine-save sa amin.</p>
<p><b>Cookies.</b> Hindi gumagamit ang site ng sarili nitong cookies o ng advertising trackers.</p>
<p><b>Hosting.</b> Naka-host ang site sa Cloudflare Pages. Gaya ng lahat ng website, may teknikal na record ang server ng mga pagbisita (hal. oras at uri ng browser) para gumana at maprotektahan ang site.</p>
<p><b>Mga link.</b> May mga link papunta sa Facebook at Amazon. May sariling privacy policy ang mga site na iyon.</p>
<p>Huling na-update: ''' + TODAY + '''</p>
</section>'''))
write("/terms/", page("/terms/", "Terms", "Mga patakaran sa paggamit ng libreng downloads ng Hangad.", "/img/og-hangad.jpg", '''<section class="section prose">
<h1>Terms</h1>
<p><b>Libre para sa personal na gamit.</b> Puwede mong i-download, i-print, gamiting wallpaper o cover photo, at ipadala sa pamilya at kaibigan ang lahat ng nasa site na ito.</p>
<p><b>Huwag ibenta.</b> Bawal ibenta o gamitin sa produkto (hal. damit, tasa, naka-print na card na ibinebenta) ang mga tula, larawan at file nang walang pahintulot ng Hangad.</p>
<p><b>Huwag alisin ang credit.</b> Pakiusap, huwag tanggalin ang "hangad" at facebook.com/HangadPoetry sa mga file. Kapag nagkopya ng tula, isama ang "Hangad".</p>
<p>© 2026 Hangad. Lahat ng tula ay orihinal na akda ng Hangad.</p>
<p>Huling na-update: ''' + TODAY + '''</p>
</section>'''))
nf = page("/404.html", "Hindi mahanap", "Hindi mahanap ang page.", "/img/og-hangad.jpg", '''<section class="section">
<h1>Hindi makita ang page na ito.</h1>
<p class="lead">Baka nailipat na. Narito ang mga pinakabinibisita:</p>
<div class="chips"><a class="chip" href="/cards/">Cards</a><a class="chip" href="/cards/bagong-taon/">Bagong Taon cards</a><a class="chip" href="/cards/kaarawan/">Birthday cards</a><a class="chip" href="/wallpapers/">Wallpapers</a><a class="chip" href="/para-kanino/">Para kanino?</a></div>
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
