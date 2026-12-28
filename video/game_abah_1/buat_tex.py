import math, random
from PIL import Image, ImageDraw, ImageFont
import os
D = os.path.dirname(os.path.abspath(__file__)); T = D + "/tex/"; F = os.path.join(D, "..", "..", "font") + "/"
def font(n, s): return ImageFont.truetype(F + n, s)
BOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
# piyama Arga: biru garis
im = Image.new("RGB", (512, 512), (52, 92, 160)); d = ImageDraw.Draw(im)
for x in range(0, 512, 64): d.rectangle([x, 0, x + 14, 512], fill=(225, 232, 245)); d.rectangle([x + 22, 0, x + 26, 512], fill=(120, 160, 215))
im.save(T + "piyama_arga.png")
# piyama Nayla: lavender bintang
im = Image.new("RGB", (512, 512), (176, 150, 214)); d = ImageDraw.Draw(im); random.seed(3)
def bintang(d, cx, cy, r, c):
    pts = [(cx + (r if i % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + i * math.pi / 5), cy + (r if i % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
    d.polygon(pts, fill=c)
for gx in range(4):
    for gy in range(4):
        bintang(d, gx * 128 + 64 + (32 if gy % 2 else 0), gy * 128 + 64, 26, (255, 236, 160))
        d.ellipse([gx * 128 + 20, gy * 128 + 110, gx * 128 + 30, gy * 128 + 120], fill=(250, 250, 255))
im.save(T + "piyama_nayla.png")
# daster Bunda: bunga putih-kuning di hijau toska tua
im = Image.new("RGB", (512, 512), (40, 110, 104)); d = ImageDraw.Draw(im)
for gx in range(4):
    for gy in range(4):
        cx, cy = gx * 128 + 64 + (40 if gy % 2 else 0), gy * 128 + 64
        for k in range(5):
            a = k * 2 * math.pi / 5; x, y = cx + 22 * math.cos(a), cy + 22 * math.sin(a)
            d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(246, 240, 226))
        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=(240, 186, 70))
        d.ellipse([cx + 40, cy + 30, cx + 52, cy + 52], fill=(120, 175, 120))
im.save(T + "daster_bunda.png")
# sarung Abah: kotak-kotak merah tua
im = Image.new("RGB", (512, 512), (120, 30, 36)); d = ImageDraw.Draw(im)
for k in range(0, 512, 128):
    d.rectangle([k, 0, k + 40, 512], fill=(70, 20, 30)); d.rectangle([0, k, 512, k + 40], fill=(70, 20, 30))
    d.rectangle([k + 56, 0, k + 62, 512], fill=(220, 190, 120)); d.rectangle([0, k + 56, 512, k + 62], fill=(220, 190, 120))
im.save(T + "sarung_abah.png")
# label kaset
im = Image.new("RGB", (800, 500), (236, 226, 196)); d = ImageDraw.Draw(im)
d.rectangle([0, 0, 800, 90], fill=(180, 40, 40)); d.text((400, 45), "KOTAK", font=font(BOLD and "PatrickHand-Regular.ttf", 70), fill=(255, 240, 200), anchor="mm")
d.text((400, 250), "JANGAN", font=font("PatrickHand-Regular.ttf", 150), fill=(30, 30, 40), anchor="mm")
d.text((400, 400), "DIMAINKAN", font=font("PatrickHand-Regular.ttf", 130), fill=(30, 30, 40), anchor="mm")
im.save(T + "label_kaset.png")
# layar TV
def layar(nama, baris, bg=(12, 20, 60)):
    im = Image.new("RGB", (1280, 720), bg); d = ImageDraw.Draw(im)
    for y in range(0, 720, 6): d.line([0, y, 1280, y], fill=tuple(min(255, c + 10) for c in bg))
    y = 360 - (len(baris) - 1) * 90
    for t, s, c in baris: d.text((640, y), t, font=ImageFont.truetype(BOLD, s), fill=c, anchor="mm"); y += 180
    im.save(T + nama)
layar("tv_pemain.png", [("PEMAIN DITEMUKAN:", 96, (255, 230, 120)), ("4", 220, (120, 255, 170))])
layar("tv_cahaya.png", [("MASUK...", 140, (210, 240, 255))], (60, 140, 255))
# papan melayang
def papan(nama, baris, w=1600, h=700, bg=(30, 20, 60), tepi=(255, 210, 90)):
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im); d.rectangle([12, 12, w - 12, h - 12], outline=tepi, width=16)
    y = h / 2 - (len(baris) - 1) * 0.5 * 190
    for t, s, c in baris: d.text((w / 2, y), t, font=ImageFont.truetype(BOLD, s), fill=c, anchor="mm"); y += 190
    im.save(T + nama)
papan("papan_7level.png", [("SELESAIKAN 7 LEVEL", 150, (255, 255, 255)), ("SEBELUM MATAHARI TERBIT", 110, (255, 210, 90))])
papan("papan_selamanya.png", [("SELAMANYA", 230, (255, 90, 90))])
papan("papan_level1.png", [("LEVEL 1", 200, (255, 210, 90)), ("LANTAI PANAS", 150, (255, 255, 255))])
# papan kayu tulisan tangan anak
im = Image.new("RGB", (1200, 800), (150, 98, 52)); d = ImageDraw.Draw(im); random.seed(5)
for y in range(0, 800, 8): d.line([0, y + random.randint(-2, 2), 1200, y], fill=(140 + random.randint(-12, 8), 90 + random.randint(-8, 6), 48), width=3)
for y in (0, 266, 533): d.line([0, y, 1200, y], fill=(90, 55, 28), width=8)
hf = ImageFont.truetype(F + "PatrickHand-Regular.ttf", 150)
for t, y in (("Level ini dibuat", 200), ("oleh Abah,", 400), ("umur 12 tahun", 600)):
    d.text((600, y), t, font=hf, fill=(250, 245, 230), anchor="mm")
d.text((1060, 720), "★", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 90), fill=(255, 220, 90), anchor="mm")
im.save(T + "papan_kayu.png")
print("ok")
