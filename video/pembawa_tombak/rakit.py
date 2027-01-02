"""Rakit Aku Cuma Pembawa Tombak jadi MP4 1080x1920 (file baru 1 Jan 2027): subtitle kuning satu kata gaya gasular
(subtitle.py), VO narator rekaman Xb, suara latar buatan sendiri yang sinkron dengan kejadian tiap shot (gamelan pelan,
terompet perang, benturan senjata, langkah raksasa, dentang tombak, retak dan runtuh batu), lalu kartu penutup TAMAT.
Tanpa watermark, tanpa langkah kaki, tanpa derak api.

Pakai: python -m video.pembawa_tombak.rakit --frame folder_png --keluar hasil.mp4 [--kerja folder]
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
F = {s[3]: (s[1], s[2]) for s in W.SHOT}
FONT_SE = str(AKAR / "font" / "LuckiestGuy-Regular.ttf")
rng = np.random.default_rng(101)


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


def bonang(fr, kuat=0.05):   # gong kecil gamelan
    t = np.arange(int(SR * 1.6)) / SR
    return (np.sin(2 * np.pi * fr * t) + 0.4 * np.sin(2 * np.pi * fr * 2.7 * t) * np.exp(-t * 4)) * np.exp(-t * 2.2) * kuat


def gong(kuat=0.3):   # gong besar bergetar
    t = np.arange(int(SR * 5)) / SR
    return (np.sin(2 * np.pi * 65 * t) * (1 + 0.3 * np.sin(2 * np.pi * 3 * t)) + 0.4 * np.sin(2 * np.pi * 131 * t)) * np.exp(-t * 0.8) * kuat


def terompet(dur=2.4, kuat=0.18):   # sangkakala perang
    t = np.arange(int(SR * dur)) / SR; fr = 196 + 6 * np.sin(2 * np.pi * 5 * t)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    y = sum(np.sin(ph * k) / k ** 0.8 for k in range(1, 7))
    return y / np.abs(y).max() * np.minimum(1, t / 0.25) * np.minimum(1, (dur - t) / 0.5) * kuat


def benturan(dur, kuat=0.05):   # riuh senjata beradu dari kejauhan
    x = np.zeros(int(SR * dur))
    for c in np.arange(0, dur - 0.3, 0.11): tempel(x, dentang(rng.uniform(1400, 3200), 0.25, rng.uniform(0.2, 1)), c + rng.uniform(0, 0.08))
    return x * kuat


def suara_latar(detik):
    n = int(detik * SR); t = np.arange(n) / SR; x = np.zeros(n)
    def s(k, p=0.0): a, b = F[k]; return det(a + (b - a) * p)
    PELOG = (294, 311, 349, 415, 440, 523, 587)
    # latar nada: tenang di barak, tegang di medan perang, gelap saat Arga jatuh, terang di akhir
    TENANG = ((146.8, .025), (220, .02)); TEGANG = ((110, .03), (116.5, .02), (164.8, .02)); GELAP = ((98, .035), (103.8, .025)); TERANG = ((146.8, .03), (185, .025), (220, .025), (293.7, .02))
    bagian = [(0, s("b17"), TENANG), (s("b17"), s("s05"), GELAP), (s("s05"), s("s08"), TENANG), (s("s08"), s("s29"), TEGANG), (s("s29"), s("s35"), GELAP), (s("s35"), s("s43"), TEGANG), (s("s43"), detik, TERANG)]
    for a, b, nd in bagian:
        i0, i1 = int(a * SR), int(b * SR); tt = t[i0:i1]; env = np.clip(np.minimum(1, (tt - a) / 1.0) * np.minimum(1, (b - tt) / 1.0 + 0.0001), 0, 1)
        for fr, amp in nd: x[i0:i1] += np.sin(2 * np.pi * fr * tt + np.sin(tt * 0.3) * 0.4) * amp * env
    # gamelan pelan di desa dan upacara, dan di akhir
    for a, b in ((0, s("b12")), (s("s42"), detik)):
        for i, c in enumerate(np.arange(a + 0.4, b - 0.5, 0.75)): tempel(x, bonang(PELOG[(i * 3) % 7], 0.035), c)
    # senjata desa: cangkul berdengung, air, palu berdenting
    tempel(x, desis(s("b02", 1) - s("b02"), 0.025, 3), s("b02")); tempel(x, wus(0.5, 0.05), s("b03", 0.3))
    for p in (0.2, 0.45, 0.7): tempel(x, dentang(2400, 0.5, 0.18), s("b04", p))
    # seribu senjata, terbang ke tangan pemiliknya
    tempel(x, gong(0.3), s("b06", 0.1))
    for i, k in enumerate(("b07",) * 5): tempel(x, dentang(1800 + i * 250, 0.4, 0.12), s("b07", 0.1 + i * 0.18))
    for p in np.arange(0.15, 0.9, 0.12): tempel(x, wus(0.4, 0.06), s("b08", p))
    tempel(x, wus(0.6, 0.1), s("b09", 0.2)); tempel(x, desis(0.6, 0.05, 6), s("b09", 0.35))
    tempel(x, desis(0.4, 0.07, 10), s("b10", 0.3)); tempel(x, pecah(0.12), s("b10", 0.35))
    # hening saat tidak ada senjata bergerak, lalu tawa panglima
    tempel(x, gong(0.2), s("b14", 0.2)); tempel(x, sorak(s("b16", 1) - s("b15"), 0.05), s("b15", 0.1))
    # ditendang ke lumpur
    tempel(x, wus(0.4, 0.1), s("b17", 0.2)); tempel(x, dentuman(0.35), s("b17", 0.6))
    for p in (0.3, 0.55, 0.8): tempel(x, dentang(900, 0.3, 0.08), s("b18", p))
    for c in np.arange(s("s05"), s("s08"), 0.9): tempel(x, wus(0.35, 0.05), c)   # ayunan bambu
    # terompet perang dan pasukan batu
    tempel(x, terompet(2.6, 0.2), s("s08", 0.1))
    tempel(x, dentuman(0.8), s("s09", 0.3)); tempel(x, auman(2.0, 0.22, 55), s("s09", 0.5))
    for c in np.arange(s("s10"), s("b19"), 0.6): tempel(x, gemuruh(0.8, 0.12), c)
    tempel(x, gong(0.35), s("s10", 0.15)); tempel(x, benturan(s("s16") - s("b19"), 0.04), s("b19"))
    tempel(x, wus(0.5, 0.1), s("b19", 0.2)); tempel(x, dentang(2200, 0.6, 0.3), s("b19", 0.35)); tempel(x, desis(1.2, 0.06, 2), s("b19", 0.45))
    tempel(x, desis(0.5, 0.08, 10), s("b20", 0.1)); tempel(x, dentang(3200, 0.5, 0.3), s("b20", 0.45)); tempel(x, pecah(0.15), s("b20", 0.45))
    for p in (0.2, 0.5, 0.8): tempel(x, dentuman(0.35), s("s18", p))
    tempel(x, dentuman(0.8), s("s16", 0.3)); tempel(x, pecah(0.35), s("s16", 0.35))
    tempel(x, dentuman(0.6), s("s17", 0.2)); tempel(x, wus(0.6, 0.08), s("s17", 0.1))
    tempel(x, wus(0.5, 0.08), s("s19", 0.3)); tempel(x, auman(1.2, 0.12, 60), s("s19", 0.5))
    # duel
    tempel(x, wus(0.5, 0.1), s("s21", 0.5)); tempel(x, dentang(2600, 1.4, 0.55), s("s22", 0.1)); tempel(x, dentuman(0.5), s("s22", 0.1))
    tempel(x, auman(1.6, 0.18, 80), s("s24", 0.2))
    tempel(x, wus(0.7, 0.12), s("s25", 0.3)); tempel(x, pecah(0.45), s("s25", 0.65))
    tempel(x, dentang(3400, 0.5, 0.25), s("s27", 0.3)); tempel(x, desis(0.8, 0.06, 4), s("s27", 0.35))
    tempel(x, dentuman(0.8), s("s29", 0.3)); tempel(x, gemuruh(1.2, 0.3), s("s29", 0.5))
    tempel(x, auman(2.0, 0.2, 50), s("s31", 0.3))
    tempel(x, gong(0.15), s("s33", 0.2))
    tempel(x, wus(0.4, 0.12), s("s35", 0.6)); tempel(x, pecah(0.6), s("s36", 0.1)); tempel(x, dentuman(0.9), s("s36", 0.1))
    tempel(x, desis(s("s39") - s("s37"), 0.05, 3), s("s37")); tempel(x, pecah(0.25), s("s37", 0.5))
    tempel(x, gemuruh(s("s43") - s("s39"), 0.35), s("s39", 0.15)); tempel(x, pecah(0.4), s("s39", 0.3))
    tempel(x, desis(s("s43") - s("s40"), 0.07, 8), s("s40", 0.1))
    tempel(x, gong(0.3), s("b23", 0.1))
    tempel(x, sorak(s("s47") - s("s42") + 1.5, 0.08), s("s42", 0.1)); tempel(x, sorak(s("s47", 1) - s("s47"), 0.07), s("s47"))
    tempel(x, gong(0.25), det(W.AKHIR + 4))
    return x / max(1.0, np.abs(x).max() / 0.6)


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
        for i, b in enumerate(("ANAK PEMBAWA TOMBAK", "KINI SEORANG KESATRIA")):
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
