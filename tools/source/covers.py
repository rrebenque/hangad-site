"""extra FB covers from the calendar paintings: python3 covers.py  (1640x624; mirrored so the left stays calm for the profile photo)"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
H="/home/claude/hangad/"
J={"09":("10",.20),"10":("07",.30),"11":("11",.40),"12":("09",.52)}
def credit(im):
    W,h=im.size; f=ImageFont.truetype(H+"Inter.ttf",22); t="HANGAD  ·  facebook.com/HangadPoetry"; m=Image.new("L",im.size,0); ImageDraw.Draw(m).text((W//2,594),t,font=f,fill=255,anchor="mm")
    halo=m.filter(ImageFilter.GaussianBlur(7)).point(lambda v:min(255,int(v*1.6))); im.paste((40,34,40),(0,0),halo.point(lambda v:int(v*.55))); im.paste((255,250,242),(0,0),m.point(lambda v:int(v*.88))); return im
if __name__=="__main__":
    for n,(a,cy) in J.items():
        im=ImageOps.mirror(Image.open(f"{H}cal27/art/{a}.png").convert("RGB")); w,h=im.size; ch=int(w*624/1640); t=int((h-ch)*cy); im=im.crop((0,t,w,t+ch)).resize((1640,624),Image.LANCZOS)
        credit(im).save(f"{H}extras/covers/hangad-fb-cover-{n}.png",optimize=True)
