"""Rakit "Mukaku Jadi Stiker WA" Bagian 3 jadi MP4 1080x1920: subtitle gaya kacaurus (maks 3 kata, label nama
pembicara berwarna), layar memudar hitam di akhir lalu tulisan "Tamat", dan suara (VO Xb + suara latar buatan
sendiri dari suara_latar.py).

Pakai: python -m video.stiker_wa_3.rakit --frame folder_png --keluar hasil.mp4
Folder frame berisi 0001.png sampai AKHIR (hasil render 1080x1920).
"""
import argparse
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from video.remot_hilang import rakit as RK
from . import waktu as W
from . import suara_latar

AKAR = Path(__file__).resolve().parents[2]
FONT = AKAR / "font" / "Oswald-Bold.woff"
UKURAN = (1080, 1920)
# warna label NENEK ditambahkan di memori saja (file video lain tidak diubah)
RK.WARNA.setdefault("NENEK", ((150, 232, 170), (110, 210, 140), (20, 20, 20)))
LABEL = {"abah": "ABAH", "nayla": "KAK NAYLA", "arga": "ARGA", "bunda": "BUNDA", "nenek": "NENEK", None: None}


def tamat(n_frame):
    """Layar hitam dengan tulisan TAMAT yang muncul pelan, satu detik hening lebih dulu."""
    w, h = UKURAN
    f = ImageFont.truetype(str(FONT), int(w * 0.11))
    f2 = ImageFont.truetype(str(FONT), int(w * 0.045))
    hasil = []
    for i in range(n_frame):
        a = min(1.0, max(0.0, (i - 6) / 14))
        im = Image.new("RGB", UKURAN, (0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((w / 2, h * 0.48), "TAMAT", font=f, fill=tuple(int(c * a) for c in (255, 214, 10)), anchor="mm")
        d.text((w / 2, h * 0.55), "MUKAKU JADI STIKER WA", font=f2, fill=tuple(int(c * a) for c in (240, 240, 240)), anchor="mm")
        hasil.append(im)
    return hasil


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", required=True)
    ap.add_argument("--keluar", required=True)
    ap.add_argument("--kerja", default=None)
    a = ap.parse_args()
    sumber = Path(a.frame)
    kerja = Path(a.kerja) if a.kerja else sumber.parent / "frame_rakit"
    if kerja.exists():
        shutil.rmtree(kerja)
    kerja.mkdir(parents=True)
    jadwal = W.potongan_subtitle()
    hitam = Image.new("RGB", UKURAN, (0, 0, 0))
    lalu = None
    for f in range(1, W.AKHIR + 1):
        p = sumber / f"{f:04d}.png"
        if p.exists():
            im = Image.open(p).convert("RGB")
            if im.size != UKURAN:
                im = im.resize(UKURAN, Image.LANCZOS)
            lalu = im
        else:
            im = lalu.copy() if lalu is not None else hitam.copy()
        if W.PUDAR0 <= f:
            x = min(1.0, (f - W.PUDAR0) / max(1, W.PUDAR1 - W.PUDAR0))
            im = Image.blend(im, hitam, x)
        for f0, f1, teks, siapa in jadwal:
            if f0 <= f <= f1 and f < W.PUDAR0:
                RK.tulis_subtitle(im, teks, LABEL.get(siapa))
        im.save(kerja / f"{f:04d}.png")
    for i, im in enumerate(tamat(W.AKHIR_VIDEO - W.AKHIR)):
        im.save(kerja / f"{W.AKHIR + 1 + i:04d}.png")
    wav = suara_latar.buat(kerja.parent / "suara.wav", Path(__file__).resolve().parent / "vo.mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(W.FPS), "-i", str(kerja / "%04d.png"), "-i", str(wav),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", a.keluar], check=True)
    print("selesai:", a.keluar)


if __name__ == "__main__":
    main()
