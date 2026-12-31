"""phone mockups for /wallpapers/: python3 mocks.py  (lock screen = wallpaper + clock, corners from fitted side lines)"""
import cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
H="/home/claude/hangad/"; K=2
font=lambda sz: ImageFont.truetype(H+"Inter.ttf",sz)
J={"ph-jeep":("phm-jeep","magkakampi","6:18","Lunes, Enero 4",.97),"ph-kape":("phm-kape","hindi-ka-nahuhuli","4:35","Sabado, Enero 2",.97)}
def screen(slug,t,d):
    im=Image.open(f"{H}phone2/liwayway/hangad-wallpaper-{slug}-liwayway.jpg").convert("RGB"); g=ImageDraw.Draw(im); c=(255,255,255)
    g.text((540,400),t,font=font(250),fill=c,anchor="mm"); g.text((540,225),d,font=font(54),fill=c,anchor="mm"); return cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR)
def line(p): vx,vy,x,y=cv2.fitLine(p,cv2.DIST_HUBER,0,.01,.01).ravel(); return np.cross([x,y,1],[x+vx,y+vy,1])
def go(o):
    sc,slug,t,d,tint=J[o]; S=cv2.imread(f"{H}mockups/scenes/{sc}.png"); S=cv2.resize(S,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC); f=S.astype(np.float32); b,g,r=f[...,0],f[...,1],f[...,2]
    al=np.clip((g-np.maximum(r,b)-15)/130,0,1); n,lab,st,_=cv2.connectedComponentsWithStats((al>.5).astype(np.uint8)); i=1+int(st[1:,4].argmax()); x,y,w,h=st[i,:4]
    m=cv2.morphologyEx((lab==i).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((25,25))); cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); p=max(cs,key=cv2.contourArea)[:,0].astype(np.float32)
    bx=cv2.boxPoints(cv2.minAreaRect(p)); s,df=bx.sum(1),bx[:,1]-bx[:,0]; q0=np.float32([bx[s.argmin()],bx[df.argmin()],bx[s.argmax()],bx[df.argmax()]])
    u=cv2.perspectiveTransform(p[None],cv2.getPerspectiveTransform(q0,np.float32([[0,0],[1,0],[1,1],[0,1]])))[0]; A=lambda k:(u[:,k]>.25)&(u[:,k]<.75)
    L=[line(p[A(0)&(u[:,1]<.2)]),line(p[A(1)&(u[:,0]>.7)]),line(p[A(0)&(u[:,1]>.8)]),line(p[A(1)&(u[:,0]<.3)])]
    X=lambda a,b:(lambda v:v[:2]/v[2])(np.cross(a,b)); q=np.float32([X(L[3],L[0]),X(L[0],L[1]),X(L[1],L[2]),X(L[2],L[3])]); q=q.mean(0)+(q-q.mean(0))*1.004
    a=screen(slug,t,d); hh,ww=a.shape[:2]; R=np.linalg.norm(q[3]-q[0])/np.linalg.norm(q[1]-q[0]); nh=int(ww*R)
    if nh<hh: a=a[hh-nh-(hh-nh)//3:hh-(hh-nh)//3]
    else: nw=int(hh/R); a=a[:,(ww-nw)//2:(ww-nw)//2+nw]
    hh,ww=a.shape[:2]; a=cv2.GaussianBlur(a,(0,0),max(.1,ww/w*.4)); P=cv2.getPerspectiveTransform(np.float32([[0,0],[ww,0],[ww,hh],[0,hh]]),q)
    W=cv2.warpPerspective(a,P,(S.shape[1],S.shape[0]),borderMode=cv2.BORDER_REPLICATE).astype(np.float32)*tint
    z=np.zeros(m.shape,np.uint8); z[max(0,y-12):y+h+12,max(0,x-12):x+w+12]=1; mk=cv2.dilate(al*z,np.ones((3,3)))[...,None]
    base=f.copy(); base[...,1]=np.minimum(g,np.maximum(b,r)*np.where(z>0,1,1e3)); O=cv2.resize(base*(1-mk)+W*mk,None,fx=1/K,fy=1/K,interpolation=cv2.INTER_AREA)
    cv2.imwrite(f"{H}mockups/out/{o}{OUT}.jpg",np.clip(O,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,92])
OUT="-test" if "--test" in sys.argv else ""
for o in ([a for a in sys.argv[1:] if a in J] or J): go(o)
