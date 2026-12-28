"""Rakit klip uji mesin game jadi MP4 1080x1920: subtitle 1-3 kata per tokoh (scripts/hamparan.py), VO dan suara latar buatan sendiri.

Pakai: python -m video.uji_mesin_game.rakit --frame folder_png --keluar hasil.mp4 [--kerja folder]
"""
import argparse, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR / "scripts"))
import hamparan as H                     # noqa: E402
from . import waktu as W                 # noqa: E402

UKURAN = (1080, 1920); SR = 48000


def suara_latar(detik):
    """Dengung ruangan pelan dan detak jam dinding; tanpa langkah kaki dan tanpa derak api."""
    n = int(detik * SR); rng = np.random.default_rng(3)
    x = rng.standard_normal(n)
    for k in (96, 48): x = np.convolve(x, np.ones(k) / k, mode="same")
    x = x / (np.abs(x).max() + 1e-9) * 0.035
    t = np.arange(int(SR * 0.03)) / SR
    for i, d in enumerate(np.arange(0.4, detik, 1.0)):
        k = np.sin(2 * np.pi * (2400 if i % 2 == 0 else 2000) * t) * np.exp(-t * 260) * 0.05
        a = int(d * SR); x[a:a + len(k)] += k[:max(0, n - a)]
    return x


def campur(kerja, detik):
    total = suara_latar(detik)
    for f0, file, _, _ in W.UCAPAN:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(W.VO / file), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], check=True, capture_output=True).stdout
        v = np.frombuffer(raw, np.int16).astype(np.float32) / 32768 * 0.95
        a = int((f0 - 1) / W.FPS * SR); total[a:a + len(v)] += v[:max(0, len(total) - a)]
    total = np.clip(total, -1, 1); st = np.repeat((total * 32767).astype(np.int16)[:, None], 2, axis=1)
    p = kerja / "suara.wav"
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
    return p


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--frame", required=True); ap.add_argument("--keluar", required=True); ap.add_argument("--kerja")
    a = ap.parse_args()
    sumber = Path(a.frame); kerja = Path(a.kerja) if a.kerja else sumber.parent / "frame_rakit"
    if kerja.exists(): shutil.rmtree(kerja)
    (kerja / "f").mkdir(parents=True)
    jadwal = W.potongan_subtitle(); lalu = None
    for f in range(1, W.AKHIR + 1):
        p = sumber / f"{f:04d}.png"
        im = Image.open(p).convert("RGB").resize(UKURAN) if p.exists() else (lalu.copy() if lalu else Image.new("RGB", UKURAN))
        lalu = im
        for f0, f1, teks, siapa in jadwal:
            if f0 <= f <= f1: H.subtitle_tokoh(im, teks, siapa); break
        im.save(kerja / "f" / f"{f:04d}.png")
    wav = campur(kerja, W.AKHIR / W.FPS)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(W.FPS), "-i", str(kerja / "f" / "%04d.png"), "-i", str(wav),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", a.keluar], check=True)
    print("selesai:", a.keluar)


if __name__ == "__main__":
    main()
