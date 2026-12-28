import os
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex')
# gambar wajah datar (decal) untuk tiap tokoh, latar transparan
import math, numpy as np
from PIL import Image, ImageDraw
K=4; W,H=1024,914
HIT=(18,14,12,255); PUT=(250,248,244,255)
def kanvas(): 
    im=Image.new('RGBA',(W*K,H*K),(0,0,0,0)); return im, ImageDraw.Draw(im)
def P(pts): return [(x*K,y*K) for x,y in pts]
def kurva(p0,p1,p2,n=40):
    t=np.linspace(0,1,n)[:,None]; p0,p1,p2=map(np.array,(p0,p1,p2))
    return list(map(tuple,(1-t)**2*p0+2*(1-t)*t*p1+t**2*p2))
def garis_tebal(d, pts, w0, w1, col):
    w0*=1.5; w1*=1.5
    # garis meruncing: lebar w0 -> w1
    n=len(pts); kiri=[]; kanan=[]
    for i,(x,y) in enumerate(pts):
        a=pts[min(i+1,n-1)]; b=pts[max(i-1,0)]
        dx,dy=a[0]-b[0],a[1]-b[1]; l=math.hypot(dx,dy) or 1
        nx,ny=-dy/l,dx/l; w=(w0+(w1-w0)*i/(n-1))/2
        kiri.append((x+nx*w,y+ny*w)); kanan.append((x-nx*w,y-ny*w))
    d.polygon(P(kiri+kanan[::-1]),fill=col)
def alis(d, cx, cy, sisi, miring, tebal=26, panjang=170, lengkung=-10):
    # sisi: -1 kiri layar, +1 kanan layar; miring>0 = ujung dalam turun (yakin/tegas)
    dalam=(cx-sisi*panjang*0.45, cy+miring); luar=(cx+sisi*panjang*0.55, cy-miring*0.4)
    mid=((dalam[0]+luar[0])/2, (dalam[1]+luar[1])/2+lengkung)
    garis_tebal(d, kurva(dalam,mid,luar), tebal, tebal*0.35, HIT)
KULIT=(232,190,150,255)
def mata(d, cx, cy, sisi, *, lebar=150, tinggi=78, kelopak=0.45, lirik=18, bulu=False, iris=None):
    # bentuk almond
    atas=kurva((cx-lebar/2,cy),(cx,cy-tinggi*1.6),(cx+lebar/2,cy))
    bawah=kurva((cx+lebar/2,cy),(cx,cy+tinggi*0.75),(cx-lebar/2,cy))
    d.polygon(P(atas+bawah),fill=PUT)
    r=tinggi*0.62; ix=cx+lirik*sisi*0 + lirik; iy=cy+4
    m=Image.new('L',(W*K,H*K),0); md=ImageDraw.Draw(m); md.polygon(P(atas+bawah),fill=255)
    ir=Image.new('RGBA',(W*K,H*K),(0,0,0,0)); idr=ImageDraw.Draw(ir)
    idr.ellipse(P([(ix-r,iy-r),(ix+r,iy+r)]),fill=iris or HIT)
    if iris: idr.ellipse(P([(ix-r*0.55,iy-r*0.55),(ix+r*0.55,iy+r*0.55)]),fill=HIT)
    idr.ellipse(P([(ix+r*0.15,iy-r*0.55),(ix+r*0.5,iy-r*0.2)]),fill=PUT)
    # kelopak atas menutup bagian atas mata (setengah terpejam)
    if kelopak>0:
        y_k=cy-tinggi*0.8+tinggi*1.2*kelopak
        idr.polygon(P([(cx-lebar,cy-tinggi*2),(cx+lebar,cy-tinggi*2),(cx+lebar,y_k-6*sisi),(cx-lebar,y_k+6*sisi)]),fill=KULIT)
    d._image.paste(ir,(0,0),Image.composite(ir,Image.new('RGBA',ir.size,(0,0,0,0)),m).split()[3])
    # garis kelopak tebal
    if kelopak>0:
        y_k=cy-tinggi*0.8+tinggi*1.2*kelopak
        garis_tebal(d, kurva((cx-lebar/2-8,cy+2+(-6 if sisi<0 else 0)),(cx,y_k-6),(cx+lebar/2+8,cy+2+(-6 if sisi>0 else 0))), 22, 22, HIT)
    else:
        garis_tebal(d, kurva((cx-lebar/2-6,cy+3),(cx,cy-tinggi*1.65),(cx+lebar/2+6,cy+3)), 20, 20, HIT)
    garis_tebal(d, kurva((cx-lebar*0.3,cy+tinggi*0.55),(cx,cy+tinggi*0.72),(cx+lebar*0.35,cy+tinggi*0.5)), 5, 2, (60,40,30,200))
    if bulu:
        ex=cx+sisi*lebar/2
        for k in range(2):
            garis_tebal(d, kurva((ex-sisi*6, cy-8-k*18),(ex+sisi*18, cy-22-k*20),(ex+sisi*34, cy-28-k*22)), 12, 3, HIT)
import json
def simpan(im, nama):
    im=im.resize((W,H),Image.LANCZOS); b=im.getbbox(); pad=12
    b=(max(b[0]-pad,0),max(b[1]-pad,0),min(b[2]+pad,W),min(b[3]+pad,H))
    c=im.crop(b); c.save(os.path.join(TEX,f'wajah_{nama}.png'))
    J=os.path.join(TEX,'wajah.json'); meta=json.load(open(J)) if os.path.exists(J) else {}
    meta[nama]=dict(w=c.width,h=c.height,x0=b[0],y0=b[1]); json.dump(meta,open(J,'w'))

KULIT=(203, 161, 131, 255)
# --- Arga: yakin, setengah terpejam, senyum miring
im,d=kanvas()
for s,cx in ((-1,330),(1,694)):
    alis(d,cx,300,s,miring=32,tebal=30,panjang=190,lengkung=-6)
    mata(d,cx,420,s,kelopak=0.42,lirik=22,tinggi=74)
garis_tebal(d, kurva((440,640),(530,662),(610,622)), 12, 9, HIT)
garis_tebal(d, kurva((600,626),(620,612),(628,598)), 9, 4, HIT)
simpan(im,'arga')
KULIT=(212, 173, 148, 255)
# --- Nayla: ceria, mata terbuka lebar, bulu mata, senyum terbuka
im,d=kanvas()
for s,cx in ((-1,330),(1,694)):
    alis(d,cx,285,s,miring=-14,tebal=20,panjang=165,lengkung=-14)
    mata(d,cx,425,s,lebar=150,tinggi=92,kelopak=0.0,lirik=-10,bulu=True,iris=(70,42,28,255))
mul=kurva((420,620),(512,730),(604,620))
d.polygon(P(mul),fill=(120,30,30,255))
d.polygon(P(kurva((430,624),(512,650),(594,624))+kurva((594,624),(512,640),(430,624))),fill=PUT)
garis_tebal(d, mul, 9, 9, HIT); garis_tebal(d,[(420,620),(604,620)],9,9,HIT)
for cx in (240,784): d.ellipse(P([(cx-60,545),(cx+60,585)]),fill=(240,130,120,110))
simpan(im,'nayla')
KULIT=(207, 167, 141, 255)
# --- Bunda: lembut, mata agak sayu, senyum tertutup
im,d=kanvas()
for s,cx in ((-1,335),(1,689)):
    alis(d,cx,290,s,miring=-18,tebal=18,panjang=160,lengkung=-16)
    mata(d,cx,425,s,lebar=140,tinggi=80,kelopak=0.18,lirik=0,bulu=True,iris=(60,36,24,255))
garis_tebal(d, kurva((445,625),(512,668),(580,625)), 10, 10, (110,40,35,255))
for cx in (240,784): d.ellipse(P([(cx-60,545),(cx+60,585)]),fill=(240,130,120,100))
simpan(im,'bunda')
KULIT=(190, 151, 120, 255)
# --- Abah: ramah, sedikit menyipit, alis tebal, senyum di bawah kumis
im,d=kanvas()
for s,cx in ((-1,330),(1,694)):
    alis(d,cx,300,s,miring=-10,tebal=34,panjang=180,lengkung=-12)
    mata(d,cx,440,s,lebar=135,tinggi=66,kelopak=0.3,lirik=0)
    # kerut mata
    garis_tebal(d, kurva((cx+s*90,470),(cx+s*108,488),(cx+s*112,510)), 6, 2, (90,55,40,200))
garis_tebal(d, kurva((450,690),(512,722),(574,690)), 10, 10, (100,40,30,255))
simpan(im,'abah')
