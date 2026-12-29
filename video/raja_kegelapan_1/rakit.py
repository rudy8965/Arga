"""Rakit Raja Kegelapan bagian 1 jadi MP4 1080x1920 (file baru 29 Des 2026):
subtitle 1-3 kata (scripts/hamparan.py, narator tanpa label), VO narator rekaman Xb, suara latar buatan sendiri
yang sinkron dengan kejadian tiap shot, lalu kartu penutup BERSAMBUNG. Tanpa watermark, tanpa langkah kaki,
tanpa derak api.

Pakai: python -m video.raja_kegelapan_1.rakit --frame folder_png --keluar hasil.mp4 [--kerja folder]
"""
import argparse, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR / "scripts"))
import hamparan as H                     # noqa: E402
from . import waktu as W                 # noqa: E402

UKURAN = (1080, 1920); SR = 48000
F = {k: (a, b) for k, a, b, _ in W.SHOT}
FONT_SE = str(AKAR / "font" / "SpecialElite-Regular.ttf")
rng = np.random.default_rng(29)


def det(f): return (f - 1) / W.FPS


def tempel(x, bunyi, t, kuat=1.0):
    a = int(t * SR)
    if a >= len(x): return
    n = min(len(bunyi), len(x) - a); x[a:a + n] += bunyi[:n] * kuat


def lowpass(x, k):
    return np.convolve(x, np.ones(k) / k, mode="same")


def lonceng(dur=3.2):
    t = np.arange(int(dur * SR)) / SR
    y = sum(a * np.sin(2 * np.pi * fr * t) * np.exp(-t * d) for fr, a, d in ((262, 1, 1.1), (524, 0.6, 1.6), (628, 0.45, 2.0), (785, 0.3, 2.6), (1047, 0.2, 3.5)))
    return y * 0.35


def dentang(fr=1800, dur=0.9, kuat=0.4):   # logam dipukul (palu di landasan, palu jatuh)
    t = np.arange(int(dur * SR)) / SR
    y = sum(a * np.sin(2 * np.pi * fr * m * t) * np.exp(-t * d) for m, a, d in ((1, 1, 7), (2.76, 0.5, 11), (5.4, 0.25, 16)))
    y[:200] += rng.standard_normal(200) * 0.6
    return y * kuat


def gemuruh(dur=2.5, kuat=0.5):   # guntur dari asap Raja Kegelapan
    n = int(dur * SR); x = lowpass(lowpass(rng.standard_normal(n), 120), 60)
    t = np.arange(n) / SR; env = np.minimum(1, t / 0.08) * np.exp(-t * 1.4)
    return x / (np.abs(x).max() + 1e-9) * env * kuat


def denting(nada=(880, 1109, 1319, 1760), jarak=0.09, kuat=0.18):   # kilau sihir (peti, ramuan)
    out = np.zeros(int((len(nada) * jarak + 1.6) * SR)); t = np.arange(int(1.6 * SR)) / SR
    for i, fr in enumerate(nada): tempel(out, np.sin(2 * np.pi * fr * t) * np.exp(-t * 3) * kuat, i * jarak)
    return out


def detak(kuat=0.05):
    t = np.arange(int(SR * 0.03)) / SR
    return np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 260) * kuat


def dentuman(kuat=0.6):   # pukulan rendah saat mata merah menyala
    t = np.arange(int(SR * 1.8)) / SR
    return (np.sin(2 * np.pi * (55 + 30 * np.exp(-t * 6)) * t) * np.exp(-t * 2.2) + lowpass(rng.standard_normal(len(t)), 40) * np.exp(-t * 8) * 0.5) * kuat


def suara_latar(detik):
    n = int(detik * SR); t = np.arange(n) / SR; x = np.zeros(n)
    # dasar musik epik: dengung akor rendah yang makin gelap setelah kristal padam
    gelap = np.clip((t - det(F["k1b"][0] + 30)) / 3, 0, 1)
    for fr, a in ((55, 0.05), (82.4, 0.035), (110, 0.03), (130.8, 0.018)):
        x += np.sin(2 * np.pi * fr * t + np.sin(t * 0.3) * 0.4) * a * (0.6 + 0.4 * gelap)
    x += np.sin(2 * np.pi * 65.4 * t) * 0.03 * (1 - gelap)       # nada terang di awal (C), lalu hilang
    # angin: pelan di kota, lebih kencang saat asap Raja muncul dan di gerbang (mencekam)
    angin = lowpass(lowpass(rng.standard_normal(n), 200), 80); angin /= np.abs(angin).max() + 1e-9
    kuat_angin = np.full(n, 0.012)
    for k, v in (("k1a", 0.02), ("k1b", 0.02), ("k3b", 0.018), ("k4", 0.018), ("k5a", 0.05), ("k5b", 0.06), ("k6", 0.06), ("k12", 0.035), ("k13a", 0.04), ("k13b", 0.045)):
        a, b = F[k]; kuat_angin[int(det(a) * SR):int(det(b + 1) * SR)] = v
    for k in ("k2a", "k2b", "k7a", "k7b", "k8", "k9a", "k9b", "k10a", "k10b", "k11"):
        a, b = F[k]; kuat_angin[int(det(a) * SR):int(det(b + 1) * SR)] = 0.004
    x += angin * lowpass(kuat_angin, 4800)
    # kristal padam satu per satu (k1b): nada turun
    for i in range(3):
        t0 = det(F["k1b"][0] + 15 + i * 22); tt = np.arange(int(SR * 1.2)) / SR
        tempel(x, np.sin(2 * np.pi * (660 - 300 * tt) * tt) * np.exp(-tt * 3) * 0.12, t0)
    # kamar: jam berdetak
    a, b = F["k2a"][0], F["k2b"][1]
    for s in np.arange(det(a), det(b), 0.5): tempel(x, detak(), s)
    # lonceng tiga kali, di puncak ayunan (periode 25 frame)
    for i in range(3): tempel(x, lonceng(), det(F["k3a"][0] + 6 + i * 25), 1.0 - i * 0.1)
    # prajurit berlari: denting zirah tiap ayunan langkah (bukan suara langkah kaki)
    for f in range(F["k4"][0] + 4, F["k4"][0] + 45, 10): tempel(x, dentang(2600, 0.25, 0.05), det(f))
    # guntur saat kilat (k5b, k6) dan gemuruh saat wajah Raja muncul
    tempel(x, gemuruh(3.5, 0.35), det(F["k5a"][0] + 5))
    for f in range(F["k5b"][0], F["k6"][1] + 1):
        if any((f + i * 37) % 41 == 0 for i in range(4)): tempel(x, gemuruh(1.8, 0.4), det(f))
    # bengkel: dengung tungku pelan (tanpa derak), palu ke landasan, palu jatuh
    a, b = F["k7a"][0], F["k11"][1]
    tungku = lowpass(lowpass(rng.standard_normal(int(det(b - a + 1) * SR)), 400), 200)
    tempel(x, tungku / (np.abs(tungku).max() + 1e-9) * 0.03, det(a))
    for k in range(3):
        f = F["k7a"][0] + k * 22 + 8
        if f < F["k7b"][0]: tempel(x, dentang(1700, 0.8, 0.3), det(f))
    tempel(x, dentang(900, 1.2, 0.45), det(F["k7b"][0] + 18)); tempel(x, dentang(1000, 0.5, 0.15), det(F["k7b"][0] + 23))
    # peti dibuka: kilau sihir; ramuan Bunda: denting kecil
    tempel(x, denting(), det(F["k9a"][0] + 34)); tempel(x, denting((1319, 1568, 1976), 0.12, 0.1), det(F["k9b"][0] + 6))
    tempel(x, denting((1568, 1760), 0.15, 0.08), det(F["k10a"][0] + 14))
    # tali busur ditarik
    tt = np.arange(int(SR * 0.6)) / SR; tempel(x, np.sin(2 * np.pi * (180 + 120 * tt) * tt) * np.minimum(1, tt * 8) * np.exp(-tt * 2) * 0.05, det(F["k10b"][0] + 8))
    # mata merah menyala di gerbang
    tempel(x, dentuman(), det(F["k13b"][0] + 25))
    # kartu penutup: satu pukulan rendah
    tempel(x, dentuman(0.5), det(W.AKHIR + 2))
    return x


def campur(kerja, detik):
    total = suara_latar(detik)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(W.VO), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], check=True, capture_output=True).stdout
    v = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    v = v / (np.abs(v).max() + 1e-9) * 0.9
    a = int(W.OFFSET * SR); vo = np.zeros_like(total); n = min(len(v), len(vo) - a); vo[a:a + n] = v[:n]
    redam = 1 - 0.45 * np.clip(lowpass(np.abs(vo), 4800) * 12, 0, 1)      # suara latar mengalah saat narator bicara
    total = np.clip(total * redam + vo, -1, 1)
    st = np.repeat((total * 32767).astype(np.int16)[:, None], 2, axis=1)
    p = kerja / "suara.wav"
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
    return p


def kartu_penutup(latar, t):
    im = Image.blend(latar, Image.new("RGB", UKURAN, (6, 4, 8)), min(1.0, 0.55 + t * 0.6))
    d = ImageDraw.Draw(im); W_, H_ = UKURAN
    f1 = ImageFont.truetype(FONT_SE, 120); f2 = ImageFont.truetype(FONT_SE, 64)
    a = int(255 * min(1.0, t * 2.5))
    d.text((W_ / 2, H_ * 0.43), "BERSAMBUNG", font=f1, fill=(255, 212, 0), anchor="mm", stroke_width=4, stroke_fill=(10, 6, 8))
    if t > 0.25:
        for i, b in enumerate(("SIAPA YANG MENUNGGU", "DI GERBANG?")):
            d.text((W_ / 2, H_ * 0.53 + i * 84), b, font=f2, fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(10, 6, 8))
    return im if a else latar


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--frame", required=True); ap.add_argument("--keluar", required=True); ap.add_argument("--kerja")
    a = ap.parse_args()
    sumber = Path(a.frame); kerja = Path(a.kerja) if a.kerja else sumber.parent / "frame_rakit"
    if kerja.exists(): shutil.rmtree(kerja)
    (kerja / "f").mkdir(parents=True)
    jadwal = W.potongan_subtitle(); lalu = None
    tutup = int(W.PENUTUP * W.FPS)
    for f in range(1, W.AKHIR + tutup + 1):
        if f <= W.AKHIR:
            p = sumber / f"{f:04d}.png"
            im = Image.open(p).convert("RGB").resize(UKURAN) if p.exists() else (lalu.copy() if lalu else Image.new("RGB", UKURAN))
            lalu = im.copy()
            for f0, f1, teks in jadwal:
                if f0 <= f <= f1: H.subtitle_tokoh(im, teks, None); break
        else:
            im = kartu_penutup(lalu, (f - W.AKHIR) / tutup)
        im.save(kerja / "f" / f"{f:04d}.png")
    wav = campur(kerja, (W.AKHIR + tutup) / W.FPS)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(W.FPS), "-i", str(kerja / "f" / "%04d.png"), "-i", str(wav),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", a.keluar], check=True)
    print("selesai:", a.keluar)


if __name__ == "__main__":
    main()
