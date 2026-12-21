"""Suara latar buatan sendiri (numpy) untuk "Surat di Saku Seragam" Bagian 2, sinkron dengan kejadian di adegan.py.

Ruang makan pagi: dengung ruangan, burung pagi di luar jendela, tirai berdesir pelan, detak jam (keras saat
close-up jam), kursi plastik diseret dan diduduki, tutup toples dibuka, kerupuk digigit,
tomat masuk kantong, kertas diremas, ketukan jari di meja, tepukan di saku, tepukan tangan di meja, kertas diletakkan,
ketukan di surat. Kilas balik 1998: dengung lampu neon, keramaian anak sekolah samar,
goresan pensil, kertas diremas dan dilempar, desir saat masuk dan keluar kilas balik, daun jambu berdesir dan burung
sore. Penutup: kantong jatuh, tomat menggelinding, telur pecah, lalu hening dan nada "Bersambung".
Tanpa bunyi derak api dan tanpa bunyi langkah kaki (permintaan Xb). Latar mengecil saat narasi terdengar. Hasil: WAV 48 kHz stereo.
"""
import subprocess
import wave
from pathlib import Path

import numpy as np

from . import waktu as W

SR = 48000
FPS = W.FPS


def _s(detik):
    return int(detik * SR)


def _fs(f):
    return (f - 1) / FPS


def _rata(x, k):
    return np.convolve(x, np.ones(k) / k, mode="same")


def _amplop(n, naik, turun):
    e = np.ones(n)
    a, b = min(n, int(naik * SR)), min(n, int(turun * SR))
    if a:
        e[:a] = np.linspace(0, 1, a)
    if b:
        e[-b:] *= np.linspace(1, 0, b)
    return e


class Campur:
    def __init__(self, detik):
        self.n = _s(detik)
        self.buf = np.zeros((self.n, 2))
        self.rng = np.random.default_rng(27)

    def taruh(self, detik, x, kuat=1.0, pan=0.0):
        a = _s(detik)
        if a >= self.n or a < 0:
            return
        m = min(len(x), self.n - a)
        ki, ka = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
        self.buf[a:a + m, 0] += x[:m] * kuat * ki * 1.41
        self.buf[a:a + m, 1] += x[:m] * kuat * ka * 1.41

    def bentang(self, d0, d1, x, kuat=1.0, pan=0.0, naik=0.3, turun=0.3):
        n = _s(d1 - d0)
        if n <= 0:
            return
        x = np.resize(x, n) * _amplop(n, naik, turun)
        self.taruh(d0, x, kuat, pan)

    # ---- bahan bunyi
    def desis(self, detik, gelap=3, buang_bas=None):
        x = self.rng.standard_normal(_s(detik))
        if buang_bas:
            x = x - _rata(x, buang_bas)
        return _rata(x, gelap)

    def ketuk(self, frek=180, lama=0.12, kasar=0.3):
        n = _s(lama)
        t = np.arange(n) / SR
        s = np.sin(2 * np.pi * frek * t * (1 - 0.3 * t / lama)) + kasar * self.rng.standard_normal(n) * np.exp(-t / 0.008)
        return s * np.exp(-t / (lama / 4))

    def gesek(self, lama=0.35, gelap=6):
        n = _s(lama)
        x = self.desis(lama, gelap, 40)
        return x * np.sin(np.linspace(0, np.pi, n)) ** 1.5

    def remas(self, lama=0.5):
        """Kertas diremas: letupan kecil kering berderet."""
        n = _s(lama)
        x = np.zeros(n)
        for _ in range(int(lama * 70)):
            i = self.rng.integers(0, n - 400)
            k = self.rng.standard_normal(300) * np.exp(-np.arange(300) / 40)
            x[i:i + 300] += k * self.rng.uniform(0.3, 1.0)
        return x - _rata(x, 20)

    def kriuk(self):
        """Kerupuk digigit: retakan renyah singkat."""
        x = self.remas(0.22) * 1.6
        return x * _amplop(len(x), 0.002, 0.08)

    def cuit(self, f0=3400):
        bagian = []
        for _ in range(self.rng.integers(2, 5)):
            n = _s(self.rng.uniform(0.05, 0.09))
            t = np.arange(n) / SR
            f = f0 * self.rng.uniform(0.85, 1.2) + 900 * np.sin(np.pi * t / t[-1]) * self.rng.choice((1, -1))
            bagian.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 2)
            bagian.append(np.zeros(_s(self.rng.uniform(0.03, 0.07))))
        return np.concatenate(bagian)

    def detak(self, keras=1.0):
        a = self.ketuk(2400, 0.04, 0.8) * 0.5 * keras
        a[:len(self.ketuk(900, 0.04, 0.2))] += self.ketuk(900, 0.04, 0.2) * 0.3 * keras
        return a

    def dentum(self, frek=70, lama=0.35):
        n = _s(lama)
        t = np.arange(n) / SR
        return np.sin(2 * np.pi * frek * t * (1 - 0.4 * t / lama)) * np.exp(-t / (lama / 5)) + 0.2 * self.desis(lama, 8) * np.exp(-t / 0.03)

    def pecah(self):
        """Telur pecah: retak cangkang tipis lalu cipratan basah."""
        retak = self.remas(0.08) * 1.4
        n = _s(0.35)
        t = np.arange(n) / SR
        basah = self.desis(0.35, 3, 30) * np.exp(-t / 0.07) * 0.6
        out = np.zeros(n + len(retak))
        out[:len(retak)] += retak
        out[_s(0.03):_s(0.03) + n] += basah
        return out

    def gelinding(self, lama=1.2):
        n = _s(lama)
        t = np.arange(n) / SR
        x = self.desis(lama, 12) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t * (1 - 0.5 * t / lama)))
        return x * np.exp(-t / (lama / 2.2))

    def desir_kilas(self, naik=True, lama=0.9):
        """Desir lembut pindah ke masa lalu: derau menyapu naik (atau turun) dan nada kaca tipis."""
        n = _s(lama)
        t = np.arange(n) / SR
        x = self.desis(lama, 4, 60)
        f = np.linspace(600, 2400, n) if naik else np.linspace(2400, 600, n)
        nada = 0.25 * np.sin(2 * np.pi * np.cumsum(f) / SR)
        return (x + nada) * np.sin(np.pi * t / lama) ** 2

    def gumam_anak(self, detik):
        """Keramaian anak sekolah di kejauhan: suara bergumam yang dibentuk dari derau berpita bicara."""
        x = self.desis(detik, 6, 80)
        n = len(x)
        t = np.arange(n) / SR
        mod = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * 1.3 * t + 1.0))
        return x * mod

    def nada(self, frek, lama, luruh):
        t = np.arange(_s(lama)) / SR
        return sum(a * np.sin(2 * np.pi * frek * h * t) for h, a in ((1, 1.0), (2, 0.3), (3, 0.12))) * np.exp(-t / luruh)


def vo(path, durasi):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    return x[:_s(durasi)]


def buat(path_keluar, vo_path=None):
    S, F = W.S, W.F
    durasi = (W.AKHIR_VIDEO - 1) / FPS + 0.2
    c = Campur(durasi)
    rng = c.rng
    kb = [(S[k][0], S[k][1]) for k in W.KILAS_BALIK]
    rm = []   # rentang ruang makan (bukan kilas balik/khayalan)
    batas = sorted(kb + [S["16b"]])
    a = 1
    for f0, f1 in batas:
        if f0 > a:
            rm.append((a, f0 - 1))
        a = f1 + 1
    rm.append((a, W.PUDAR1))

    # ---------- ruang makan: dengung, burung pagi, tirai
    for f0, f1 in rm:
        d0, d1 = _fs(f0), _fs(f1 + 1)
        c.bentang(d0, d1, c.desis(d1 - d0 + 0.1, 40), 0.05, naik=0.05, turun=0.05)
        c.bentang(d0, d1, c.desis(d1 - d0 + 0.1, 2, 200) * 0.4, 0.012, pan=-0.5, naik=0.05, turun=0.05)   # tirai berdesir
        t = d0 + 0.3
        while t < d1 - 0.3:
            c.taruh(t, c.cuit(), 0.025, pan=-0.6)
            t += rng.uniform(1.4, 3.2)
    # ---------- detak jam: tiap detik dari awal; keras di close-up jam
    for d in np.arange(0.0, _fs(S["2a"][0]) + 0.01, 1.0):
        keras = 1.0 if S["1b"][0] <= F(d) <= S["1b"][1] else 0.35
        c.taruh(d + 0.02, c.detak(keras), 0.18, pan=0.3)
    for d in np.arange(_fs(S["26a"][0]), _fs(S["26b"][0]), 1.0):
        c.taruh(d, c.detak(0.5), 0.12, pan=0.3)
    # ---------- kursi diseret dan diduduki
    for d, pan in ((6.7, 0.4), (7.1, -0.3), (7.45, 0.1)):
        c.taruh(d, c.gesek(0.35, 4), 0.25, pan=pan)
        c.taruh(d + 0.4, c.ketuk(140, 0.12, 0.3), 0.18, pan=pan)
    # ---------- toples dibuka, kerupuk digigit
    f_tutup = S["2b"][0] - 1 + 8
    c.taruh(_fs(f_tutup), c.ketuk(900, 0.06, 0.6), 0.2, pan=0.4)
    c.taruh(_fs(f_tutup) + 0.03, c.gesek(0.12, 2), 0.15, pan=0.4)
    c.taruh(_fs(f_tutup + 16), c.ketuk(700, 0.05, 0.5), 0.15, pan=0.4)
    c.taruh(_fs(f_tutup + 21 + 2 + 14), c.kriuk(), 0.45, pan=0.3)
    c.taruh(_fs(F(102.9)), c.kriuk(), 0.25, pan=0.2)
    # ---------- kantong ditaruh di meja
    c.taruh(6.6, c.gesek(0.4, 3), 0.25, pan=0.0)
    c.taruh(6.85, c.ketuk(120, 0.15, 0.4), 0.2)
    # ---------- 4b: surat teremas
    c.taruh(_fs(F(16.2)), c.remas(1.2), 0.35, pan=-0.2)
    # ---------- 6: tomat diambil dan masuk kantong
    c.taruh(23.25, c.ketuk(300, 0.05, 0.2), 0.12, pan=0.2)
    c.taruh(25.45, c.gesek(0.5, 3), 0.25)
    c.taruh(25.6, c.ketuk(150, 0.08, 0.3), 0.12)
    # ---------- 8b: telunjuk mengetuk meja dua kali
    for k in range(2):
        c.taruh(_fs(F(30.6) + 8) + k * 9 / FPS, c.ketuk(260, 0.07, 0.4), 0.35)
    # ---------- kilas balik: desir masuk dan keluar, dengung neon, gumam anak
    for nama_awal, nama_akhir in (("9a", "13b"), ("15a", "15b"), ("23a", "23b"), ("25b", "25b")):
        d0, d1 = _fs(S[nama_awal][0]), _fs(S[nama_akhir][1] + 1)
        c.taruh(d0 - 0.45, c.desir_kilas(True), 0.22)
        c.taruh(d1 - 0.45, c.desir_kilas(False), 0.16)
    for k in ("9a", "9b", "10a", "10b", "11a", "11b", "12a", "12b", "13a", "13b", "15a", "15b"):
        d0, d1 = _fs(S[k][0]), _fs(S[k][1] + 1)
        t = np.arange(_s(d1 - d0)) / SR
        neon = (np.sin(2 * np.pi * 100 * t) + 0.4 * np.sin(2 * np.pi * 200 * t)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t))
        c.bentang(d0, d1, neon, 0.018, naik=0.02, turun=0.02)
        if k in ("9a", "9b", "10a", "12b", "13b", "15a"):
            c.bentang(d0, d1, c.gumam_anak(d1 - d0 + 0.1), 0.05, pan=0.2, naik=0.05, turun=0.05)
    # 10b: pensil berhenti, kertas diremas dan dilempar
    f0 = S["10b"][0]
    c.bentang(_fs(f0), _fs(f0 + 16), c.desis(1.0, 2, 30), 0.06)
    c.taruh(_fs(f0 + 24), c.remas(0.4), 0.45)
    c.taruh(_fs(f0 + 44), c.gesek(0.2, 2), 0.15)
    c.taruh(_fs(S["10b"][1]) - 0.05, c.ketuk(400, 0.06, 0.5), 0.12, pan=0.6)
    # 11: dua pensil menulis
    d0, d1 = _fs(S["11a"][0]), _fs(S["11b"][1] + 1)
    t = np.arange(_s(d1 - d0)) / SR
    gores = c.desis(d1 - d0 + 0.1, 2, 25)[:len(t)] * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 5.5 * t)))
    c.bentang(d0, d1, gores, 0.08, naik=0.05, turun=0.1)
    # 12a: kertas dilipat; 13a: surat ditukar cepat
    c.taruh(_fs(S["12a"][0] + 14), c.gesek(0.3, 2), 0.2)
    c.taruh(_fs(S["13a"][0] + 18), c.gesek(0.18, 2), 0.2, pan=-0.3)
    c.taruh(_fs(S["13a"][0] + 22), c.gesek(0.18, 2), 0.2, pan=0.3)
    # 13b: jabat tangan
    c.taruh(_fs(S["13b"][0] + 14), c.ketuk(200, 0.08, 0.5), 0.2)
    # 15b: surat masuk saku, tutup saku ditekan
    c.taruh(_fs(S["15b"][0] + 18), c.gesek(0.35, 3), 0.2)
    c.taruh(_fs(S["15b"][0] + 46), c.ketuk(220, 0.06, 0.4), 0.15)
    # ---------- 14a: tepuk dahi
    c.taruh(_fs(F(53.3) + 6), c.ketuk(320, 0.07, 0.6), 0.35, pan=0.3)
    # 15c: tepukan pelan di saku seragam
    for k in range(2):
        c.taruh(_fs(F(61.5) + 8) + k * 11 / FPS, c.ketuk(200, 0.08, 0.5), 0.25, pan=-0.2)
    # 16b: khayalan, nada lembut dan gumam teman
    d0, d1 = _fs(S["16b"][0]), _fs(S["16b"][1] + 1)
    for i, fr in enumerate((523, 659, 784)):
        c.taruh(d0 + 0.15 * i, c.nada(fr, 1.6, 0.5), 0.05)
    c.bentang(d0, d1, c.gumam_anak(d1 - d0 + 0.1), 0.04, naik=0.1, turun=0.1)
    # 17c: Nayla menepuk meja tiga kali sambil tertawa
    for k in range(3):
        c.taruh(_fs(F(70.4) + 6) + k * 8 / FPS, c.ketuk(170, 0.1, 0.4), 0.35, pan=0.3)
    # 18: tawa berhenti, hening sesaat (latar diturunkan lewat bebek VO)
    # 21a: surat diletakkan pelan di meja
    c.taruh(_fs(F(81.2) + 30), c.gesek(0.25, 3), 0.18)
    # 22b: ketukan telunjuk di surat
    for k in range(2):
        c.taruh(_fs(F(85.6) + 8) + k * 12 / FPS, c.ketuk(300, 0.05, 0.3), 0.3)
    # 23 dan 25b: halaman sore, daun berdesir, burung sore
    for k in ("23a", "23b", "25b"):
        d0, d1 = _fs(S[k][0]), _fs(S[k][1] + 1)
        c.bentang(d0, d1, c.desis(d1 - d0 + 0.1, 3, 120), 0.03, naik=0.1, turun=0.1)
        t = d0 + 0.2
        while t < d1 - 0.2:
            c.taruh(t, c.cuit(2600), 0.03, pan=0.5)
            t += rng.uniform(0.8, 1.6)
    # 24b: Abah menepuk meja, toples bergetar
    c.taruh(_fs(F(91.9) + 6), c.ketuk(150, 0.14, 0.5), 0.5)
    c.taruh(_fs(F(91.9) + 7), c.ketuk(1200, 0.08, 0.3), 0.1, pan=0.4)
    # 25a: geleng (gesek kerudung tipis)
    c.taruh(_fs(F(93.6)), c.gesek(0.6, 3), 0.06)
    # 26b-27: kantong jatuh, tomat menggelinding, telur pecah, lalu hening
    f_jatuh = F(99.82) + 8 + 12
    c.taruh(_fs(F(99.82)), c.gesek(0.3, 3), 0.2)
    c.taruh(_fs(f_jatuh), c.dentum(80, 0.4), 0.6)
    c.taruh(_fs(f_jatuh) + 0.01, c.gesek(0.25, 2), 0.3)
    c.taruh(_fs(f_jatuh + 2), c.pecah(), 0.55, pan=-0.1)
    c.taruh(_fs(f_jatuh + 6), c.pecah(), 0.4, pan=0.15)
    for i in range(3):
        c.taruh(_fs(f_jatuh) + 0.05 + i * 0.07, c.gelinding(1.3), 0.12, pan=0.3 + 0.1 * i)
    # Bersambung: tiga nada pelan di layar hitam
    d_b = _fs(W.PUDAR1) + 0.2
    for i, fr in enumerate((392, 330, 262)):
        c.taruh(d_b + 0.35 * i, c.nada(fr, 1.8, 0.6), 0.12)

    # ---------- bebek: latar mengecil saat VO terdengar
    lat = c.buf
    if vo_path and Path(vo_path).exists():
        v = vo(vo_path, durasi)
        env = np.abs(v)
        env = _rata(env, int(0.08 * SR))
        g = 1.0 - 0.45 * np.clip(env / (np.percentile(env, 95) + 1e-9), 0, 1)
        g = np.concatenate([g, np.ones(len(lat) - len(g))]) if len(g) < len(lat) else g[:len(lat)]
        lat = lat * g[:, None]
        vv = np.zeros(len(lat))
        vv[:len(v)] = v[:len(lat)]
        lat = lat + np.stack([vv, vv], axis=1) * 0.95
    # pudar di akhir (latar dan VO) mengikuti layar hitam
    a = _s(_fs(W.PUDAR0))
    b = _s(_fs(W.PUDAR1))
    if b > a:
        lat[a:b] *= np.linspace(1, 0.35, b - a)[:, None]
        lat[b:] *= 0.35
    puncak = np.abs(lat).max()
    if puncak > 0.97:
        lat *= 0.97 / puncak
    data = (np.clip(lat, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path_keluar), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    return path_keluar


if __name__ == "__main__":
    import sys
    buat(sys.argv[1] if len(sys.argv) > 1 else "suara.wav", Path(__file__).resolve().parent / "vo.mp3")
