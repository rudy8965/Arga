"""Rakit frame hasil render jadi MP4: subtitle dua baris, suara latar, lalu encode dengan ffmpeg.

Contoh:
  python scripts/rakit.py kerupuk_terakhir --mutu video
"""
import argparse
import importlib
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR))
sys.path.insert(0, str(AKAR / "scripts"))
FONT = AKAR / "font" / "Oswald-Bold.woff"


def tulis_subtitle(im, teks):
    """Subtitle putih bergaris tepi gelap, dua baris, di sepertiga bawah layar."""
    w, h = im.size
    d = ImageDraw.Draw(im)
    uk = int(w * 0.068)
    f = ImageFont.truetype(str(FONT), uk)
    baris = teks.split("\n")
    tinggi = int(uk * 1.18)
    y = int(h * 0.74) - tinggi * len(baris) // 2
    for b in baris:
        b = b.upper()
        lb = d.textlength(b, font=f)
        d.text(((w - lb) / 2, y), b, font=f, fill=(255, 255, 255), stroke_width=max(2, uk // 9), stroke_fill=(30, 18, 12))
        y += tinggi
    return im


def subtitle_pada(daftar, frame):
    for a, b, t in daftar:
        if a <= frame <= b:
            return t
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--mutu", default="video")
    ap.add_argument("--keluar", default=None)
    a = ap.parse_args()

    mod = importlib.import_module(f"video.{a.video}.adegan")
    kerja = AKAR / "build" / a.video
    sumber = kerja / f"frame_{a.mutu}"
    hasil = kerja / "frame_rakit"
    if hasil.exists():
        shutil.rmtree(hasil)
    hasil.mkdir(parents=True)
    frames = sorted(sumber.glob("*.png"))
    if not frames:
        sys.exit(f"Tidak ada frame di {sumber}")
    for p in frames:
        n = int(p.stem)
        im = Image.open(p).convert("RGB")
        t = subtitle_pada(mod.SUBTITLE, n)
        if t:
            tulis_subtitle(im, t)
        im.save(hasil / f"{n:04d}.png")

    # suara latar khusus video ini kalau ada (video/<nama>/suara_latar.py), kalau tidak pakai yang umum
    try:
        suara_video = importlib.import_module(f"video.{a.video}.suara_latar")
    except ModuleNotFoundError:
        suara_video = None
    if suara_video:
        wav = suara_video.buat(kerja / "suara.wav", mod)
    else:
        import suara
        potong = [a for a, _, _ in mod.SUBTITLE[1:]]
        wav = suara.buat(kerja / "suara.wav", mod.FRAME_AKHIR / mod.FPS, mod.FPS, potong)

    keluar = Path(a.keluar) if a.keluar else kerja / f"{a.video}.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(mod.FPS), "-i", str(hasil / "%04d.png"),
        "-i", str(wav), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(keluar),
    ], check=True)
    print("selesai:", keluar)


if __name__ == "__main__":
    main()
