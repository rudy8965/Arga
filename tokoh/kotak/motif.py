"""Motif kain buatan sendiri untuk keluarga kotak dan tokoh pendukung."""
import os, math
import numpy as np
from PIL import Image, ImageDraw
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex")

def bunga(nama, latar, kelopak, tengah, daun=None, n=5, ukuran=1024, jarak=170, r=34, seed=1):
    rnd = np.random.default_rng(seed); ss = 2; S = ukuran * ss
    im = Image.new("RGB", (S, S), latar); d = ImageDraw.Draw(im)
    for gy in range(-1, ukuran // jarak + 2):
        for gx in range(-1, ukuran // jarak + 2):
            cx = (gx + (0.5 if gy % 2 else 0)) * jarak + rnd.uniform(-12, 12); cy = gy * jarak * 0.9 + rnd.uniform(-12, 12)
            for ox in (-ukuran, 0, ukuran):
                for oy in (-ukuran, 0, ukuran):
                    x, y = cx + ox, cy + oy
                    if not (-80 < x < ukuran + 80 and -80 < y < ukuran + 80): continue
                    if daun:
                        for a in (0.6, 3.8):
                            dx, dy = math.cos(a) * r * 1.5, math.sin(a) * r * 1.5
                            d.ellipse([(x + dx - r * 0.6) * ss, (y + dy - r * 0.3) * ss, (x + dx + r * 0.6) * ss, (y + dy + r * 0.3) * ss], fill=daun)
                    for k in range(n):
                        a = k * 2 * math.pi / n
                        px, py = x + math.cos(a) * r * 0.7, y + math.sin(a) * r * 0.7
                        d.ellipse([(px - r * 0.55) * ss, (py - r * 0.55) * ss, (px + r * 0.55) * ss, (py + r * 0.55) * ss], fill=kelopak)
                    d.ellipse([(x - r * 0.3) * ss, (y - r * 0.3) * ss, (x + r * 0.3) * ss, (y + r * 0.3) * ss], fill=tengah)
    im.resize((ukuran, ukuran), Image.LANCZOS).save(os.path.join(TEX, nama + ".png"))

def lereng(nama, c_latar, c_pita, c_garis, c_titik):
    S = 1024; y, x = np.mgrid[0:S, 0:S].astype(float)
    u = (x + y) / math.sqrt(2); v = (x - y) / math.sqrt(2)
    pu = S * math.sqrt(2) / 4; fu = (u % pu) / pu
    pv = S * math.sqrt(2) / 6; fv = (v % pv) / pv
    gel = 0.12 * np.sin(fv * 2 * math.pi)
    band = np.abs(fu - 0.5 - gel) < 0.26
    garis = np.abs(np.abs(fu - 0.5 - gel) - 0.26) < 0.025
    inti = (np.abs(fu - 0.5 - gel) < 0.07) & (np.abs(fv - 0.5) < 0.3)
    titik = ((fu - 0.06) ** 2 + (fv - 0.25) ** 2 < 0.0016) | ((fu - 0.94) ** 2 + (fv - 0.75) ** 2 < 0.0016)
    img = np.zeros((S, S, 3)); img[:] = c_latar
    img[band] = c_pita; img[inti] = c_latar; img[garis] = c_garis; img[titik] = c_titik
    Image.fromarray(img.astype(np.uint8)).save(os.path.join(TEX, nama + ".png"))

def garis_baju(nama, c1, c2, lebar=64):
    S = 1024; img = np.zeros((S, S, 3)); y = np.arange(S)[:, None]
    img[:] = c1; m = ((y // lebar) % 2 == 1).repeat(S, 1); img[m] = c2
    Image.fromarray(img.astype(np.uint8)).save(os.path.join(TEX, nama + ".png"))

if __name__ == "__main__":
    os.makedirs(TEX, exist_ok=True)
    lereng("sogan", (226, 196, 150), (110, 62, 30), (50, 28, 16), (170, 60, 30))          # kain Nenek
    bunga("bunga_wati", (232, 110, 92), (252, 236, 210), (245, 190, 60), daun=(70, 140, 90), seed=2)   # blus Bu Wati
    bunga("daster_sri", (120, 80, 150), (240, 200, 230), (250, 230, 120), daun=(80, 160, 120), r=30, jarak=150, seed=3)
    bunga("gaun_lala", (250, 210, 80), (255, 255, 255), (240, 120, 120), n=5, r=22, jarak=120, seed=4)
    garis_baju("kaus_dodi", (40, 90, 170), (235, 235, 240), 48)
    print("ok")
