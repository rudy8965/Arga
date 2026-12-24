"""Pratinjau kecil video jadi (file baru, 24 Des 2026), supaya Claude bisa memeriksa gerak, subtitle dan
suara sebelum Xb mengunduh video besar: video 360x640 dan lembar gambar (satu frame tiap 2 detik).

Pakai:
  python scripts/pratinjau.py --video hasil.mp4 --keluar folder
  python scripts/pratinjau.py --frame /tmp/semua --fps 30 --keluar folder     (dari frame PNG, tanpa suara)
"""
import argparse
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw


def lembar(sumber, keluar, tiap=2.0, kolom=6, lebar=180):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(sumber), "-vf", f"fps=1/{tiap},scale={lebar}:-2",
                        f"{tmp}/%04d.jpg"], check=True)
        gambar = sorted(Path(tmp).glob("*.jpg"))
        if not gambar:
            return
        w, h = Image.open(gambar[0]).size
        baris = (len(gambar) + kolom - 1) // kolom
        im = Image.new("RGB", (kolom * w, baris * (h + 18)), (20, 20, 20))
        d = ImageDraw.Draw(im)
        for i, p in enumerate(gambar):
            x, y = (i % kolom) * w, (i // kolom) * (h + 18)
            im.paste(Image.open(p), (x, y + 18))
            d.text((x + 4, y + 3), f"{i * tiap:.0f} dtk", fill=(255, 220, 0))
        im.save(keluar, quality=85)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video")
    ap.add_argument("--frame")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--keluar", required=True)
    a = ap.parse_args()
    out = Path(a.keluar)
    out.mkdir(parents=True, exist_ok=True)
    kecil = out / "pratinjau.mp4"
    if a.video:
        masuk = ["-i", a.video]
    else:
        awal = min(int(p.stem) for p in Path(a.frame).glob("*.png"))
        masuk = ["-framerate", str(a.fps), "-start_number", str(awal), "-i", str(Path(a.frame) / "%04d.png")]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *masuk, "-vf", "scale=360:640", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "30", "-preset", "medium", "-c:a", "aac", "-b:a", "64k",
                    "-movflags", "+faststart", str(kecil)], check=True)
    lembar(kecil, out / "lembar.jpg")
    print("pratinjau:", kecil, f"{kecil.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
