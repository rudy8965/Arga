"""Suara latar buatan sendiri (numpy) untuk "Game Buatan Abah" bagian 1, sinkron dengan shot di waktu.py.

Ruang tamu malam (2-7): dengung lampu, jangkrik jauh, laci ditarik (2), klik kaset masuk dan TV menyala dengan nada
"pemain ditemukan" (5), engsel pintu dapur (6), desis cahaya naik dan tarikan angin pelan saat tersedot (7).
Dunia game (1, 8-22): musik game 8-bit pelan buatan sendiri, bunyi muncul (8), tiga denting hati (10), dentum papan
(11, 13), gemuruh lava naik (14) lalu blup gelembung lava pelan sampai akhir, bip cepat (15), pegas lompat dan
mendarat (16), hati pecah dan bunyi muncul kembali di bendera (18), dengung pintu keluar bercahaya (20),
nada misteri (21) dan dentum kejutan (22). Akhir: satu lonceng.
Tanpa bunyi langkah kaki dan tanpa derak api (permintaan Xb). Latar mengecil otomatis saat VO terdengar.
Hasil: WAV 48 kHz stereo (VO di tengah).
"""
import subprocess
import wave
from pathlib import Path

import numpy as np

from . import waktu as W

SR = 48000


def _s(d):
    return int(max(0.0, d) * SR)


def _rata(x, k):
    return np.convolve(x, np.ones(k) / k, mode="same")


def _amplop(n, naik, turun):
    e = np.ones(n)
    a, b = min(n, _s(naik)), min(n, _s(turun))
    if a:
        e[:a] = np.linspace(0, 1, a)
    if b:
        e[-b:] *= np.linspace(1, 0, b)
    return e


class Mix:
    def __init__(self, detik, benih=21):
        self.n = _s(detik)
        self.buf = np.zeros((self.n, 2))
        self.rng = np.random.default_rng(benih)

    def taruh(self, d, x, kuat=1.0, pan=0.0):
        a = _s(d)
        if a >= self.n or len(x) == 0:
            return
        m = min(len(x), self.n - a)
        self.buf[a:a + m, 0] += x[:m] * kuat * np.sqrt(0.5 * (1 - pan)) * 1.41
        self.buf[a:a + m, 1] += x[:m] * kuat * np.sqrt(0.5 * (1 + pan)) * 1.41

    def bentang(self, d0, d1, x, kuat=1.0, pan=0.0, naik=0.08, turun=0.08):
        n = _s(d1 - d0)
        if n > 0:
            self.taruh(d0, np.resize(x, n) * _amplop(n, naik, turun), kuat, pan)

    def derau(self, d, halus=3, buang_bas=None):
        x = self.rng.standard_normal(_s(d) + 8)
        if buang_bas:
            x = x - _rata(x, buang_bas)
        return _rata(x, halus)

    def ketuk(self, frek=300, lama=0.1, kasar=0.4):
        n = _s(lama)
        t = np.arange(n) / SR
        return (np.sin(2 * np.pi * frek * t) + kasar * self.rng.standard_normal(n) * np.exp(-t / 0.006)) * np.exp(-t / (lama / 4))

    def gesek(self, d=0.35, halus=6):
        n = _s(d)
        return self.derau(d, halus, 40)[:n] * np.sin(np.linspace(0, np.pi, n)) ** 1.5

    def engsel(self):
        n = _s(0.45)
        t = np.arange(n) / SR
        f = 650 + 280 * np.sin(np.pi * t / t[-1])
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 33 * t)) * np.sin(np.pi * t / t[-1]) * 0.35

    def nada(self, frek, lama, luruh=None):
        t = np.arange(_s(lama)) / SR
        return sum(a * np.sin(2 * np.pi * frek * h * t) for h, a in ((1, 1.0), (2, 0.35), (3, 0.12))) * np.exp(-t / (luruh or lama / 3))

    def kotak8(self, frek, lama, luruh=0.12):
        """Nada gelombang kotak lembut ala game lama."""
        t = np.arange(_s(lama)) / SR
        x = np.sign(np.sin(2 * np.pi * frek * t)) * 0.5 + 0.5 * np.sin(2 * np.pi * frek * t)
        return _rata(x, 6) * np.exp(-t / luruh) * _amplop(len(t), 0.004, 0.02)

    def sapu(self, f0, f1, lama, bentuk="sin"):
        t = np.arange(_s(lama)) / SR
        f = f0 * (f1 / f0) ** (t / lama)
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sin(ph) if bentuk == "sin" else np.sign(np.sin(ph)) * 0.6
        return _rata(x, 4) * _amplop(len(t), 0.01, lama * 0.3)

    def dentum(self, frek=60, lama=0.6):
        t = np.arange(_s(lama)) / SR
        return np.sin(2 * np.pi * frek * t * (1 - 0.3 * t / lama)) * np.exp(-t / (lama / 4))

    def blup(self):
        """Gelembung lava pecah pelan: nada rendah turun cepat."""
        lama = self.rng.uniform(0.12, 0.22)
        return self.sapu(self.rng.uniform(260, 380), self.rng.uniform(90, 140), lama) * np.exp(-np.linspace(0, 3, _s(lama)))


def _baca_vo(path, n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    out = np.zeros(n)
    out[:min(n, len(x))] = x[:n]
    return out


def _musik_game(m, d0, d1, kuat):
    """Lagu game pendek buatan sendiri: bas dan melodi kotak, diulang."""
    ketuk = 0.2
    melodi = [523, 659, 784, 659, 587, 698, 880, 698, 523, 659, 784, 1047, 988, 784, 659, 587]
    bas = [131, 131, 175, 175, 147, 147, 196, 196]
    tt, i = d0, 0
    while tt < d1 - 0.05:
        m.taruh(tt, m.kotak8(melodi[i % len(melodi)], 0.18, 0.08), kuat, pan=0.25)
        if i % 2 == 0:
            m.taruh(tt, m.kotak8(bas[(i // 2) % len(bas)], 0.36, 0.2), kuat * 0.8, pan=-0.2)
        tt += ketuk
        i += 1


def buat(path_keluar, vo_path, detik_total):
    S = W.S
    m = Mix(detik_total + 0.2)
    rng = m.rng
    d = lambda k: W.detik(S[k][0])          # noqa: E731
    e = lambda k: W.detik(S[k][1] + 1)      # noqa: E731
    # ---------- ruang tamu malam 2-7: dengung lampu dan jangkrik jauh
    for k in ("2", "3", "4", "5", "6", "7"):
        t = np.arange(_s(e(k) - d(k))) / SR
        m.bentang(d(k), e(k), np.sin(2 * np.pi * 100 * t) + 0.4 * np.sin(2 * np.pi * 200 * t), 0.006)
        tt = d(k) + rng.uniform(0, 0.4)
        while tt < e(k):
            m.taruh(tt, m.ketuk(4400, 0.03, 0.0) * 0.4, 0.014, pan=rng.uniform(-0.8, 0.8))
            tt += rng.uniform(0.35, 0.8)
    m.taruh(d("2") + 0.3, m.gesek(0.6, 8), 0.12, pan=-0.2)                 # laci ditarik
    m.taruh(d("2") + 0.4, m.ketuk(180, 0.12, 0.6), 0.1)
    tv_on = W.mulai_vo("5") + 1.6
    m.taruh(tv_on - 0.5, m.ketuk(2200, 0.05, 1.0), 0.2)                     # klik kaset masuk
    m.taruh(tv_on - 0.42, m.ketuk(900, 0.06, 0.6), 0.12)
    m.bentang(tv_on, e("5"), m.derau(e("5") - tv_on + 0.1, 3, 20), 0.012, naik=0.3)   # desis layar
    for i, f in enumerate((523, 659, 784, 1047)):                              # nada pemain ditemukan
        m.taruh(tv_on + 0.15 + i * 0.11, m.kotak8(f, 0.2, 0.1), 0.07, pan=0.3)
    m.taruh(d("6") + 0.2, m.engsel(), 0.16, pan=0.5)                         # pintu dapur
    # tersedot: desis naik dan angin
    m.bentang(d("7"), e("7"), m.derau(e("7") - d("7") + 0.1, 4, 30), 0.0, naik=0.5)
    n7 = _s(e("7") - d("7"))
    naik = np.linspace(0, 1, n7) ** 2
    m.taruh(d("7"), m.derau(e("7") - d("7"), 3, 25)[:n7] * naik, 0.12)
    m.taruh(d("7") + 0.8, m.sapu(200, 1400, e("7") - d("7") - 0.8), 0.06)
    # ---------- dunia game: musik pelan
    _musik_game(m, d("1"), e("1"), 0.025)
    _musik_game(m, d("8") + 0.6, e("22"), 0.022)
    m.taruh(d("8") + 0.05, m.sapu(1800, 300, 0.4), 0.12)                    # mendarat di dunia game
    m.taruh(d("8") + 0.1, m.dentum(70, 0.5), 0.25)
    va = W.mulai_vo("10")
    for i, f in enumerate((988, 1175, 1568)):                                 # tiga hati muncul
        m.taruh(va + 1.85 + i * 0.18, m.nada(f, 0.5, 0.15), 0.08, pan=-0.4 + i * 0.4)
    for k in ("11", "13"):
        m.taruh(d(k) + 0.1, m.dentum(48, 1.2), 0.35)
        m.bentang(d(k), e(k), m.nada(110, e(k) - d(k), 3.0), 0.03, naik=0.4)
    # lava: gemuruh naik di 14, lalu gelembung pelan
    m.taruh(d("14") + 0.1, m.derau(1.6, 60)[:_s(1.6)] * np.linspace(0, 1, _s(1.6)) ** 1.5, 0.5)
    m.taruh(d("14") + 0.2, m.dentum(40, 1.6), 0.3)
    for k in ["1"] + [str(i) for i in range(14, 23)]:
        m.bentang(d(k), e(k), m.derau(e(k) - d(k) + 0.1, 80), 0.08, naik=0.3)
        tt = d(k) + rng.uniform(0.2, 0.6)
        while tt < e(k):
            m.taruh(tt, m.blup(), 0.05, pan=rng.uniform(-0.7, 0.7))
            tt += rng.uniform(0.4, 1.0)
    for i in range(4):                                                         # bip cepat 15
        m.taruh(d("15") + 0.1 + i * 0.16, m.kotak8(1320, 0.1, 0.05), 0.05)
    lompat = W.detik(S["16"][0] + 25)
    m.taruh(lompat, m.sapu(220, 880, 0.35), 0.12)                             # pegas lompat
    m.taruh(W.detik(S["16"][0] + 70), m.ketuk(140, 0.18, 0.5), 0.25)          # mendarat di rak
    m.taruh(d("17") + 1.0, m.sapu(300, 900, 0.25, "kotak"), 0.04)
    pecah = W.detik(S["18"][0] + 10)
    m.taruh(pecah, m.sapu(900, 120, 0.45, "kotak"), 0.1)                     # hati pecah
    m.taruh(pecah, m.derau(0.2, 2)[:_s(0.2)] * np.exp(-np.linspace(0, 5, _s(0.2))), 0.08)
    muncul = W.detik(S["18"][0] + 20)
    for i, f in enumerate((784, 988, 1175, 1568)):                            # muncul lagi di bendera
        m.taruh(muncul + i * 0.07, m.nada(f, 0.35, 0.1), 0.06, pan=0.2)
    m.bentang(d("20"), e("20"), m.nada(660, e("20") - d("20"), 9.0) + 0.6 * m.nada(990, e("20") - d("20"), 9.0), 0.02, naik=0.6)
    m.bentang(d("21"), e("21"), m.nada(220, e("21") - d("21"), 6.0), 0.04, naik=0.6)
    m.taruh(d("21") + 0.3, m.nada(587, 2.0, 0.9), 0.05)
    m.taruh(W.mulai_vo("22") + 0.25, m.dentum(52, 1.4), 0.4)                  # kejutan
    m.taruh(W.mulai_vo("22") + 0.25, m.nada(147, 2.4, 1.2), 0.07)
    m.taruh(d("akhir") + 0.4, m.nada(784, 2.6, 0.8), 0.07)
    m.taruh(d("akhir") + 0.4, m.nada(1175, 2.6, 0.8), 0.035)
    # ---------- latar mengecil saat VO, lalu VO di tengah
    vo = _baca_vo(vo_path, m.n)
    amplop = _rata(np.abs(vo), _s(0.25))
    amplop = np.clip(amplop / max(1e-6, np.percentile(amplop, 98)), 0, 1)
    latar = m.buf * (1.0 - 0.55 * amplop)[:, None]
    akhir = latar + np.stack([vo, vo], axis=1) * 0.9
    puncak = max(1e-6, float(np.abs(akhir).max()))
    akhir = akhir * min(1.0, 0.95 / puncak)
    path_keluar = Path(path_keluar)
    with wave.open(str(path_keluar), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((akhir * 32767).astype(np.int16).tobytes())
    return path_keluar
