"""Rebuild the site's source data from the published repo. Usage: recover.py <repo>"""
import re,json,html,os,sys,glob,shutil
from html import unescape as U
R=sys.argv[1].rstrip("/")+"/"; H="/home/claude/hangad/"; rd=lambda p:open(R+p).read()
old=json.load(open(H+"sets.json")); order=[k for k in old]+['binyag','bagong-bahay','retirement']; sets={}
if order.count('binyag')>1: order=[k for k in dict.fromkeys(order) if k not in('binyag','bagong-bahay','retirement')]+['binyag','bagong-bahay','retirement']
G=lambda p,s,d=None:(lambda m:U(m[1]) if m else d)(re.search(p,s,re.S))
def cp(src,dst): os.makedirs(os.path.dirname(dst),exist_ok=True); shutil.copy2(src,dst)
pages=sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(R+"cards/*/index.html"))
for k in sorted(pages,key=lambda k:order.index(k) if k in order else 99):
    t=rd(f"cards/{k}/index.html"); cards=[]; meta={}; title=G(r"<h1>(.*?)</h1>",t); zips=re.findall(r'href="/downloads/([^"/]+\.zip)"',t); d=None
    for f in re.findall(r'<figure class="card".*?</figure>',t,re.S):
        cid=G(r'id="%s-([^"]+)"'%re.escape(k),f); lab=G(r'<p class="label">(.*?)</p>',f); alt=G(r'<img src="[^"]*" alt="([^"]*)"',f)
        pre=f"{title}, {lab}: "; assert alt.startswith(pre),(k,cid,alt); cards.append(dict(id=cid,label=lab,verse=alt[len(pre):].replace(" / ","\n")))
        ds=[]
        for b in re.findall(r'<button type="button" class="sty".*?</button>',f,re.S) or [f]:
            u=G(r'data-png="([^"]+)"',b); d=u.split("/")[2]; pill=G(r'data-pill="([^"]+)"',b); n=os.path.basename(u)
            if pill:
                st=os.path.splitext(n)[0][len(f"hangad-{k}-{cid}-"):]; a=pill.split(","); num=lambda x:int(x) if re.fullmatch(r"-?\d+",x) else x
                ds.append(dict(style=st,label=G(r"<span>(.*?)</span>",b),pill=a[0],color=",".join(a[1:-1]),top=num(a[-1])))
            cp(R+u.lstrip("/"),f"{H}out/{k}/{n}")
        if ds: meta[cid]=ds
    if meta: json.dump(meta,open(f"{H}out/{k}/meta.json","w"),ensure_ascii=False,indent=1)
    s=dict(old.get(k,{})); s.update(title=title,lead=G(r'<p class="lead">(.*?)</p>',t),desc=G(r'<meta name="description" content="([^"]*)"',t),zip=zips[0] if zips else s.get("zip",f"hangad-{k}.zip"),cards=cards)
    if d!=k: s["dir"]=d
    oc={c["id"]:c for c in old.get(k,{}).get("cards",[])}
    s["cards"]=[{**{a:b for a,b in oc.get(c["id"],{}).items()},**c} for c in cards]; sets[k]=s
json.dump(sets,open(H+"sets.json","w"),ensure_ascii=False,indent=1)
print(len(sets),"occasions",sum(len(s["cards"]) for s in sets.values()),"cards",len(glob.glob(H+"out/*/hangad-*.jpg"))+len(glob.glob(H+"out/*/hangad-*.png")),"files")
# wallpapers
t=rd("wallpapers/index.html"); W=[]
for f in re.findall(r'<figure class="phone">.*?</figure>',t,re.S):
    u=G(r'class="btn" href="([^"]+)"',f); W.append([os.path.basename(u)[len("hangad-wallpaper-"):-len("-liwayway.jpg")],G(r'<p class="label">(.*?)</p>',f)]); cp(R+u[1:],H+"phone2/liwayway/"+os.path.basename(u))
json.dump(W,open(H+"wallpaper_titles.json","w"),ensure_ascii=False,indent=1); print(len(W),"wallpapers")
# wall art
t=rd("wall-art/index.html"); A=[]
for f in re.findall(r'<figure class="card wart".*?</figure>',t,re.S):
    us=re.findall(r'href="(/downloads/wall-art/[^"]+)"',f); sl=re.match(r"hangad-wallart-(.*)-liwayway-",os.path.basename(us[0]))[1]; A.append([sl,G(r"<b>(.*?)</b>",f),G(r"</small><p>(.*?)</p>",f)]); [cp(R+u[1:],H+"wallart5/"+os.path.basename(u)) for u in us]
json.dump([dict(group="Liwayway",items=A)],open(H+"wallart_text.json","w"),ensure_ascii=False,indent=1)
first=G(r'og:image" content="[^"]*/img/wall-art/(.*?)-liwayway',t); P=sorted(A,key=lambda a:a[0]!=first); os.makedirs(H+"wallart3",exist_ok=True); json.dump([dict(slug=a[0]) for a in P],open(H+"wallart3/posters.json","w"),indent=1); print(len(A),"wall art")
# covers, komiks, calendars, thumbs, mockups
for p in glob.glob(R+"downloads/facebook-covers/*.png"): cp(p,H+"extras/covers/"+os.path.basename(p))
for p in glob.glob(R+"downloads/komiks/*.pdf"): cp(p,H+"extras/komiks/"+os.path.basename(p))
from PIL import Image
for a,b in (("img/komiks/silid.jpg","extras/komiks/cover-silid.jpg"),("img/komiks/siyam.jpg","extras/komiks/cover-siyam.jpg"),("img/facebook-covers/hangad-fb-cover-01.jpg","extras/covers-thumb.png"),("img/books/ikaw-pa-rin.jpg","extras/libro-thumb.png"),("img/books/ikaw-pa-rin.jpg","extras/hugot-thumb.png"),("img/books/kapit-lang.jpg","extras/kapit-lang-cover.jpg"),("img/books/tahanan.jpg","extras/tahanan-cover.jpg"),("img/bagong-taon/hero-cards.jpg","mockups/out/home-bagong-taon.jpg")):
    os.makedirs(os.path.dirname(H+b),exist_ok=True)
    if b.endswith("thumb.png") and os.path.exists(H+b): continue
    if a.endswith("jpg") and b.endswith("jpg"): shutil.copy2(R+a,H+b)
    else: Image.open(R+a).save(H+b)
for p in glob.glob(R+"downloads/calendars/*.pdf"): cp(p,H+"cal27/out/"+os.path.basename(p))
for p in glob.glob(R+"img/calendars/*.jpg"): cp(p,H+"cal27/thumbs/"+os.path.basename(p))
for p in glob.glob(R+"img/mockups/*.jpg"): cp(p,H+"mockups/out/"+os.path.basename(p))
# prayers
M=json.load(open(H+"monthly_prayers.json"))
for sg,key in (("enero-2027","2027-01"),("pebrero-2027","2027-02")):
    t=rd(f"panalangin/{sg}/index.html"); ps=[U(x) for x in re.findall(r"Sa araw na ito</b><br>(.*?)</p>",t)]; th=G(r"bago matulog\. (.*?)\. Basahin",t); nm=G(r"<h1>Panalangin sa (.*?)</h1>",t)
    M.setdefault(key,{}).update(name=nm,title="Panalangin sa "+nm,theme=th,days=[[p] for p in ps]); cp(R+f"downloads/panalangin/hangad-panalangin-{sg}.pdf",H+f"out/hangad-panalangin-{key}.pdf")
    Image.open(R+f"img/panalangin/{sg}.jpg").save(H+f"out/panalangin-{key}-cover.png")
M["2027-02"].setdefault("cover_photo","hb:pag-ibig_3"); json.dump(M,open(H+"monthly_prayers.json","w"),ensure_ascii=False,indent=1); print({k:len(v["days"]) for k,v in M.items()})
