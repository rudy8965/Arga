"""Suara latar buatan sendiri (numpy) untuk "Lomba Masak" bagian 1, sinkron dengan shot di waktu.py.

Pos ronda pagi: kicau burung, udara pagi, ketukan bidak catur, bel sepeda di awal, ayam berkokok jauh.
Kilas balik dapur malam (3): desis panci gosong dan alarm asap pendek. 4: tepukan bahu. 6: engsel kotak surat dan
map plastik. 7: gemerincing koin. 8: ulekan diketuk. 9: hening lucu dengan satu jangkrik. Teras (10-13): kipas angin,
"tring" kamera HP Kak Nayla, semprotan air selang Abah. Dapur (14-16): klik kenop kompor tiga kali, desis gas halus
saat api menyala (tanpa bunyi derak api), denting sendok di panci. 17-18: kertas diserahkan. 19-21: nada tegang
pelan naik, halaman buku dibalik, kotak musik kenangan. 22: musik berhenti dan satu dentum. 23: angin pelan dan
bendera kertas. Akhir: satu lonceng. Musik latar petikan ringan yang pelan di bagian santai.
Tanpa bunyi langkah kaki dan tanpa derak api (permintaan Xb). Latar mengecil otomatis saat VO terdengar.
Hasil: WAV 48 kHz stereo (VO di tengah).
"""
import subprocess
import wave
from pathlib import Path

import numpy as np

from . import waktu as W

SR = 48000
FPS = W.FPS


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
    def __init__(self, detik, benih=7):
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

    # ---------------------------------------------------------- bahan bunyi
    def derau(self, d, halus=3, buang_bas=None):
        x = self.rng.standard_normal(_s(d) + 8)
        if buang_bas:
            x = x - _rata(x, buang_bas)
        return _rata(x, halus)

    def ketuk(self, frek=300, lama=0.1, kasar=0.4):
        n = _s(lama)
        t = np.arange(n) / SR
        return (np.sin(2 * np.pi * frek * t) + kasar * self.rng.standard_normal(n) * np.exp(-t / 0.006)) * np.exp(-t / (lama / 4))

    def kicau(self):
        out = []
        f0 = self.rng.uniform(2800, 4200)
        for _ in range(self.rng.integers(2, 6)):
            n = _s(self.rng.uniform(0.04, 0.1))
            t = np.arange(n) / SR
            f = f0 * self.rng.uniform(0.85, 1.15) + 800 * np.sin(np.pi * t / t[-1]) * self.rng.choice((1, -1))
            out += [np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 2, np.zeros(_s(self.rng.uniform(0.02, 0.08)))]
        return np.concatenate(out)

    def bel_sepeda(self):
        t = np.arange(_s(0.5)) / SR
        x = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((2350, 1.0), (3110, 0.5), (4700, 0.2))) * np.exp(-t / 0.12)
        return np.concatenate([x[:_s(0.16)], x])

    def kokok_jauh(self):
        out = []
        for fr, lama in ((640, 0.1), (780, 0.12), (900, 0.14), (830, 0.5)):
            n = _s(lama)
            t = np.arange(n) / SR
            ph = 2 * np.pi * np.cumsum(fr * (1 + 0.05 * np.sin(2 * np.pi * 30 * t))) / SR
            out += [(np.sin(ph) + 0.4 * np.sin(2 * ph)) * np.abs(np.sin(np.pi * t / t[-1])) ** 0.6, np.zeros(_s(0.02))]
        return _rata(np.concatenate(out), 6) * 0.5

    def bidak(self):
        return self.ketuk(1500, 0.04, 0.9) * 0.6

    def alarm(self):
        t = np.arange(_s(0.12)) / SR
        b = np.sign(np.sin(2 * np.pi * 3100 * t)) * 0.3 * _amplop(len(t), 0.003, 0.01)
        return np.concatenate([b, np.zeros(_s(0.08)), b])

    def koin(self, d=0.7):
        n = _s(d)
        x = np.zeros(n)
        for _ in range(26):
            i = self.rng.integers(0, max(1, n - 4000))
            t = np.arange(4000) / SR
            f = self.rng.uniform(3500, 6200)
            x[i:i + 4000] += np.sin(2 * np.pi * f * t) * np.exp(-t / 0.03) * self.rng.uniform(0.2, 1.0)
        return x

    def engsel(self):
        n = _s(0.35)
        t = np.arange(n) / SR
        f = 700 + 300 * np.sin(np.pi * t / t[-1])
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 37 * t)) * np.sin(np.pi * t / t[-1]) * 0.35

    def gesek(self, d=0.35, halus=6):
        n = _s(d)
        return self.derau(d, halus, 40)[:n] * np.sin(np.linspace(0, np.pi, n)) ** 1.5

    def tring(self):
        t = np.arange(_s(0.3)) / SR
        return (np.sin(2 * np.pi * 1760 * t) + 0.4 * np.sin(2 * np.pi * 2640 * t)) * np.exp(-t / 0.08)

    def semprot(self, d):
        return self.derau(d, 2, 12)

    def kipas(self, d):
        n = _s(d)
        t = np.arange(n) / SR
        return self.derau(d, 20)[:n] * (0.8 + 0.2 * np.sin(2 * np.pi * 7 * t)) + 0.2 * np.sin(2 * np.pi * 95 * t)

    def klik_kenop(self):
        return self.ketuk(2600, 0.03, 1.0) * 0.7 + np.resize(self.ketuk(900, 0.03, 0.5), _s(0.03)) * 0.3

    def desis_gas(self, d):
        return self.derau(d, 2, 30) * 0.6

    def denting(self):
        t = np.arange(_s(0.25)) / SR
        f = self.rng.uniform(2400, 3200)
        return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.7 * t)) * np.exp(-t / 0.05)

    def nada(self, frek, lama, luruh=None):
        t = np.arange(_s(lama)) / SR
        return sum(a * np.sin(2 * np.pi * frek * h * t) for h, a in ((1, 1.0), (2, 0.35), (3, 0.12))) * np.exp(-t / (luruh or lama / 3))

    def petik(self, frek, lama=0.5):
        """Petikan senar sederhana (Karplus-Strong) untuk musik latar."""
        n = _s(lama)
        p = max(2, int(SR / frek))
        buf = self.rng.uniform(-1, 1, p)
        out = np.zeros(n)
        for i in range(n):
            out[i] = buf[i % p]
            buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
        return out * _amplop(n, 0.002, 0.1)

    def dentum(self, frek=60, lama=0.6):
        t = np.arange(_s(lama)) / SR
        return np.sin(2 * np.pi * frek * t * (1 - 0.3 * t / lama)) * np.exp(-t / (lama / 4))


def _baca_vo(path, n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    out = np.zeros(n)
    out[:min(n, len(x))] = x[:n]
    return out


def buat(path_keluar, vo_path, detik_total):
    S = W.S
    m = Mix(detik_total + 0.2)
    rng = m.rng
    d = lambda k: W.detik(S[k][0])          # noqa: E731
    e = lambda k: W.detik(S[k][1] + 1)      # noqa: E731
    pos = ["1", "2", "4", "5", "6", "7", "8", "9", "17", "18", "19", "20", "22", "23"]
    # ---------- pos ronda pagi: udara, kicau, bidak catur
    for k in pos:
        a, b = d(k), e(k)
        m.bentang(a, b, m.derau(b - a + 0.1, 30, 300), 0.035)
        tt = a + rng.uniform(0.1, 0.5)
        while tt < b - 0.3:
            m.taruh(tt, m.kicau(), 0.035, pan=rng.uniform(-0.8, 0.8))
            tt += rng.uniform(0.6, 1.5)
        tt = a + rng.uniform(0.5, 1.5)
        while tt < b - 0.2:
            m.taruh(tt, m.bidak(), 0.05, pan=-0.6)
            tt += rng.uniform(2.0, 4.0)
    m.taruh(d("1") + 1.2, m.bel_sepeda(), 0.08, pan=-0.5)
    m.taruh(d("1") + 4.0, m.kokok_jauh(), 0.05, pan=0.7)
    # ---------- 3 kilas balik dapur malam: panci gosong berdesis, alarm asap
    m.bentang(d("3"), e("3"), m.derau(e("3") - d("3") + 0.1, 2, 20), 0.05, naik=0.2)
    m.taruh(d("3") + 1.0, m.alarm(), 0.12)
    m.taruh(d("3") + 2.4, m.alarm(), 0.1)
    # ---------- 4 tepukan bahu, 6 engsel dan map, 7 koin, 8 ulekan, 9 jangkrik
    m.taruh(d("4") + 0.25, m.ketuk(160, 0.12, 0.6), 0.25)
    m.taruh(d("6") + 0.3, m.engsel(), 0.25, pan=-0.3)
    m.taruh(d("6") + 0.9, m.gesek(0.3, 3), 0.12)
    m.taruh(d("7") + 0.2, m.koin(0.8), 0.18)
    m.taruh(d("7") + 1.6, m.koin(0.5), 0.12)
    for i in range(3):
        m.taruh(d("8") + 0.3 + i * 0.28, m.ketuk(240, 0.08, 0.5), 0.12, pan=0.4)
    m.taruh(d("9") + 2.6, m.ketuk(4600, 0.03, 0.0) * 0.5, 0.06, pan=0.5)
    m.taruh(d("9") + 2.75, m.ketuk(4600, 0.03, 0.0) * 0.5, 0.06, pan=0.5)
    # ---------- teras: kipas, kicau, tring kamera HP, selang air
    for k in ("10", "11", "12", "13"):
        a, b = d(k), e(k)
        m.bentang(a, b, m.derau(b - a + 0.1, 30, 300), 0.03)
        tt = a + 0.3
        while tt < b - 0.3:
            m.taruh(tt, m.kicau(), 0.03, pan=rng.uniform(-0.8, 0.8))
            tt += rng.uniform(0.7, 1.6)
    for k in ("10", "11"):
        m.bentang(d(k), e(k), m.kipas(e(k) - d(k) + 0.1), 0.02, pan=0.3)
    m.taruh(d("11") + 0.5, m.tring(), 0.12)
    for k in ("12", "13"):
        m.bentang(d(k), e(k), m.semprot(e(k) - d(k) + 0.1), 0.05, pan=0.3, naik=0.3)
    # ---------- dapur siang: dengung kulkas, klik kenop, desis gas halus, denting sendok
    for k in ("14", "15", "16"):
        m.bentang(d(k), e(k), m.derau(e(k) - d(k) + 0.1, 40), 0.03)
        m.bentang(d(k), e(k), np.sin(2 * np.pi * 110 * np.arange(_s(e(k) - d(k))) / SR), 0.006)
    for i in range(3):
        m.taruh(d("14") + 1.0 + i * 0.7, m.klik_kenop(), 0.2, pan=0.2)
    api = W.detik(S["15"][0] + 20)
    m.taruh(api - 0.15, m.klik_kenop(), 0.2)
    m.bentang(api, e("16"), m.desis_gas(e("16") - api + 0.1), 0.025, naik=0.15)
    for i in range(4):
        m.taruh(d("16") + 0.4 + i * 0.55, m.denting(), 0.06, pan=0.2)
    # ---------- 17-18 kertas, 19-21 tegang dan kenangan, 22 dentum, 23 angin dan bendera
    m.taruh(d("18") + 0.3, m.gesek(0.45, 3), 0.15)
    m.taruh(d("19") + 0.2, m.gesek(0.3, 3), 0.1)
    for i, f in enumerate((220, 233, 247, 262)):
        m.taruh(d("19") + i * 1.4, m.nada(f, 2.0, 1.2), 0.025)
    m.bentang(d("20"), e("20"), np.sin(2 * np.pi * 330 * np.arange(_s(e("20") - d("20"))) / SR) * np.linspace(0.2, 1.0, _s(e("20") - d("20"))), 0.02)
    m.taruh(d("21") + 0.1, m.gesek(0.4, 2), 0.14)
    kotak_musik = (1047, 1319, 1568, 1319, 1175, 1568, 1319, 1047)
    for i, f in enumerate(kotak_musik):
        m.taruh(d("21") + 0.5 + i * 0.42, m.nada(f, 0.6, 0.25), 0.04)
    m.taruh(d("22") + 0.25, m.dentum(55, 0.9), 0.35)
    m.bentang(d("23"), e("23"), m.derau(e("23") - d("23") + 0.1, 60, 600), 0.05, naik=0.5)
    m.taruh(d("akhir") + 0.8, m.nada(784, 2.0, 0.8), 0.08)
    # ---------- musik latar: petikan ringan pentatonik di bagian santai (1-18), berhenti sebelum bagian tegang
    nada_musik = [392, 440, 523, 587, 659, 587, 523, 440]
    ketuk = 0.42
    tt, i = 0.3, 0
    while tt < d("19") - 0.5:
        if not (d("3") <= tt < e("3")):
            m.taruh(tt, m.petik(nada_musik[i % 8], 0.45), 0.035, pan=-0.2 if i % 2 else 0.2)
            if i % 4 == 0:
                m.taruh(tt, m.petik(nada_musik[i % 8] / 2, 0.8), 0.03)
        tt += ketuk
        i += 1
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
