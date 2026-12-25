"""Rakit "Aku Didaftarkan Lomba Masak" Bagian 1 jadi MP4 1080x1920 (gaya setara Kacaurus).

- Subtitle 1-3 kata mengikuti waktu kata VO (scripts/hamparan.py): label nama berwarna untuk tokoh yang bicara,
  narator putih tanpa label. Pak RT dan Bu Wati diberi warna label sendiri (hanya di memori, file lain tidak diubah).
- Tanpa watermark.
- Akhir: gambar memudar hitam, lalu tulisan BERSAMBUNG.
- Suara: VO per tokoh (vo_gabung.py) + suara latar buatan sendiri (suara_latar.py).

Pakai: python -m video.lomba_masak_1.rakit --frame folder_png --keluar hasil.mp4 [--kerja folder]
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR / "scripts"))
import hamparan as H                     # noqa: E402

from . import waktu as W                 # noqa: E402
from . import suara_latar                # noqa: E402
from . import vo_gabung as VG            # noqa: E402

UKURAN = (1080, 1920)
FONT = AKAR / "font" / "Oswald-Bold.woff"
H.WARNA["pak_rt"] = ((140, 200, 120), (200, 240, 180))
H.NAMA_TAMPIL["pak_rt"] = "PAK RT"
H.WARNA["bu_wati"] = ((250, 150, 90), (255, 200, 160))
H.NAMA_TAMPIL["bu_wati"] = "BU WATI"
DETIK_BERSAMBUNG = 2.5


def bersambung(n):
    w, h = UKURAN
    f = ImageFont.truetype(str(FONT), int(w * 0.1))
    f2 = ImageFont.truetype(str(FONT), int(w * 0.04))
    hasil = []
    for i in range(n):
        a = min(1.0, max(0.0, (i - 4) / 12))
        im = Image.new("RGB", UKURAN, (0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((w / 2, h * 0.48), "BERSAMBUNG", font=f, fill=tuple(int(c * a) for c in (255, 214, 10)), anchor="mm")
        d.text((w / 2, h * 0.55), "SIAPA YANG MENDAFTARKAN ARGA?", font=f2, fill=tuple(int(c * a) for c in (240, 240, 240)), anchor="mm")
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
        if f >= W.PUDAR0:
            x = min(1.0, (f - W.PUDAR0) / max(1, W.PUDAR1 - W.PUDAR0))
            im = Image.blend(im, hitam, x)
        else:
            for f0, f1, teks, siapa in jadwal:
                if f0 <= f <= f1:
                    H.subtitle_tokoh(im, teks, siapa)
                    break
        im.save(kerja / f"{f:04d}.png")
    n_akhir = int(DETIK_BERSAMBUNG * W.FPS)
    for i, im in enumerate(bersambung(n_akhir)):
        im.save(kerja / f"{W.AKHIR + 1 + i:04d}.png")
    detik_total = (W.AKHIR + n_akhir) / W.FPS
    wav = suara_latar.buat(kerja.parent / "suara.wav", VG.buat(), detik_total)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(W.FPS), "-i", str(kerja / "%04d.png"), "-i", str(wav),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", a.keluar], check=True)
    print("selesai:", a.keluar)


if __name__ == "__main__":
    main()
