import os
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
import numpy as np, math
from PIL import Image, ImageDraw
# --- kawung (Abah): biru tua, kelopak emas bergaris tepi
S=1024; s=256; ss=2
im=Image.new('RGB',(S*ss,S*ss),(22,32,70)); d=ImageDraw.Draw(im)
def elips(cx,cy,a,b,ang,fill,outline=None,w=0):
    pts=[(cx+a*math.cos(t)*math.cos(ang)-b*math.sin(t)*math.sin(ang), cy+a*math.cos(t)*math.sin(ang)+b*math.sin(t)*math.cos(ang)) for t in np.linspace(0,2*math.pi,80)]
    d.polygon([(x*ss,y*ss) for x,y in pts],fill=fill,outline=outline,width=w)
for i in range(-1,S//s+2):
    for j in range(-1,S//s+2):
        px,py=i*s,j*s
        for k,(dx,dy) in enumerate(((1,1),(-1,1),(1,-1),(-1,-1))):
            ang=math.atan2(dy,dx)
            cx,cy=px+dx*s*0.25,py+dy*s*0.25
            elips(cx,cy,s*0.3,s*0.15,ang,(216,168,78),(110,70,30),6)
            elips(cx,cy,s*0.2,s*0.08,ang,(240,205,120))
            # isen: biji di kelopak
            elips(cx+dx*s*0.08,cy+dy*s*0.08,s*0.04,s*0.025,ang,(110,70,30))
        d.ellipse([(px-s*0.05)*ss,(py-s*0.05)*ss,(px+s*0.05)*ss,(py+s*0.05)*ss],fill=(150,40,30))
        qx,qy=px+s/2,py+s/2
        d.ellipse([(qx-s*0.06)*ss,(qy-s*0.06)*ss,(qx+s*0.06)*ss,(qy+s*0.06)*ss],fill=(216,168,78))
        d.ellipse([(qx-s*0.025)*ss,(qy-s*0.025)*ss,(qx+s*0.025)*ss,(qy+s*0.025)*ss],fill=(22,32,70))
im.resize((S,S),Image.LANCZOS).save(os.path.join(TEX,'kawung.png'))
# --- parang (Bunda): krem dengan pita miring toska bergelombang
S=1024; y,x=np.mgrid[0:S,0:S].astype(float)
per=S/4
u=(x+y)/math.sqrt(2); v=(x-y)/math.sqrt(2)
fu=(u % (per*math.sqrt(2)/1)) / (per*math.sqrt(2)) # 0..1 across band (tileable since per*sqrt2*... )
# use exact tile: u period must divide S*sqrt2 -> use per_u = S*sqrt2/4
pu=S*math.sqrt(2)/4; fu=(u%pu)/pu
pv=S*math.sqrt(2)/6; fv=(v%pv)/pv
gel=0.12*np.sin(fv*2*math.pi)
band=(np.abs(fu-0.5-gel)<0.26)
garis=(np.abs(np.abs(fu-0.5-gel)-0.26)<0.025)
# lidah api: belah ketupat kecil di tengah pita
inti=(np.abs(fu-0.5-gel)<0.07)&(np.abs(fv-0.5)<0.3)
titik=((fu-0.06)**2+(fv-0.25)**2<0.0016)|((fu-0.94)**2+(fv-0.75)**2<0.0016)
img=np.zeros((S,S,3)); img[:]=(238,222,188)
img[band]=(28,118,116); img[inti]=(238,222,188); img[garis]=(60,40,30); img[titik]=(150,60,40)
Image.fromarray(img.astype(np.uint8)).save(os.path.join(TEX,'parang.png'))
print('ok')
