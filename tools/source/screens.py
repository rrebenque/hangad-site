"""FB cover and Panalangin mockups: python3 screens.py [--test]. Plain profile screens, no app branding."""
import sys; sys.argv=[sys.argv[0]]+[a for a in sys.argv[1:]]
import cv2, numpy as np, subprocess
from PIL import Image, ImageDraw, ImageFont
H="/home/claude/hangad/"; K=2; F=lambda s:ImageFont.truetype(H+"Inter.ttf",s)
def avatar(d):
    im=Image.open(H+"cal27/art/01.png").convert("RGB"); c=im.crop((75,630,325,880)).resize((d,d),Image.LANCZOS); m=Image.new("L",(d*2,d*2),0); ImageDraw.Draw(m).ellipse((0,0,d*2-1,d*2-1),fill=255); return c,m.resize((d,d),Image.LANCZOS)
def btn(g,x,y,w,h,t,fill,ink,sz): g.rounded_rectangle((x,y,x+w,y+h),h//4,fill=fill); g.text((x+w/2,y+h/2),t,font=F(sz),fill=ink,anchor="mm")
def phone(cover,name):
    im=Image.new("RGB",(1080,2340),"white"); g=ImageDraw.Draw(im); g.text((90,62),"9:24",font=F(44),fill=(30,30,34),anchor="lm")
    g.rounded_rectangle((930,46,990,76),8,outline=(30,30,34),width=4); g.rectangle((936,52,972,70),fill=(30,30,34))
    g.text((540,170),name,font=F(46),fill=(30,30,34),anchor="mm"); g.line((70,150,50,170,70,190),fill=(30,30,34),width=6)
    c=Image.open(cover).convert("RGB"); h=600; w=int(c.width*h/c.height); c=c.resize((w,h),Image.LANCZOS); l=(w-1080)//2+140; im.paste(c.crop((l,0,l+1080,h)),(0,240))
    a,m=avatar(330); g.ellipse((40,640,390,990),fill="white"); im.paste(a,(50,650),m)
    g.text((60,1070),name,font=F(68),fill=(24,24,28),anchor="lm",stroke_width=1,stroke_fill=(24,24,28)); g.text((60,1150),"612 friends",font=F(42),fill=(110,112,120),anchor="lm")
    btn(g,50,1215,470,100,"Add to story",(38,98,190),"white",40); btn(g,545,1215,485,100,"Edit profile",(232,234,238),(30,30,34),40); g.rectangle((0,1370,1080,1384),fill=(228,230,235))
    for i,(t,wd) in enumerate((("Lives in Lipa, Batangas",0),("From Mauban, Quezon",0))): g.ellipse((60,1440+i*90,104,1484+i*90),fill=(150,153,162)); g.text((130,1462+i*90),t,font=F(42),fill=(60,62,70),anchor="lm")
    g.rectangle((0,1650,1080,1664),fill=(228,230,235)); g.text((60,1730),"Photos",font=F(52),fill=(24,24,28),anchor="lm")
    for i,n in enumerate(("01","02","06")): p=Image.open(f"{H}cal27/art/{n}.png").convert("RGB"); s=p.height; im.paste(p.crop((200,0,200+s,s)).resize((320,320),Image.LANCZOS),(40+i*340,1800))
    return im
def laptop(cover,name,W=1600,HH=1000):
    im=Image.new("RGB",(W,HH),(240,242,245)); g=ImageDraw.Draw(im); g.rectangle((0,0,W,54),fill="white"); g.rounded_rectangle((24,12,330,42),15,fill=(236,238,242))
    for i in range(3): g.ellipse((W-60-i*46,12,W-30-i*46,42),fill=(214,217,224))
    g.rectangle((130,54,W-130,HH),fill="white"); c=Image.open(cover).convert("RGB"); cw=W-260; c=c.resize((cw,int(cw*c.height/c.width)),Image.LANCZOS); im.paste(c,(130,54)); y=54+c.height
    a,m=avatar(200); g.ellipse((180,y-70,396,y+146),fill="white"); im.paste(a,(188,y-62),m); g.text((420,y+50),name,font=F(46),fill=(24,24,28),anchor="lm",stroke_width=1,stroke_fill=(24,24,28)); g.text((420,y+100),"612 friends",font=F(26),fill=(110,112,120),anchor="lm")
    btn(g,W-560,y+48,190,52,"Add to story",(38,98,190),"white",23); btn(g,W-355,y+48,180,52,"Edit profile",(228,230,235),(30,30,34),23)
    g.line((170,y+170,W-170,y+170),fill=(225,227,232),width=2)
    for i,t in enumerate(("Posts","About","Friends","Photos","Videos")): g.text((200+i*120,y+206),t,font=F(25),fill=(38,98,190) if not i else (100,102,110),anchor="lm")
    return im
def prayer():
    subprocess.run(["pdftoppm","-r","200","-f","2","-l","2","-singlefile","-png",H+"out/hangad-panalangin-2027-01.pdf","/tmp/pp"],check=True); return Image.open("/tmp/pp.png").convert("RGB")
def line(p): vx,vy,x,y=cv2.fitLine(p,cv2.DIST_HUBER,0,.01,.01).ravel(); return np.cross([x,y,1],[x+vx,y+vy,1])
def comp(sc,a,o,tint=.96,pad=None):
    S=cv2.imread(f"{H}mockups/scenes/{sc}.png"); S=cv2.resize(S,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC); f=S.astype(np.float32); b,g,r=f[...,0],f[...,1],f[...,2]
    al=np.clip((g-np.maximum(r,b)-15)/130,0,1); n,lab,st,_=cv2.connectedComponentsWithStats((al>.5).astype(np.uint8)); i=1+int(st[1:,4].argmax()); x,y,w,h=st[i,:4]
    m=cv2.morphologyEx((lab==i).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((25,25))); cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); p=max(cs,key=cv2.contourArea)[:,0].astype(np.float32)
    bx=cv2.boxPoints(cv2.minAreaRect(p)); s,df=bx.sum(1),bx[:,1]-bx[:,0]; q0=np.float32([bx[s.argmin()],bx[df.argmin()],bx[s.argmax()],bx[df.argmax()]])
    u=cv2.perspectiveTransform(p[None],cv2.getPerspectiveTransform(q0,np.float32([[0,0],[1,0],[1,1],[0,1]])))[0]; A=lambda k:(u[:,k]>.25)&(u[:,k]<.75)
    L=[line(p[A(0)&(u[:,1]<.2)]),line(p[A(1)&(u[:,0]>.7)]),line(p[A(0)&(u[:,1]>.8)]),line(p[A(1)&(u[:,0]<.3)])]
    X=lambda a,b:(lambda v:v[:2]/v[2])(np.cross(a,b)); q=np.float32([X(L[3],L[0]),X(L[0],L[1]),X(L[1],L[2]),X(L[2],L[3])]); q=q.mean(0)+(q-q.mean(0))*1.004
    R=(np.linalg.norm(q[3]-q[0])+np.linalg.norm(q[2]-q[1]))/(np.linalg.norm(q[1]-q[0])+np.linalg.norm(q[2]-q[3])); print(o,"screen ratio",round(float(R),3),"art",round(a.height/a.width,3))
    if pad: nh=int(a.width*R); c=Image.new("RGB",(a.width,nh) if nh>=a.height else (int(a.height/R),a.height),pad); c.paste(a,((c.width-a.width)//2,(c.height-a.height)//2)); a=c
    elif a.height/a.width>R: a=a.crop((0,0,a.width,int(a.width*R)))
    else: nw=int(a.height/R); l=(a.width-nw)//2; a=a.crop((l,0,l+nw,a.height))
    a=cv2.cvtColor(np.asarray(a),cv2.COLOR_RGB2BGR); hh,ww=a.shape[:2]; a=cv2.GaussianBlur(a,(0,0),max(.1,ww/w*.4)); P=cv2.getPerspectiveTransform(np.float32([[0,0],[ww,0],[ww,hh],[0,hh]]),q)
    W=cv2.warpPerspective(a,P,(S.shape[1],S.shape[0]),borderMode=cv2.BORDER_REPLICATE).astype(np.float32)*tint
    z=np.zeros(m.shape,np.uint8); z[max(0,y-12):y+h+12,max(0,x-12):x+w+12]=1; mk=cv2.dilate(al*z,np.ones((3,3)))[...,None]
    base=f.copy(); base[...,1]=np.minimum(g,np.maximum(b,r)*np.where(z>0,1,1e3)); O=cv2.resize(base*(1-mk)+W*mk,None,fx=1/K,fy=1/K,interpolation=cv2.INTER_AREA)
    cv2.imwrite(f"{H}mockups/out/{o}.jpg",np.clip(O,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,92])
if __name__=="__main__":
    C=H+"extras/covers/hangad-fb-cover-"
    comp("fbm-phone",phone(C+"04.png","Liza Ramos"),"cv-phone"); comp("fbm-laptop",laptop(C+"09.png","Liza Ramos"),"cv-laptop"); comp("fbm-tablet",prayer(),"pn-tablet",pad=(246,244,240))
