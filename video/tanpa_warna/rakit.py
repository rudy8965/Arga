"""Rakit Aku Lahir Tanpa Sihir di Dunia Penyihir jadi MP4 1080x1920 (file baru 29 Des 2026):
subtitle maks 3 kata, kecil, di tengah dalam batas aman (subtitle.py), VO narator rekaman Xb, suara latar buatan sendiri
yang sinkron dengan kejadian tiap shot, lalu kartu penutup TAMAT. Tanpa watermark, tanpa langkah kaki,
tanpa derak api.

Pakai: python -m video.tanpa_warna.rakit --frame folder_png --keluar hasil.mp4 [--kerja folder]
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


def suara_latar(detik):
    n = int(detik * SR); t = np.arange(n) / SR; x = np.zeros(n)
    def s(k, p=0.0): a, b = F[k]; return det(a + (b - a) * p)
    # musik dasar: akor hangat (siang), sedih (kelas, malam), dingin mencekam (raksasa), meriah di akhir
    bagian = [(0, s("s10"), ((130.8, .03), (164.8, .02), (196, .02))), (s("s10"), s("s16"), ((110, .03), (130.8, .02), (164.8, .015))),
              (s("s16"), s("s36"), ((55, .05), (58.3, .03), (82.4, .03))), (s("s36"), s("s43"), ((98, .035), (130.8, .03), (164.8, .025), (196, .02))),
              (s("s43"), detik, ((130.8, .035), (164.8, .03), (196, .03), (261.6, .02)))]
    for a, b, nada in bagian:
        i0, i1 = int(a * SR), int(b * SR); tt = t[i0:i1]; env = np.minimum(1, (tt - a) / 1.0) * np.minimum(1, (b - tt) / 1.0 + 0.0001)
        for fr, amp in nada: x[i0:i1] += np.sin(2 * np.pi * fr * tt + np.sin(tt * 0.3) * 0.4) * amp * np.clip(env, 0, 1)
    # angin: pelan saat santai, kencang saat salju dan raksasa (mencekam)
    angin = lowpass(lowpass(rng.standard_normal(n), 200), 80); angin /= np.abs(angin).max() + 1e-9
    kuat = np.full(n, 0.006)
    for a, b, v in ((s("s01"), s("s02"), 0.01), (s("s05"), s("s06"), 0.012), (s("s16"), s("s17"), 0.03), (s("s17"), s("s30"), 0.05), (s("s30"), s("s36"), 0.06), (s("s36"), s("s45"), 0.04)):
        kuat[int(a * SR):int(b * SR)] = v
    for k in ("s02", "s03", "s04", "s06", "s10", "s11", "s12", "s46"): kuat[int(s(k) * SR):int(s(k, 1) * SR)] = 0.002
    x += angin * lowpass(kuat, 4800)
    # s01 warga menyalakan sihir; s02 bayi menangis lalu telapak menyala; s03 api Abah (tanpa derak); s04 sembuh
    for i in range(5): tempel(x, denting((880 + i * 110, 1320 + i * 110), 0.08, 0.06), det(F["s01"][0] + 15 + i * 6))
    tempel(x, tangis(), s("s02") + 0.3); tempel(x, denting((1047, 1319, 1568, 2093), 0.1, 0.1), det(F["s02"][0] + 62))
    tempel(x, wus(0.6, 0.12), det(F["s03"][0] + 22)); tempel(x, denting((1568, 1976, 2349), 0.12, 0.07), det(F["s04"][0] + 28))
    # s05 panah angin Nayla
    tempel(x, wus(0.8, 0.14), det(F["s05"][0] + 26)); tempel(x, dentang(600, 0.3, 0.12), det(F["s05"][0] + 48))
    # s07-08 Arga mencoba sihir: nada kosong turun
    tt = np.arange(int(SR * 0.9)) / SR
    for k in ("s07", "s08"): tempel(x, np.sin(2 * np.pi * (520 - 200 * tt) * tt) * np.exp(-tt * 3) * 0.06, s(k, 0.4))
    # s11 tawa murid (nada pendek naik turun), s12 papan nilai
    for i in range(8):
        tt = np.arange(int(SR * 0.18)) / SR; tempel(x, np.sin(2 * np.pi * (500 + (i % 3) * 80) * tt) * np.exp(-tt * 12) * 0.04, det(F["s11"][0] + 20) + i * 0.22)
    tempel(x, dentang(300, 0.8, 0.12), s("s12", 0.5))
    # s13-15 malam: jangkrik pelan
    a, b = s("s13"), s("s16")
    for c in np.arange(a, b, 0.35):
        tt = np.arange(int(SR * 0.05)) / SR; tempel(x, np.sin(2 * np.pi * 4200 * tt) * np.exp(-tt * 60) * 0.012, c + rng.uniform(0, 0.1))
    # s16 salju turun: denting dingin; s17-19 langkah raksasa mengguncang tanah
    tempel(x, denting((2093, 2637, 3136), 0.3, 0.05), s("s16") + 0.5)
    for f in range(F["s17"][0] + 10, F["s19"][1], 22): tempel(x, dentuman(0.35 if f < F["s18"][0] else 0.55), det(f))
    for f in range(F["s20"][0] + 10, F["s29"][1], 44): tempel(x, dentuman(0.25), det(f))
    # napas beku (s20, s22, s24), bola sihir warga membeku (s22), api Abah padam (s24)
    for k in ("s20", "s22", "s24"): tempel(x, desis(min(3.5, s(k, 1) - s(k)), 0.12), s(k))
    for i in range(5): tempel(x, wus(0.9, 0.08), det(F["s22"][0] + 8 + i * 4))
    tempel(x, wus(1.0, 0.15), det(F["s23"][0] + 10)); tempel(x, desis(1.2, 0.1, 3), det(F["s24"][0] + 12))
    # es merambat (s25-26), panah ke mata raksasa dan pecah jadi salju (s27-28)
    tempel(x, desis(s("s26", 1) - s("s25", 0.5), 0.07, 20), s("s25", 0.5))
    tempel(x, wus(0.9, 0.15), det(F["s27"][0] + 22)); tempel(x, pecah(0.15), det(F["s28"][0] + 20))
    # warna memudar (s29): nada turun panjang; raksasa menoleh, keluarga jatuh, tangan terangkat
    tt = np.arange(int(SR * 3.5)) / SR; tempel(x, np.sin(2 * np.pi * (330 - 120 * tt / 3.5) * tt) * np.exp(-tt * 0.6) * 0.06, s("s29"))
    tempel(x, dentuman(0.4), s("s30", 0.2)); tempel(x, dentuman(0.3), det(F["s31"][0] + 10)); tempel(x, gemuruh(3.0, 0.3), s("s32"))
    # tangan keluarga di pundak: merah, hijau, biru; aliran warna; telapak Arga merah, hijau, biru, pelangi
    tempel(x, denting((523, 659), 0.1, 0.08), det(F["s36"][0] + 12)); tempel(x, denting((587, 740), 0.1, 0.08), det(F["s37"][0] + 12))
    tempel(x, denting((659, 831), 0.1, 0.08), det(F["s38"][0] + 12)); tempel(x, denting((784, 988, 1175, 1568), 0.15, 0.08), s("s39") + 0.3)
    for v, nada in ((140.71, (523, 784)), (142.61, (587, 880)), (143.65, (659, 988)), (144.69, (784, 988, 1175, 1568, 2093))):
        tempel(x, denting(nada, 0.08, 0.1), v + W.OFFSET)
    # lompatan dan pukulan (s43), retak lalu pecah berderai (s44)
    tempel(x, wus(1.4, 0.18), det(F["s43"][0] + 20)); tempel(x, dentuman(0.8), det(F["s43"][0] + 70))
    tempel(x, dentang(3000, 1.0, 0.1), det(F["s44"][0] + 5)); tempel(x, pecah(0.5), det(F["s44"][0] + 45))
    # pagi: burung pelan; s46 murid bersorak
    for c in np.arange(s("s45"), s("s45", 1), 0.9):
        tt = np.arange(int(SR * 0.12)) / SR; tempel(x, np.sin(2 * np.pi * (2600 + 800 * np.sin(tt * 60)) * tt) * np.exp(-tt * 20) * 0.03, c + rng.uniform(0, 0.4))
    tempel(x, sorak(s("s46", 1) - s("s46") - 0.2, 0.08), s("s46") + 0.3)
    # kartu TAMAT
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
        for i, b in enumerate(("SEMUA WARNA", "ADA DI DALAMMU")):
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
