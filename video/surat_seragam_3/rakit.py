"""Rakit "Surat di Saku Seragam" bagian 3 jadi MP4.

Yang dikerjakan pada setiap frame hasil render:
- kilas balik 1998 dan montase diwarnai sepia dengan pinggir gelap; kantin kampus (sekitar 2003) diberi warna pudar
  hangat; khayalan Bu Ratih di kelas diberi tepi buram. Empat frame di awal dan akhir berganti pelan;
- subtitle gaya yang disetujui Xb (kacaurus): satu baris pendek 2-3 kata yang berganti mengikuti kata di VO,
  huruf tebal tegak kapital, putih dengan bayangan lembut; kalimat yang diucapkan tokoh diberi label nama dan
  warna tokoh itu (Bu Ratih: hijau toska);
- penutup: memudar ke hitam lalu tulisan "Tamat".
Suara: suara_latar.buat (VO + suara latar sinkron).

Pakai: python -m video.surat_seragam_3.rakit --frame build/surat_seragam_3/frame_akhir --keluar surat3.mp4
"""
import argparse
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import waktu as W, suara_latar

AKAR = Path(__file__).resolve().parents[2]
FONT = AKAR / "font" / "Oswald-Bold.woff"
PUTIH = (255, 255, 255)
GELAP = (18, 12, 8)
BATAS_LEBAR = 0.76
WARNA = {
    None: (PUTIH, None, None),
    "ARGA": (PUTIH, (255, 255, 255), (20, 20, 20)),
    "BUNDA": ((255, 150, 190), (255, 120, 170), PUTIH),
    "KAK NAYLA": ((190, 170, 255), (150, 125, 240), PUTIH),
    "ABAH": ((255, 214, 10), (255, 200, 0), (20, 20, 20)),
    "BU RATIH": ((120, 230, 210), (60, 190, 170), PUTIH),
}


# ------------------------------------------------------------------ subtitle
def _jadwal():
    """[(frame awal, frame akhir, teks, label)] dari waktu kata di VO."""
    kutip = []
    for no, i0, i1, siapa in W.UCAPAN:
        k = W.KALIMAT[no - 1]["kata"]
        kutip.append((no, i0, len(k) - 1 if i1 is None else i1, W.LABEL[siapa]))

    def label(no, i):
        for n, a, b, lb in kutip:
            if n == no and a <= i <= b:
                return lb
        return None

    pot = []
    for kal in W.KALIMAT:
        no, kata = kal["no"], kal["kata"]
        kini, lb_kini, t_kini = [], None, None
        for i, (w, t) in enumerate(kata):
            lb = label(no, i)
            bersih = w.replace('"', "")
            calon = " ".join(kini + [bersih])
            akhir_kal = kini and re.search(r"[.?!]$", kini[-1])
            if kini and (lb != lb_kini or len(kini) >= 3 or len(calon) > 20 or akhir_kal):
                pot.append([t_kini, " ".join(kini), lb_kini])
                kini = []
            if not kini:
                t_kini, lb_kini = t, lb
            kini.append(bersih)
        if kini:
            pot.append([t_kini, " ".join(kini), lb_kini])
        pot[-1].append(kal["selesai"])
    out = []
    for j, p in enumerate(pot):
        t0 = p[0]
        if len(p) == 4:
            t1 = min(p[3] + 0.35, pot[j + 1][0] if j + 1 < len(pot) else p[3] + 0.35)
        else:
            t1 = pot[j + 1][0]
        out.append((W.F(t0 - 0.05), W.F(t1) - 1, p[1].upper().rstrip(","), p[2]))
    return out


JADWAL = _jadwal()


def tulis_subtitle(im, teks, siapa=None):
    w, h = im.size
    warna, warna_label, huruf_label = WARNA[siapa]
    cx, cy = w / 2, h * 0.66
    f = ImageFont.truetype(str(FONT), int(w * 0.068))
    d = ImageDraw.Draw(im)
    tepi = max(1, int(f.size * 0.04))
    while True:
        kotak = d.textbbox((cx, cy), teks, font=f, anchor="mm", stroke_width=tepi)
        if kotak[2] - kotak[0] <= w * BATAS_LEBAR or f.size <= 10:
            break
        f = ImageFont.truetype(str(FONT), f.size - 2)
    bayang = Image.new("L", im.size, 0)
    ImageDraw.Draw(bayang).text((cx, cy + f.size * 0.06), teks, font=f, fill=190, anchor="mm",
                               stroke_width=max(2, int(f.size * 0.09)), stroke_fill=190)
    bayang = bayang.filter(ImageFilter.GaussianBlur(max(2, f.size * 0.07)))
    im.paste(Image.new("RGB", im.size, GELAP), (0, 0), bayang)
    d = ImageDraw.Draw(im)
    if siapa:
        fl = ImageFont.truetype(str(FONT), int(f.size * 0.5))
        lk = d.textbbox((0, 0), siapa, font=fl, anchor="mm")
        lw, lh = lk[2] - lk[0], lk[3] - lk[1]
        px, py = fl.size * 0.55, fl.size * 0.3
        ly = kotak[1] - py - lh / 2 - f.size * 0.18
        d.rounded_rectangle((cx - lw / 2 - px, ly - lh / 2 - py, cx + lw / 2 + px, ly + lh / 2 + py),
                            radius=int(fl.size * 0.35), fill=warna_label)
        d.text((cx, ly), siapa, font=fl, fill=huruf_label, anchor="mm")
    d.text((cx, cy), teks, font=f, fill=warna, anchor="mm", stroke_width=tepi, stroke_fill=GELAP)
    return im


# ------------------------------------------------------------------ warna
def _pinggir(h, w, kuat=0.45, mulai=0.55):
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    return np.clip(1.0 - kuat * (r - mulai).clip(0) ** 1.3, 0.45, 1)[..., None]


def sepia(a):
    abu = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    s = np.stack([abu * 1.07 + 0.05, abu * 0.86 + 0.03, abu * 0.62], axis=-1)
    return s * _pinggir(*abu.shape)


def kenangan(a):
    """Warna pudar hangat: kontras turun, kuning naik sedikit."""
    s = a * 0.82 + 0.1
    s = s * np.array([1.06, 1.0, 0.86], dtype=np.float32)
    return s * _pinggir(a.shape[0], a.shape[1], 0.3, 0.7)


def _kuat(f, f0, f1):
    return min(1.0, (f - f0 + 1) / 4, (f1 - f + 1) / 4)


def warnai(im, f):
    for rentang, fungsi in ((W.SEPIA, sepia), (W.KENANGAN, kenangan)):
        for f0, f1 in rentang:
            if f0 <= f <= f1:
                a = np.asarray(im).astype(np.float32) / 255.0
                k = _kuat(f, f0, f1)
                return Image.fromarray((np.clip(a * (1 - k) + fungsi(a) * k, 0, 1) * 255).astype(np.uint8))
    for f0, f1 in W.KHAYALAN:
        if f0 <= f <= f1:
            buram = im.filter(ImageFilter.GaussianBlur(im.size[0] * 0.02))
            w, h = im.size
            topeng = Image.new("L", im.size, 0)
            ImageDraw.Draw(topeng).ellipse((w * 0.12, h * 0.12, w * 0.88, h * 0.88), fill=255)
            topeng = topeng.filter(ImageFilter.GaussianBlur(w * 0.08))
            terang = Image.blend(im, Image.new("RGB", im.size, (255, 246, 226)), 0.08)
            return Image.composite(terang, buram, topeng)
    return im


def penutup(im, f):
    if f < W.F_PUDAR:
        return im
    k = min(1.0, (f - W.F_PUDAR) / (W.F_TAMAT - W.F_PUDAR))
    im = Image.blend(im, Image.new("RGB", im.size, (0, 0, 0)), k)
    if f >= W.F_TAMAT:
        a = min(1.0, (f - W.F_TAMAT) / 18)
        w, h = im.size
        lap = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lap)
        fj = ImageFont.truetype(str(FONT), int(w * 0.13))
        d.text((w / 2, h * 0.47), "TAMAT", font=fj, fill=(255, 214, 10, int(255 * a)), anchor="mm")
        fk = ImageFont.truetype(str(FONT), int(w * 0.04))
        d.text((w / 2, h * 0.55), "SURAT DI SAKU SERAGAM", font=fk, fill=(255, 255, 255, int(230 * a)), anchor="mm")
        im = Image.alpha_composite(im.convert("RGBA"), lap).convert("RGB")
    return im


def subtitle_pada(f):
    for a, b, t, s in JADWAL:
        if a <= f <= b:
            return t, s
    return None


def olah(p, f):
    im = Image.open(p).convert("RGB")
    im = warnai(im, f)
    t = subtitle_pada(f)
    if t and f < W.F_PUDAR:
        tulis_subtitle(im, *t)
    return penutup(im, f)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", required=True)
    ap.add_argument("--keluar", required=True)
    ap.add_argument("--crf", default="18")
    a = ap.parse_args()
    sumber = Path(a.frame)
    kerja = sumber.parent / (sumber.name + "_rakit")
    if kerja.exists():
        shutil.rmtree(kerja)
    kerja.mkdir(parents=True)
    pngs = sorted(sumber.glob("*.png"))
    for p in pngs:
        f = int(p.stem)
        olah(p, f).save(kerja / f"{f:04d}.png")
    wav = suara_latar.buat(kerja / "suara.wav")
    f_awal = int(pngs[0].stem)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(W.FPS), "-start_number", str(f_awal),
                    "-i", str(kerja / "%04d.png"), "-ss", str((f_awal - 1) / W.FPS), "-i", str(wav),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", a.crf, "-preset", "medium",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.keluar], check=True)
    print("selesai:", a.keluar)


if __name__ == "__main__":
    main()
