"""Rakit Pagar Tinggi di Sekolah jadi MP4 1080x1920 (file baru 29 Des 2026):
subtitle maks 3 kata, kecil, di tengah dalam batas aman (subtitle.py), VO narator rekaman Xb, suara latar buatan sendiri
yang sinkron dengan kejadian tiap shot, lalu kartu penutup TAMAT. Tanpa watermark, tanpa langkah kaki,
tanpa derak api.

Pakai: python -m video.pagar_tinggi.rakit --frame folder_png --keluar hasil.mp4 [--kerja folder]
"""
import argparse, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

AKAR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AKAR / "scripts"))
import hamparan as H                     # noqa: E402
from . import waktu as W                 # noqa: E402
from . import subtitle as S              # noqa: E402

UKURAN = (1080, 1920); SR = 48000
F = {k: (a, b) for k, a, b in W.SHOT}
FONT_SE = str(AKAR / "font" / "LuckiestGuy-Regular.ttf")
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


def gemuruh(dur=2.5, kuat=0.5):   # gemuruh langkah raksasa / tanah bergetar
    n = int(dur * SR); x = lowpass(lowpass(rng.standard_normal(n), 120), 60)
    t = np.arange(n) / SR; env = np.minimum(1, t / 0.08) * np.exp(-t * 1.4)
    return x / (np.abs(x).max() + 1e-9) * env * kuat


def denting(nada=(880, 1109, 1319, 1760), jarak=0.09, kuat=0.18):   # kilau sihir di telapak tangan
    out = np.zeros(int((len(nada) * jarak + 1.6) * SR)); t = np.arange(int(1.6 * SR)) / SR
    for i, fr in enumerate(nada): tempel(out, np.sin(2 * np.pi * fr * t) * np.exp(-t * 3) * kuat, i * jarak)
    return out


def detak(kuat=0.05):
    t = np.arange(int(SR * 0.03)) / SR
    return np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 260) * kuat


def dentuman(kuat=0.6):   # pukulan rendah (langkah raksasa, pukulan Arga)
    t = np.arange(int(SR * 1.8)) / SR
    return (np.sin(2 * np.pi * (55 + 30 * np.exp(-t * 6)) * t) * np.exp(-t * 2.2) + lowpass(rng.standard_normal(len(t)), 40) * np.exp(-t * 8) * 0.5) * kuat


def desis(dur=1.5, kuat=0.1, terang=6):   # napas beku / es merambat: desis dingin
    n = int(dur * SR); x = rng.standard_normal(n) - lowpass(rng.standard_normal(n), terang)
    t = np.arange(n) / SR; env = np.minimum(1, t / 0.2) * np.minimum(1, (dur - t) / 0.4)
    return x / (np.abs(x).max() + 1e-9) * env * kuat


def wus(dur=0.7, kuat=0.08):   # panah angin / bola sihir terbang
    n = int(dur * SR); x = lowpass(rng.standard_normal(n), 12); t = np.arange(n) / SR
    return x / (np.abs(x).max() + 1e-9) * np.sin(np.pi * t / dur) ** 2 * kuat


def pecah(kuat=0.4):   # es retak dan pecah berderai
    out = np.zeros(int(SR * 2.5))
    for i in range(40):
        t = np.arange(int(SR * 0.25)) / SR; fr = rng.uniform(2500, 6500)
        tempel(out, np.sin(2 * np.pi * fr * t) * np.exp(-t * rng.uniform(25, 60)) * rng.uniform(0.2, 1), rng.uniform(0, 1.8) ** 1.5)
    tempel(out, dentuman(0.6), 0)
    return out * kuat


def tangis(dur=2.6, kuat=0.06):   # tangis bayi lembut (nada naik turun)
    t = np.arange(int(dur * SR)) / SR; fr = 420 + 90 * np.sin(2 * np.pi * 1.6 * t)
    env = np.clip(np.sin(2 * np.pi * 0.8 * t), 0, 1) ** 0.6
    return (np.sin(2 * np.pi * np.cumsum(fr) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(fr) / SR)) * env * kuat


def sorak(dur=3.0, kuat=0.08):   # murid bersorak
    n = int(dur * SR); x = lowpass(rng.standard_normal(n), 6); t = np.arange(n) / SR
    for _ in range(14): tempel(x, np.sin(2 * np.pi * rng.uniform(300, 700) * np.arange(int(SR * 0.4)) / SR) * np.exp(-np.arange(int(SR * 0.4)) / SR * 6) * 0.3, rng.uniform(0, dur - 0.5))
    return x / (np.abs(x).max() + 1e-9) * np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.6) * kuat


def auman(dur=2.4, kuat=0.5, dasar=70):   # auman naga: nada rendah bergetar + desis
    n = int(dur * SR); t = np.arange(n) / SR
    fr = dasar + 25 * np.sin(2 * np.pi * 5 * t) + 30 * np.exp(-t * 1.5)
    y = np.sin(2 * np.pi * np.cumsum(fr) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(fr) / SR)
    y += lowpass(rng.standard_normal(n), 20) * 1.5
    env = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.6)
    return y / (np.abs(y).max() + 1e-9) * env * kuat


def kepak(kuat=0.12):   # kepakan sayap besar
    n = int(SR * 0.7); t = np.arange(n) / SR; x = lowpass(rng.standard_normal(n), 60)
    return x / (np.abs(x).max() + 1e-9) * np.sin(np.pi * t / 0.7) ** 3 * kuat


def boing(kuat=0.08):   # lompatan katak / per membal
    t = np.arange(int(SR * 0.35)) / SR; fr = 220 + 520 * t / 0.35
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 7) * kuat


def plop(kuat=0.06, nada=500):   # gelembung air / tutup toples terbuka
    t = np.arange(int(SR * 0.18)) / SR; fr = nada + 900 * t / 0.18
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 25) * kuat


def ombak(dur, kuat=0.05):   # ombak jus berdebur pelan
    n = int(dur * SR); t = np.arange(n) / SR; x = lowpass(lowpass(rng.standard_normal(n), 60), 30)
    return x / (np.abs(x).max() + 1e-9) * (0.4 + 0.6 * np.sin(2 * np.pi * t / 3.2) ** 2) * np.minimum(1, t / 0.5) * np.minimum(1, (dur - t) / 0.5) * kuat


def nada(fr, dur=0.35, kuat=0.06):   # nada kotak musik (marimba lembut)
    t = np.arange(int(SR * dur)) / SR
    return (np.sin(2 * np.pi * fr * t) + 0.3 * np.sin(4 * np.pi * fr * t)) * np.exp(-t * 6) * kuat


def lagu(mulai, akhir, x, not_=(523, 659, 784, 659, 587, 698, 880, 698), jarak=0.32, kuat=0.05):
    c, i = mulai, 0
    while c < akhir - 0.3: tempel(x, nada(not_[i % len(not_)], 0.4, kuat), c); c += jarak; i += 1


def hujan_deras(dur, kuat=0.06):   # desau hujan
    n = int(dur * SR); x = rng.standard_normal(n) - lowpass(rng.standard_normal(n), 3)
    t = np.arange(n) / SR; env = np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 1.5)
    return x / (np.abs(x).max() + 1e-9) * env * kuat


def guntur(kuat=0.25):   # gemuruh guntur jauh, lembut (tidak menakutkan)
    return gemuruh(3.5, kuat)


def tendang(kuat=0.15):   # bola ditendang
    t = np.arange(int(SR * 0.2)) / SR
    return (np.sin(2 * np.pi * 110 * t) * np.exp(-t * 30) + lowpass(rng.standard_normal(len(t)), 6) * np.exp(-t * 50) * 0.5) * kuat


def taruh(kuat=0.08):   # meja kayu ditumpuk
    t = np.arange(int(SR * 0.25)) / SR
    return (np.sin(2 * np.pi * 180 * t) * np.exp(-t * 25) + np.sin(2 * np.pi * 420 * t) * np.exp(-t * 40) * 0.4) * kuat


def suara_latar(detik):
    n = int(detik * SR); t = np.arange(n) / SR; x = np.zeros(n)
    def s(k, p=0.0): a, b = F[k]; return det(a + (b - a) * p)
    CERIA = ((130.8, .03), (164.8, .025), (196, .02)); TEGANG = ((110, .03), (130.8, .025), (155.6, .02)); TERANG = ((130.8, .035), (164.8, .03), (196, .03), (261.6, .02))
    bagian = [(0, s("s30"), CERIA), (s("s30"), s("s44"), TEGANG), (s("s44"), s("s56"), CERIA), (s("s56"), detik, TERANG)]
    for a, b, nd in bagian:
        i0, i1 = int(a * SR), int(b * SR); tt = t[i0:i1]; env = np.minimum(1, (tt - a) / 1.0) * np.minimum(1, (b - tt) / 1.0 + 0.0001)
        for fr, amp in nd: x[i0:i1] += np.sin(2 * np.pi * fr * tt + np.sin(tt * 0.3) * 0.4) * amp * np.clip(env, 0, 1)
    # burung pagi dan suara anak bermain dari kejauhan
    for a, b in ((0, s("s30")), (s("s56"), detik)):
        for c in np.arange(a + 0.3, b, 1.4):
            tt = np.arange(int(SR * 0.12)) / SR; tempel(x, np.sin(2 * np.pi * (2600 + 800 * np.sin(tt * 60)) * tt) * np.exp(-tt * 20) * 0.018, c + rng.uniform(0, 0.4))
    tempel(x, sorak(s("s09") - s("s07"), 0.025), s("s07")); tempel(x, sorak(s("s11") - s("s08"), 0.03), s("s08"))
    for c in np.arange(s("s10"), s("s11"), 0.43): tempel(x, tendang(0.03), c)
    for c in np.arange(s("s08"), s("s09"), 0.7): tempel(x, tendang(0.08), c)
    # lonceng sekolah (s12)
    for i in range(2): tempel(x, lonceng(2.8), s("s12") + 0.2 + i * 0.9, 0.6 - i * 0.15)
    # tendangan Dodi, bola melambung, jatuh di seberang (s13-s15), bola kembali (s18)
    tempel(x, tendang(0.2), det(F["s13"][0] + 30)); tempel(x, wus(1.2, 0.08), s("s14")); tempel(x, tendang(0.08), s("s15", 0.15)); tempel(x, tendang(0.05), s("s15", 0.3))
    tempel(x, wus(1.2, 0.08), s("s18")); tempel(x, tendang(0.08), s("s18", 0.95))
    tempel(x, sorak(1.6, 0.05), s("s22") + 0.1)
    tempel(x, wus(0.9, 0.06), det(F["s23"][0] + 22))
    for c in np.arange(s("s24"), s("s25"), (F["s24"][1] - F["s24"][0]) / 3 / W.FPS): tempel(x, wus(0.9, 0.05), c)
    # badai: hujan deras, guntur lembut, sungai meluap
    tempel(x, guntur(0.2), s("s30", 0.4)); tempel(x, hujan_deras(s("s56") - s("s31") + 1, 0.07), s("s30", 0.6))
    for k in ("s31", "s33", "s35"): tempel(x, guntur(0.12), s(k, 0.3))
    tempel(x, ombak(s("s34") - s("s32"), 0.07), s("s32"))
    for c in np.arange(s("s35"), s("s36"), 0.35): tempel(x, dentang(900, 0.2, 0.03), c)   # gerbang besi digoyang
    # tangga dari meja: meja ditumpuk satu per satu
    for k in ("s40", "s42"):
        for j in range(8): tempel(x, taruh(0.1), s(k, j / 8 + 0.03))
    tempel(x, denting((523, 659, 784, 1047), 0.12, 0.08), s("s44"))
    tempel(x, sorak(s("s48") - s("s47"), 0.06), s("s47") + 0.1)
    tempel(x, denting((784, 988, 1175, 1568), 0.1, 0.06), s("s51"))
    # pagi: lonceng, bongkar tembok, taman bermain, sorak
    tempel(x, lonceng(2.6), s("s56") + 0.2, 0.4)
    for c in np.arange(s("s56"), s("s57"), 0.6): tempel(x, taruh(0.05), c + rng.uniform(0, 0.2))
    tempel(x, sorak(s("s59") - s("s57"), 0.06), s("s57") + 0.2)
    for c in np.arange(s("s58"), s("s59"), 0.8): tempel(x, tendang(0.05), c)
    tempel(x, denting((523, 659, 784, 1047), 0.12, 0.1), det(W.AKHIR + 4))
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
    d.text((W_ / 2, H_ * 0.43), "TAMAT", font=f1, fill=(255, 212, 0), anchor="mm", stroke_width=4, stroke_fill=(10, 6, 8))
    if t > 0.25:
        for i, b in enumerate(("TEMAN YANG MENOLONG", "TAK BISA DIPISAHKAN")):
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
                if f0 <= f <= f1: S.tulis(im, teks); break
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
