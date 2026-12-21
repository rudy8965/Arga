"""Rakit "Surat di Saku Seragam" Bagian 2 jadi MP4: warna kilas balik sepia (8b memudar ke sepia di ujungnya),
khayalan Arga dengan tepi buram terang, subtitle gaya kacaurus (maks 3 kata, label nama pembicara berwarna),
layar memudar hitam di akhir lalu tulisan "Bersambung", dan suara (VO Xb + suara latar buatan sendiri).

Pakai: python -m video.surat_seragam_2.rakit --frame folder_png --keluar hasil.mp4
Folder frame berisi 0001.png sampai AKHIR (hasil render, ukuran berapa pun; dirakit ke 1080x1920).
"""
import argparse
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from video.remot_hilang import rakit as RK
from . import waktu as W
from . import suara_latar

AKAR = Path(__file__).resolve().parents[2]
FONT = AKAR / "font" / "Oswald-Bold.woff"
UKURAN = (1080, 1920)
LABEL = {"abah": "ABAH", "bunda": "BUNDA", "nayla": "KAK NAYLA", "arga": "ARGA", None: None}


def sepia(im, kuat):
    a = np.asarray(im.convert("RGB")).astype(np.float32) / 255.0
    abu = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    s = np.stack([abu * 1.08 + 0.06, abu * 0.88 + 0.035, abu * 0.62 + 0.0], axis=-1)
    h, w = abu.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    pinggir = np.clip(1.0 - 0.5 * (r - 0.55).clip(0) ** 1.3, 0.42, 1)[..., None]
    rng = np.random.default_rng(int(kuat * 1000) + h)
    butir = rng.normal(0, 0.018, (h, w, 1)).astype(np.float32)
    s = s * pinggir + butir
    hasil = a * (1 - kuat) + s * kuat
    return Image.fromarray((np.clip(hasil, 0, 1) * 255).astype(np.uint8))


def khayal(im):
    """Tepi gambar buram dan terang seperti lamunan, tengah tetap tajam."""
    w, h = im.size
    buram = im.filter(ImageFilter.GaussianBlur(w * 0.012))
    terang = Image.blend(buram, Image.new("RGB", im.size, (255, 246, 226)), 0.35)
    m = Image.new("L", im.size, 255)
    ImageDraw.Draw(m).ellipse((w * 0.12, h * 0.16, w * 0.88, h * 0.84), fill=0)
    m = m.filter(ImageFilter.GaussianBlur(w * 0.08))
    return Image.composite(terang, im, m)


def kuat_sepia(f):
    for k in W.KILAS_BALIK:
        f0, f1 = W.S[k]
        if f0 <= f <= f1:
            return 1.0
    f0, f1 = W.S["8b"]
    if f1 - 18 <= f <= f1:
        return (f - (f1 - 18)) / 18 * 0.85
    return 0.0


def bersambung(n_frame):
    """Layar hitam dengan tulisan BERSAMBUNG yang muncul pelan."""
    w, h = UKURAN
    f = ImageFont.truetype(str(FONT), int(w * 0.11))
    hasil = []
    for i in range(n_frame):
        a = min(1.0, i / 14)
        im = Image.new("RGB", UKURAN, (0, 0, 0))
        d = ImageDraw.Draw(im)
        warna = tuple(int(c * a) for c in (255, 214, 10))
        d.text((w / 2, h * 0.48), "BERSAMBUNG", font=f, fill=warna, anchor="mm")
        f2 = ImageFont.truetype(str(FONT), int(w * 0.045))
        d.text((w / 2, h * 0.55), "SURAT DI SAKU SERAGAM", font=f2, fill=tuple(int(c * a) for c in (240, 240, 240)), anchor="mm")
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
        ks = kuat_sepia(f)
        if ks > 0:
            im = sepia(im, ks)
        if W.S["16b"][0] <= f <= W.S["16b"][1]:
            im = khayal(im)
        if W.PUDAR0 <= f:
            x = min(1.0, (f - W.PUDAR0) / max(1, W.PUDAR1 - W.PUDAR0))
            im = Image.blend(im, hitam, x)
        for f0, f1, teks, siapa in jadwal:
            if f0 <= f <= f1 and f < W.PUDAR0:
                RK.tulis_subtitle(im, teks, LABEL[siapa])
        im.save(kerja / f"{f:04d}.png")
    for i, im in enumerate(bersambung(W.AKHIR_VIDEO - W.AKHIR)):
        im.save(kerja / f"{W.AKHIR + 1 + i:04d}.png")
    wav = suara_latar.buat(kerja.parent / "suara.wav", Path(__file__).resolve().parent / "vo.mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(W.FPS), "-i", str(kerja / "%04d.png"), "-i", str(wav),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", a.keluar], check=True)
    print("selesai:", a.keluar)


if __name__ == "__main__":
    main()
