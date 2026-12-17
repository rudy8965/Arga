"""Suara latar buatan sendiri (numpy) untuk "Remot yang Hilang", sinkron dengan kejadian di adegan.py.

Isi: suara narasi Arga (rekaman VO milik pemilik repo, dibaca lewat ffmpeg), dengung ruangan, musik drama TV
yang pelan, detak jam tiap detik (lebih keras saat close-up jam), tepukan tangan di meja, gesekan saat Arga
bangkit, nada lucu saat semua membeku, langkah Bunda, derit sofa, bantal terlempar dan jatuh, laci, pintu
lemari, tas, kain cucian, sorak tetangga "Gol!", klik pintu kulkas dan dengung freezer, denting es, desir
kilas balik, dan tiga nada "bersambung". Tanpa suara api. Latar mengecil saat narasi terdengar.
Hasilnya WAV 48 kHz stereo.

Lokasi VO: variabel lingkungan ARGA_VO_REMOT, atau /mnt/project-files/arga/suara-remot/vo_remot_elevenlabs.mp3.
Kalau berkas VO tidak ada, hanya suara latar yang dibuat.
"""
import os
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 48000
VO_BAWAAN = "/mnt/project-files/arga/suara-remot/vo_remot_elevenlabs.mp3"


def _f2s(f, fps):
    return int((f - 1) / fps * SR)


def _saring_rendah(x, ks=(64, 32)):
    for k in ks:
        x = np.convolve(x, np.ones(k) / k, mode="same")
    return x


def _taruh(out, a, k):
    if a >= len(out) or a < 0:
        return
    n = min(len(k), len(out) - a)
    out[a:a + n] += k[:n]


def _amplop(n, naik, turun):
    e = np.ones(n)
    a, b = min(n, int(naik * SR)), min(n, int(turun * SR))
    if a:
        e[:a] = np.linspace(0, 1, a)
    if b:
        e[-b:] *= np.linspace(1, 0, b)
    return e


def _desis(rng, detik, rendah=3, tinggi=None):
    """Derau berwarna: rendah = lebar perata (makin besar makin gelap), tinggi = buang bagian bas."""
    n = int(SR * detik)
    x = rng.standard_normal(n)
    if tinggi:
        x = x - _saring_rendah(x, (tinggi,))
    return _saring_rendah(x, (rendah,))


def _nada(frek, detik, luruh, harmoni=(1.0, 0.35, 0.15)):
    t = np.arange(int(SR * detik)) / SR
    y = sum(a * np.sin(2 * np.pi * frek * (i + 1) * t) for i, a in enumerate(harmoni))
    return y * np.exp(-t * luruh)


def _baca_vo(path):
    p = Path(os.environ.get("ARGA_VO_REMOT", path))
    if not p.exists():
        print(f"VO tidak ditemukan di {p}, suara latar dibuat tanpa narasi")
        return None
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-f", "s16le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).reshape(-1, 2).astype(np.float64) / 32768.0


def buat(path, mod):
    fps = mod.FPS
    S = mod.S
    K = mod.KEJADIAN
    n = int(mod.FRAME_AKHIR / fps * SR) + SR
    rng = np.random.default_rng(17)
    L = np.zeros(n)
    Rk = np.zeros(n)
    t = np.arange(n) / SR

    def kedua(a, k, kiri=1.0, kanan=1.0):
        _taruh(L, a, k * kiri)
        _taruh(Rk, a, k * kanan)

    # ---- dengung ruangan yang tenang
    dengung = _saring_rendah(rng.standard_normal(n), (400, 200)) * 0.25
    dengung += 0.004 * np.sin(2 * np.pi * 60 * t)
    L += dengung * 0.9
    Rk += dengung

    # ---- musik drama TV, pelan (akor lembut berganti tiap 4 detik), datang dari kanan (TV di bufet)
    akor = [(261.63, 329.63, 392.0), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66)]
    musik = np.zeros(n)
    panjang = int(4 * SR)
    for i, a in enumerate(range(0, n, panjang)):
        m = min(panjang, n - a)
        tt = np.arange(m) / SR
        blok = sum(np.sin(2 * np.pi * f * tt) * (0.9 + 0.1 * np.sin(2 * np.pi * 0.5 * tt)) for f in akor[i % 4])
        musik[a:a + m] += blok * _amplop(m, 0.6, 0.6)
    musik = _saring_rendah(musik, (6,)) * 0.006
    # setelah gol, sorak tetangga lebih ramai, TV tetap drama
    L += musik * 0.7
    Rk += musik

    # ---- detak jam: tiap detik (sama dengan jarum detik); lebih keras di close-up jam (shot 19)
    tk = np.arange(int(SR * 0.03)) / SR
    a19, b19 = S["19"]
    f = 1
    while f <= mod.FRAME_AKHIR:
        klik = (rng.standard_normal(len(tk)) * 0.5 + np.sin(2 * np.pi * 2400 * tk)) * np.exp(-tk * 260)
        kuat = 0.11 if a19 <= f <= b19 else 0.018
        kedua(_f2s(f, fps), klik * kuat, 1.0, 0.85)
        f += fps

    # ---- tepukan tangan Abah di meja kecil (shot 4, 5, 7b) — dari kiri
    def tepuk(fr, kuat):
        tp = np.arange(int(SR * 0.12)) / SR
        k = (_saring_rendah(rng.standard_normal(len(tp)), (6,)) * 1.5 + np.sin(2 * np.pi * 180 * tp)) * np.exp(-tp * 45)
        kedua(_f2s(fr, fps), k * kuat, 1.0, 0.6)

    f0 = S["4"][0]
    for k in range(3):
        tepuk(f0 + 22 + k * 12 + 6, 0.05)
    f0 = S["5"][0]
    tepuk(f0 + 6, 0.08)
    f0 = S["7b"][0]
    tepuk(f0 + 16, 0.035)

    # ---- tombol game Arga (klik kecil) sebelum dia bangkit
    for fr in range(1, S["10a"][0], 10):
        kl = rng.standard_normal(int(SR * 0.01)) * np.exp(-np.arange(int(SR * 0.01)) / SR * 600) * 0.012
        kedua(_f2s(fr + 5, fps), kl)

    # ---- Arga langsung duduk: gesekan karpet
    f0 = S["10a"][0]
    g = _desis(rng, 0.35, rendah=3, tinggi=10) * _amplop(int(SR * 0.35), 0.05, 0.2) * 0.09
    kedua(_f2s(f0 + 2, fps), g)

    # ---- semua membeku saat Bunda keluar: dua nada lucu turun
    f0 = S["16"][0]
    for frek, jeda in ((587.33, 0.0), (440.0, 0.22)):
        kedua(_f2s(f0 + 1, fps) + int(jeda * SR), _nada(frek, 0.6, 5.0) * 0.07)

    # ---- langkah Bunda dari dapur (sandal di lantai kayu)
    a = S["15a"][0] + 2
    b = S["15b"][0] + 12
    i = 0
    fr = a
    while fr < b:
        tp = np.arange(int(SR * 0.09)) / SR
        k = (_saring_rendah(rng.standard_normal(len(tp)), (4,)) + 0.6 * np.sin(2 * np.pi * 120 * tp)) * np.exp(-tp * 55)
        jarak = 0.6 + 0.4 * (fr - a) / max(1, b - a)
        kedua(_f2s(fr + 5, fps), k * 0.06 * jarak, 0.8 if i % 2 else 1.0, 1.0 if i % 2 else 0.8)
        fr += 10
        i += 1

    # ---- Abah berdiri dari sofa: derit busa sofa
    f0 = S["20a"][0]
    m = int(SR * 0.5)
    der = _desis(rng, 0.5, rendah=8) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * np.arange(m) / SR))
    kedua(_f2s(f0 + 8, fps), der * _amplop(m, 0.1, 0.25) * 0.08, 1.0, 0.7)

    # ---- bantal: wus saat diangkat, buk saat jatuh
    for fr in K.get("bantal", []):
        m = int(SR * 0.3)
        wus = _desis(rng, 0.3, rendah=2, tinggi=20) * _amplop(m, 0.12, 0.15) * 0.05
        kedua(_f2s(fr - 4, fps), wus)
    for fr in K.get("bantal_jatuh", []):
        tp = np.arange(int(SR * 0.25)) / SR
        buk = (np.sin(2 * np.pi * 85 * tp) + 0.6 * _saring_rendah(rng.standard_normal(len(tp)), (10,))) * np.exp(-tp * 22)
        kedua(_f2s(fr, fps), buk * 0.12)

    # ---- Nayla merangkak (gesekan lutut) dan klik senter HP
    a, b = S["22a"]
    for fr in range(a, b, 8):
        m = int(SR * 0.15)
        kedua(_f2s(fr, fps), _desis(rng, 0.15, rendah=3, tinggi=12) * _amplop(m, 0.04, 0.1) * 0.03)
    tp = np.arange(int(SR * 0.02)) / SR
    kedua(_f2s(a + 2, fps), rng.standard_normal(len(tp)) * np.exp(-tp * 400) * 0.06)

    # ---- laci ditarik: gesekan kayu lalu bunyi tok berhenti
    fr = K.get("laci")
    if fr:
        m = int(SR * 0.33)
        ges = _desis(rng, 0.33, rendah=5, tinggi=40) * (0.7 + 0.3 * np.sin(2 * np.pi * 31 * np.arange(m) / SR))
        kedua(_f2s(fr, fps), ges * _amplop(m, 0.05, 0.05) * 0.07, 1.0, 0.6)
        tp = np.arange(int(SR * 0.08)) / SR
        kedua(_f2s(fr + 8, fps), np.sin(2 * np.pi * 220 * tp) * np.exp(-tp * 60) * 0.06, 1.0, 0.6)
    # ---- pintu lemari: derit engsel naik turun
    fr = K.get("lemari")
    if fr:
        m = int(SR * 0.4)
        tt = np.arange(m) / SR
        frek = 700 + 250 * np.sin(2 * np.pi * 1.6 * tt)
        derit = np.sin(2 * np.pi * np.cumsum(frek) / SR) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 38 * tt)))
        kedua(_f2s(fr, fps), _saring_rendah(derit, (3,)) * _amplop(m, 0.05, 0.15) * 0.03, 1.0, 0.6)
    # ---- tas sekolah: tutup dibuka (desir kain dan klik gesper)
    fr = K.get("tas")
    if fr:
        tp = np.arange(int(SR * 0.03)) / SR
        kedua(_f2s(fr, fps), rng.standard_normal(len(tp)) * np.exp(-tp * 300) * 0.08)
        m = int(SR * 0.4)
        kedua(_f2s(fr + 2, fps), _desis(rng, 0.4, rendah=3, tinggi=14) * _amplop(m, 0.08, 0.2) * 0.05)
    # ---- keranjang cucian: kain diangkat dan dilempar
    fr = K.get("cucian")
    if fr:
        for d, kuat in ((0, 0.05), (26, 0.06)):
            m = int(SR * 0.45)
            kedua(_f2s(fr + d, fps), _desis(rng, 0.45, rendah=4, tinggi=10) * _amplop(m, 0.1, 0.25) * kuat, 0.6, 1.0)

    # ---- sorak tetangga "Gol!": dari kiri (jendela), naik lalu mereda
    fr = K.get("gol")
    if fr:
        m = int(SR * 3.2)
        tt = np.arange(m) / SR
        sorak = np.zeros(m)
        for _ in range(9):  # beberapa suara orang bersorak
            f_dasar = rng.uniform(180, 420)
            getar = 1 + 0.03 * np.sin(2 * np.pi * rng.uniform(5, 7) * tt)
            naik = np.cumsum(f_dasar * getar * (1 + 0.15 * np.exp(-tt * 1.5))) / SR
            sorak += np.sin(2 * np.pi * naik) * rng.uniform(0.4, 1.0)
        sorak = _saring_rendah(sorak, (5,)) * 0.25 + _saring_rendah(rng.standard_normal(m), (6,)) * 0.8
        sorak *= _amplop(m, 0.12, 1.8) * 0.15
        kedua(_f2s(fr, fps), sorak, 1.0, 0.55)
        # tepuk tangan tetangga sesudahnya
        for _ in range(60):
            d = rng.uniform(0.4, 2.8)
            tp = np.arange(int(SR * 0.02)) / SR
            kedua(_f2s(fr, fps) + int(d * SR), rng.standard_normal(len(tp)) * np.exp(-tp * 300) * 0.012 * np.exp(-d * 0.6), 1.0, 0.5)

    # ---- kulkas dibuka: klik karet pintu, hembus udara dingin, dengung freezer
    fr = K.get("kulkas_buka")
    if fr:
        tp = np.arange(int(SR * 0.12)) / SR
        pop = (np.sin(2 * np.pi * 140 * tp) + 0.5 * rng.standard_normal(len(tp))) * np.exp(-tp * 40) * 0.07
        kedua(_f2s(fr, fps), pop, 0.6, 1.0)
        m = int(SR * 1.2)
        kedua(_f2s(fr + 2, fps), _desis(rng, 1.2, rendah=2, tinggi=30) * _amplop(m, 0.15, 0.8) * 0.03, 0.6, 1.0)
        a = _f2s(fr, fps)
        b = _f2s(S["32c"][1], fps)
        tt = np.arange(b - a) / SR
        hum = (np.sin(2 * np.pi * 100 * tt) + 0.4 * np.sin(2 * np.pi * 200 * tt)) * _amplop(b - a, 0.3, 0.6) * 0.008
        L[a:b] += hum * 0.6
        Rk[a:b] += hum
    # ---- remot beku ditemukan: denting dingin halus (shot 32b) dan diangkat pelan (33a)
    for kode, d in (("32b", 4), ("33a", 14)):
        f0 = S[kode][0]
        for j, frek in enumerate((1318.5, 1760.0, 2093.0)):
            kedua(_f2s(f0 + d, fps) + int(j * 0.07 * SR), _nada(frek, 0.8, 6.0, (1.0, 0.2)) * 0.018)

    # ---- kilas balik: desir halus di awal dan akhir
    a, b = S["36b"]
    for fr in (a, b - 4):
        m = int(SR * 0.6)
        tt = np.arange(m) / SR
        des = _desis(rng, 0.6, rendah=2, tinggi=30) * np.sin(np.pi * tt / 0.6) * 0.03
        kedua(_f2s(fr - 4, fps), des)
    # es batu masuk gelas di kilas balik
    tp = np.arange(int(SR * 0.25)) / SR
    for d in (24, 30):
        kedua(_f2s(a + d, fps), _nada(2400, 0.25, 18, (1.0, 0.4)) * 0.03)

    # ---- akhir: semua menoleh pelan (nada naik tegang), lalu "bersambung" tiga nada
    f0 = S["37b"][0]
    m = int(SR * 1.8)
    tt = np.arange(m) / SR
    naik = np.sin(2 * np.pi * np.cumsum(220 + 120 * tt / 1.8) / SR) * _amplop(m, 1.2, 0.3) * 0.02
    kedua(_f2s(f0, fps), naik)
    f_akhir = S["38"][0]
    for j, frek in enumerate((392.0, 493.88, 587.33)):
        kedua(_f2s(f_akhir, fps) + int(j * 0.22 * SR), _nada(frek, 0.9, 3.5, (1.0, 0.3)) * 0.07)

    # ---- narasi: latar mengecil saat VO terdengar
    vo = _baca_vo(VO_BAWAAN)
    if vo is not None:
        m = min(len(vo), n)
        energi = _saring_rendah(np.abs(vo[:m, 0]) + np.abs(vo[:m, 1]), (2400, 2400))
        redam = np.ones(n)
        redam[:m] = 1.0 - 0.35 * np.clip(energi / (np.percentile(energi, 90) + 1e-9), 0, 1)
        L *= redam
        Rk *= redam
        L[:m] += vo[:m, 0]
        Rk[:m] += vo[:m, 1]

    st = np.stack([L, Rk], axis=1)
    puncak = np.max(np.abs(st))
    if puncak > 0.98:
        st *= 0.98 / puncak
    m = int(SR * 0.3)
    st[:m] *= np.linspace(0, 1, m)[:, None]
    st[-m:] *= np.linspace(1, 0, m)[:, None]
    data = (np.clip(st, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    return path
