"""Rakit "Remot yang Hilang" jadi MP4 dengan subtitle gaya kacaurus (permintaan Xb, 17 Des 2026,
dari contoh video yang Xb kirim): satu baris pendek 2-3 kata yang berganti mengikuti suara,
huruf tebal tegak (Oswald Bold) kapital, putih dengan bayangan gelap lembut. Kalimat yang diucapkan
tokoh diberi label nama kecil di atasnya dan warna khas tokoh itu.

Pakai: python -m video.remot_hilang.rakit --mutu kecil [--keluar file.mp4]
Frame dibaca dari build/remot_hilang/frame_<mutu> (kilas balik sepia sudah diterapkan).
Waktu tiap potongan dibagi rata menurut panjang huruf di dalam rentang kalimatnya.
"""
import argparse
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import adegan, suara_latar

AKAR = Path(__file__).resolve().parents[2]
FONT = AKAR / "font" / "Oswald-Bold.woff"
PUTIH = (255, 255, 255)
GELAP = (18, 12, 8)

# siapa yang bicara di kalimat berkutip (waktu mulai kalimat -> tokoh)
PEMBICARA = {25.19: "ARGA", 32.20: "ARGA", 34.27: "KAK NAYLA", 45.23: "BUNDA", 52.96: "ABAH"}
# warna teks, warna label, warna huruf label
WARNA = {
    None: (PUTIH, None, None),
    "ARGA": (PUTIH, (255, 255, 255), (20, 20, 20)),
    "BUNDA": ((255, 150, 190), (255, 120, 170), PUTIH),
    "KAK NAYLA": ((190, 170, 255), (150, 125, 240), PUTIH),
    "ABAH": ((255, 214, 10), (255, 200, 0), (20, 20, 20)),
}


def _potong(teks):
    """Pecah kalimat jadi potongan pendek (maks 3 kata / 20 huruf), tidak melewati pindah baris asli."""
    hasil = []
    for baris in teks.replace('"', "").split("\n"):
        kata = baris.split()
        kini = []
        for k in kata:
            calon = " ".join(kini + [k])
            if kini and (len(kini) >= 3 or len(calon) > 20):
                hasil.append(" ".join(kini))
                kini = [k]
            else:
                kini.append(k)
        if kini:
            hasil.append(" ".join(kini))
    # potongan satu kata pendek di akhir digabung ke sebelumnya kalau masih muat
    rapi = []
    for h in hasil:
        if rapi and len(h.split()) == 1 and len(rapi[-1]) + len(h) < 22 and len(rapi[-1].split()) < 4:
            rapi[-1] = rapi[-1] + " " + h
        else:
            rapi.append(h)
    return rapi


def _jadwal():
    out = []
    kal = adegan._KALIMAT
    for i, (t, teks) in enumerate(kal):
        f0 = adegan.F(t)
        f1 = adegan.F(kal[i + 1][0]) - 1 if i + 1 < len(kal) else adegan.FRAME_AKHIR
        siapa = PEMBICARA.get(t)
        pot = _potong(teks)
        bobot = [len(p) + 4 for p in pot]
        total = sum(bobot)
        a = f0
        for j, (p, w) in enumerate(zip(pot, bobot)):
            b = f1 if j == len(pot) - 1 else a + max(8, round((f1 - f0 + 1) * w / total)) - 1
            out.append((a, min(b, f1), p.upper(), siapa))
            a = b + 1
    return out


JADWAL = _jadwal()


def tulis_subtitle(im, teks, siapa=None):
    w, h = im.size
    warna, warna_label, huruf_label = WARNA[siapa]
    f = ImageFont.truetype(str(FONT), int(w * 0.085))
    d = ImageDraw.Draw(im)
    while d.textlength(teks, font=f) > w * 0.9:
        f = ImageFont.truetype(str(FONT), f.size - 2)
    lb = d.textlength(teks, font=f)
    x, y = (w - lb) / 2, int(h * 0.68)
    tepi = max(1, int(f.size * 0.04))
    # bayangan gelap lembut
    bayang = Image.new("L", im.size, 0)
    ImageDraw.Draw(bayang).text((x, y + f.size * 0.06), teks, font=f, fill=190,
                               stroke_width=max(2, int(f.size * 0.09)), stroke_fill=190)
    bayang = bayang.filter(ImageFilter.GaussianBlur(max(2, f.size * 0.07)))
    im.paste(Image.new("RGB", im.size, GELAP), (0, 0), bayang)
    d = ImageDraw.Draw(im)
    if siapa:
        fl = ImageFont.truetype(str(FONT), int(f.size * 0.5))
        ll = d.textlength(siapa, font=fl)
        px, py = fl.size * 0.6, fl.size * 0.22
        lx0 = (w - ll) / 2 - px
        ly0 = y - fl.size - py * 2 + f.size * 0.02
        d.rounded_rectangle((lx0, ly0, lx0 + ll + 2 * px, ly0 + fl.size + 2 * py), radius=int(fl.size * 0.35),
                            fill=warna_label)
        d.text(((w - ll) / 2, ly0 + py - fl.size * 0.12), siapa, font=fl, fill=huruf_label)
    d.text((x, y), teks, font=f, fill=warna, stroke_width=tepi, stroke_fill=GELAP)
    return im


def subtitle_pada(frame):
    for a, b, t, siapa in JADWAL:
        if a <= frame <= b:
            return t, siapa
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mutu", default="video")
    ap.add_argument("--keluar", default=None)
    a = ap.parse_args()
    kerja = AKAR / "build" / "remot_hilang"
    sumber = kerja / f"frame_{a.mutu}"
    hasil = kerja / "frame_rakit"
    if hasil.exists():
        shutil.rmtree(hasil)
    hasil.mkdir(parents=True)
    for p in sorted(sumber.glob("*.png")):
        n = int(p.stem)
        im = Image.open(p).convert("RGB")
        t = subtitle_pada(n)
        if t:
            tulis_subtitle(im, *t)
        im.save(hasil / f"{n:04d}.png")
    wav = suara_latar.buat(kerja / "suara.wav", adegan)
    keluar = Path(a.keluar) if a.keluar else kerja / "remot_hilang.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(adegan.FPS), "-i", str(hasil / "%04d.png"),
        "-i", str(wav), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(keluar),
    ], check=True)
    print("selesai:", keluar)


if __name__ == "__main__":
    main()
