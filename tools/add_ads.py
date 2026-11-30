"""Adds the ad slots (top strip + in-page banner) to every page. Idempotent.
Run after build_pages.py. Ads now point to the Hangad FB page; to change them, edit TOP/BAN here
or replace the <!--AD:...--> blocks in the pages (e.g. with AdSense code later)."""
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = '''<!--AD:top--><div class="ad-top">May bagong tula araw-araw. <a href="https://www.facebook.com/HangadPoetry" rel="noopener">Bisitahin ang Hangad sa Facebook</a></div><!--/AD:top-->'''
BAN = '''<!--AD:banner--><a class="ad-banner" href="https://www.facebook.com/HangadPoetry" rel="noopener">
<img src="/img/banner-fb.jpg" alt="" width="480" height="480" loading="lazy">
<div class="in"><small>Hangad sa Facebook</small><b>Isang tula araw-araw, para sa mga taong mahalaga sa'yo.</b><span>Doon unang lumalabas ang bawat bagong tula at libreng download.</span><span class="go">Bisitahin ang page</span></div>
</a><!--/AD:banner-->'''
SPOT = {"index.html": '<p class="note">Marami pang darating.', "panalangin/index.html": "</main>", "hugot-lines/index.html": "<script>"}
for p in ["index.html", "pasko/index.html", "kalendaryo-2027/index.html", "wallpapers/index.html", "panalangin/index.html", "bagong-taon/index.html", "kaarawan/index.html", "hugot-lines/index.html"]:
    f = os.path.join(R, p); s = open(f).read()
    if "<!--AD:top-->" not in s:
        s = s.replace("<body>\n", "<body>\n" + TOP + "\n", 1)
    if "<!--AD:banner-->" not in s:
        spot = SPOT.get(p, '<section class="how">')
        s = s.replace(spot, BAN + "\n" + spot, 1)
    open(f, "w").write(s)
print("ads ok")
