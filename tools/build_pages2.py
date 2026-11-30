"""Builds /bagong-taon/, /kaarawan/ (card sets) and /hugot-lines/ pages into the repo."""
import html, json, os, sys
sys.path.insert(0, "/home/claude/hangad")
from build_pages import page, DL

R = "/home/claude/hangad-repo"
sets = json.load(open("/home/claude/hangad/sets.json"))

META = {
    "bagong-taon": ("Bagong Taon 2027 Cards", "Pumili ng card para sa taong gusto mong batiin ngayong Bagong Taon. I-download at ipadala sa Messenger, sa group chat, o i-print.",
                    "8 libreng Bagong Taon card na may maikling tula: para kay Nanay, Tatay, sa nasa malayo, sa kaibigan, at sa sarili.", "hangad-bagong-taon-2027-cards.zip"),
    "kaarawan": ("Birthday Cards", "Para sa kaarawan ng mga taong mahalaga sa'yo. I-download at ipadala sa Messenger, sa group chat, o i-print.",
                 "8 libreng birthday card na may maikling tula: para kay Nanay, Tatay, sa asawa, sa kaibigan, sa kapatid, sa anak, kina Lolo at Lola, at sa katrabaho.", "hangad-birthday-cards.zip"),
}

for key, s in sets.items():
    title, lead, desc, zipname = META[key]
    figs = []
    for c in s["cards"]:
        v = html.escape(c["verse"]).replace("\n", " / ")
        png = f"/downloads/{key}/hangad-{key}-{c['id']}.png"
        figs.append(f'''<figure class="card">
<p class="label">{html.escape(c['label'])}</p>
<img src="/img/{key}/{c['id']}.jpg" alt="{html.escape(title)}, {html.escape(c['label'])}: {v}" width="720" height="900" loading="lazy">
<div class="row">
<a class="btn" href="{png}" download>I-download</a>
<button class="btn ghost" type="button" data-share="{png}">Ipadala</button>
</div>
</figure>''')
    body = f'''<section class="section" style="padding-bottom:20px">
<h1>{html.escape(title)}</h1>
<p class="lead">{html.escape(lead)}</p>
<a class="btn" href="/downloads/{zipname}" download style="align-self:flex-start">{DL}I-download lahat (8 card, ZIP)</a>
</section>
<section class="cards" aria-label="Mga card">
{chr(10).join(figs)}
</section>
<section class="how">
<h2>Paano ipadala sa Messenger?</h2>
<p>Pindutin ang "Ipadala" sa ilalim ng card, piliin ang Messenger, tapos ang taong gusto mong batiin. Kung walang lumabas, pindutin ang "I-download", tapos i-attach ang larawan mula sa Gallery o Photos.</p>
</section>'''
    os.makedirs(f"{R}/{key}", exist_ok=True)
    open(f"{R}/{key}/index.html", "w").write(page(f"/{key}/", title, desc, f"/img/{key}/{s['cards'][0]['id']}.jpg", body))

# hugot lines
groups = json.load(open("/home/claude/hangad/hugot.json"))
secs, n = [], 0
for name, lines in groups:
    items = []
    for text, credit in lines:
        n += 1
        cr = f'<cite>mula sa “{html.escape(credit)}”</cite>' if credit else ""
        items.append(f'''<li class="hugot"><p>{html.escape(text)}</p>{cr}<button class="copy" type="button" data-copy="{html.escape(text)}">Kopyahin</button></li>''')
    secs.append(f'<section class="hgroup"><h2>{html.escape(name)}</h2><ul>{"".join(items)}</ul></section>')
body = f'''<section class="section" style="padding-bottom:12px">
<h1>Hugot Lines Tagalog</h1>
<p class="lead">{n} hugot lines mula sa mga tula ng Hangad, tungkol sa pamilya, pag-ibig, kaibigan, at sa sarili. Pindutin ang "Kopyahin" para magamit sa caption o ipadala sa taong naiisip mo.</p>
</section>
{chr(10).join(secs)}
<script>
document.querySelectorAll('[data-copy]').forEach(function (b) {{
  b.addEventListener('click', async function () {{
    var t = b.getAttribute('data-copy') + '\\n\\u2014 Hangad (facebook.com/HangadPoetry)';
    try {{ await navigator.clipboard.writeText(t); }} catch (e) {{
      var a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); document.execCommand('copy'); a.remove();
    }}
    b.textContent = 'Nakopya na'; setTimeout(function () {{ b.textContent = 'Kopyahin'; }}, 1600);
  }});
}});
</script>'''
os.makedirs(f"{R}/hugot-lines", exist_ok=True)
open(f"{R}/hugot-lines/index.html", "w").write(page("/hugot-lines/", "Hugot Lines Tagalog", f"{n} hugot lines sa Tagalog mula sa mga tula ng Hangad: pamilya, pag-ibig, kaibigan, breadwinner, at sarili.", "/img/hugot-og.jpg", body))
print("pages2 ok", n)
