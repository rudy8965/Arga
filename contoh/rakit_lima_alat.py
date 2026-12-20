"""Rakit contoh lima alat jadi MP4: subtitle gaya kacaurus (dari video/remot_hilang/rakit.py, dipakai tanpa diubah),
dua kalimat VO di waktu yang sama dengan mulut tokoh, dan suara latar baru yang sinkron dengan kejadian:
dengung ruangan sore, burung di luar jendela, gelas diangkat, tegukan, gelas ditaruh, dan dentum kecil saat kaget.
Tidak ada bunyi derak api.

Pakai: ARGA_VO=... python -m contoh.rakit_lima_alat --frame build/contoh_lima_alat/frame_video --keluar contoh.mp4
"""
import argparse
import math
import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image

from video.remot_hilang import rakit as RK
from . import lima_alat as LA

SR = 48000


def _jadwal_subtitle():
    out = []
    for siapa, t0, t1, tv, teks in LA.KALIMAT:
        f0 = LA.F(tv)
        f1 = LA.F(tv + (t1 - t0)) - 1
        label = {"arga": "ARGA", "nayla": "KAK NAYLA"}[siapa]
        pot = RK._potong(teks)
        bobot = [len(p) + 4 for p in pot]
        a = f0
        for j, (p, w) in enumerate(zip(pot, bobot)):
            b = f1 if j == len(pot) - 1 else a + max(8, round((f1 - f0 + 1) * w / sum(bobot))) - 1
            out.append((a, min(b, f1), p.upper(), label))
            a = b + 1
    return out


def _vo(path, t0, t1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(t1 - t0), "-i", str(path), "-ac", "2",
                          "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
    n = int(0.03 * SR)
    x[:n] *= np.linspace(0, 1, n)[:, None]
    x[-n:] *= np.linspace(1, 0, n)[:, None]
    return x


def _saring(x, a):
    """Saringan lolos-rendah satu kutub sederhana."""
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc)
        y[i] = acc
    return y


def _amplop(n, serang, lepas):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(1e-4, serang)) * np.exp(-t / max(1e-4, lepas))


def _denting(rnd, frek=2600, lama=0.5, kuat=0.18):
    n = int(lama * SR)
    t = np.arange(n) / SR
    s = sum(math.exp(-k * 0.7) * np.sin(2 * np.pi * frek * r * t + rnd.uniform(0, 6)) for k, r in enumerate((1, 2.31, 3.9, 5.2)))
    return kuat * s * _amplop(n, 0.001, lama / 6)


def _ketuk(rnd, frek=180, lama=0.12, kuat=0.25):
    n = int(lama * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * frek * t * (1 - 0.3 * t / lama)) + 0.3 * np.random.default_rng(rnd.randint(0, 10 ** 6)).standard_normal(n) * np.exp(-t / 0.01)
    return kuat * s * _amplop(n, 0.0015, lama / 4)


def _teguk(rnd, kuat=0.22):
    """Bunyi menelan: dentum rendah dengan nada naik singkat dan sedikit desir."""
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    f = 110 + 240 * (t / t[-1]) ** 2
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * _amplop(n, 0.01, 0.07)
    desir = _saring(np.random.default_rng(rnd.randint(0, 10 ** 6)).standard_normal(n), 0.2) * _amplop(n, 0.005, 0.04) * 0.4
    return kuat * (s + desir)


def _cuit(rnd, kuat=0.03):
    """Kicau burung pendek di kejauhan (dua sampai empat nada naik turun cepat)."""
    bagian = []
    for _ in range(rnd.randint(2, 4)):
        n = int(rnd.uniform(0.05, 0.09) * SR)
        t = np.arange(n) / SR
        f0 = rnd.uniform(3000, 4200)
        f = f0 + 900 * np.sin(np.pi * t / t[-1]) * rnd.choice((1, -1))
        bagian.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 2)
        bagian.append(np.zeros(int(rnd.uniform(0.03, 0.07) * SR)))
    return kuat * np.concatenate(bagian)


def _taruh(buf, x, detik, kiri=1.0, kanan=1.0):
    i = int(detik * SR)
    if i >= len(buf):
        return
    m = min(len(x), len(buf) - i)
    if x.ndim == 1:
        buf[i:i + m, 0] += x[:m] * kiri
        buf[i:i + m, 1] += x[:m] * kanan
    else:
        buf[i:i + m] += x[:m]


def suara(path_keluar, kejadian, vo_path):
    rnd = np.random.default_rng(20)
    import random
    rr = random.Random(5)
    durasi = LA.AKHIR / LA.FPS + 0.3
    n = int(durasi * SR)
    buf = np.zeros((n, 2), dtype=np.float64)
    # dengung ruangan sore: derau cokelat sangat pelan, sedikit berbeda kiri-kanan
    for k in (0, 1):
        d = np.cumsum(rnd.standard_normal(n)) * 0.002
        d -= _saring(d, 0.0005)
        buf[:, k] += 0.022 * d / (np.abs(d).max() + 1e-9)
    # burung di luar jendela (kiri, jauh)
    t = 0.4
    while t < durasi - 0.5:
        _taruh(buf, _cuit(rr), t, 0.9, 0.45)
        t += rr.uniform(1.2, 2.6)
    # kalimat VO
    vol = 1.0
    for siapa, t0, t1, tv, teks in LA.KALIMAT:
        _taruh(buf, _vo(vo_path, t0, t1) * vol, tv)
    f = lambda fr: (fr - 1) / LA.FPS  # noqa: E731
    _taruh(buf, _ketuk(rr, 520, 0.18, 0.12), f(kejadian["kaget"]))                 # dentum kecil saat kaget
    _taruh(buf, _denting(rr, 2400, 0.35, 0.06) + 0, f(kejadian["ambil"]), 0.8, 0.6)  # gelas terangkat, es berdenting
    _taruh(buf, _denting(rr, 3300, 0.3, 0.04), f(kejadian["ambil"]) + 0.08, 0.8, 0.6)
    for i in range(3):                                                                # tiga tegukan
        _taruh(buf, _teguk(rr), f(kejadian["minum"]) + 0.62 + i * 0.36, 0.75, 0.6)
    _taruh(buf, _ketuk(rr, 240, 0.12, 0.2), f(kejadian["taruh"]) + 0.02, 0.75, 0.6)   # gelas ditaruh
    _taruh(buf, _denting(rr, 2900, 0.4, 0.05), f(kejadian["taruh"]) + 0.03, 0.75, 0.6)
    puncak = np.abs(buf).max()
    if puncak > 0.95:
        buf *= 0.95 / puncak
    data = (np.clip(buf, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path_keluar), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    return path_keluar


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", required=True)
    ap.add_argument("--keluar", required=True)
    ap.add_argument("--kejadian", default="210,212,262,282,176")
    a = ap.parse_args()
    ambil, minum, selesai, taruh, kaget = (int(v) for v in a.kejadian.split(","))
    kejadian = {"ambil": ambil, "minum": minum, "selesai": selesai, "taruh": taruh, "kaget": kaget}
    sumber = Path(a.frame)
    kerja = sumber.parent / "frame_rakit"
    if kerja.exists():
        shutil.rmtree(kerja)
    kerja.mkdir(parents=True)
    jadwal = _jadwal_subtitle()
    for p in sorted(sumber.glob("*.png")):
        nfr = int(p.stem)
        im = Image.open(p).convert("RGB")
        for f0, f1, teks, siapa in jadwal:
            if f0 <= nfr <= f1:
                RK.tulis_subtitle(im, teks, siapa)
        im.save(kerja / f"{nfr:04d}.png")
    wav = suara(sumber.parent / "suara.wav", kejadian, LA.VO)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(LA.FPS), "-i", str(kerja / "%04d.png"),
                    "-i", str(wav), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", a.keluar], check=True)
    print("selesai:", a.keluar)


if __name__ == "__main__":
    main()
