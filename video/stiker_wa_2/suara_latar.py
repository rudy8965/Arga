"""Suara latar buatan sendiri (numpy) untuk "Mukaku Jadi Stiker WA" Bagian 2, sinkron dengan kejadian di adegan.py.

Rumah menjelang magrib: dengung ruangan, kipas angin berdiri berdesir pelan, detak jam dinding, gemericik toples
cupang, kicau burung magrib samar dari jendela. Bunyi jepret dan dengung flash HP Abah (dua kali), "ting" notifikasi
tiap pesan atau stiker muncul, ketukan dan gulir layar, nada kejutan saat "Ratu Dapur 1978", penghitung berputar,
desis wajan dan centong mengetuk wajan di dapur, senandung dari VO (tanpa musik tambahan), getar dan bunyi notifikasi
HP Bunda, konfeti, HP Abah jatuh memantul di lantai, klik kompor dimatikan (desis api berhenti), lalu nada "Bersambung".
Tanpa bunyi derak api dan tanpa bunyi langkah kaki (permintaan Xb). Latar mengecil saat narasi terdengar.
Hasil: WAV 48 kHz stereo.
"""
import subprocess
import wave
from pathlib import Path

import numpy as np

from . import waktu as W

SR = 48000
FPS = W.FPS


def _s(detik):
    return int(max(0.0, detik) * SR)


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
        self.rng = np.random.default_rng(31)

    def taruh(self, detik, x, kuat=1.0, pan=0.0):
        a = _s(detik)
        if a >= self.n:
            return
        m = min(len(x), self.n - a)
        ki, ka = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
        self.buf[a:a + m, 0] += x[:m] * kuat * ki * 1.41
        self.buf[a:a + m, 1] += x[:m] * kuat * ka * 1.41

    def bentang(self, d0, d1, x, kuat=1.0, pan=0.0, naik=0.05, turun=0.05):
        n = _s(d1 - d0)
        if n <= 0:
            return
        x = np.resize(x, n) * _amplop(n, naik, turun)
        self.taruh(d0, x, kuat, pan)

    # ---- bahan bunyi
    def desis(self, detik, gelap=3, buang_bas=None):
        x = self.rng.standard_normal(_s(detik) + 8)
        if buang_bas:
            x = x - _rata(x, buang_bas)
        return _rata(x, gelap)

    def ketuk(self, frek=180, lama=0.12, kasar=0.3):
        n = _s(lama)
        t = np.arange(n) / SR
        s = np.sin(2 * np.pi * frek * t * (1 - 0.3 * t / lama)) + kasar * self.rng.standard_normal(n) * np.exp(-t / 0.008)
        return s * np.exp(-t / (lama / 4))

    def ting(self, tinggi=1.0):
        """Notifikasi chat buatan sendiri: dua nada lonceng kecil naik (bukan bunyi aplikasi asli)."""
        out = []
        for fr, lama in ((1318 * tinggi, 0.09), (1760 * tinggi, 0.22)):
            t = np.arange(_s(lama)) / SR
            out.append((np.sin(2 * np.pi * fr * t) + 0.3 * np.sin(2 * np.pi * fr * 2.01 * t)) * np.exp(-t / (lama / 2.5)))
        return np.concatenate(out)

    def tik(self):
        """Jari mengetuk layar kaca HP."""
        return self.ketuk(2200, 0.025, 0.6) * 0.6

    def gesek(self, lama=0.35, gelap=6):
        n = _s(lama)
        x = self.desis(lama, gelap, 40)[:n]
        return x * np.sin(np.linspace(0, np.pi, n)) ** 1.5

    def kriuk(self):
        n = _s(0.22)
        x = np.zeros(n)
        for _ in range(16):
            i = self.rng.integers(0, n - 400)
            k = self.rng.standard_normal(300) * np.exp(-np.arange(300) / 40)
            x[i:i + 300] += k * self.rng.uniform(0.3, 1.0)
        x = x - _rata(x, 20)
        return x * _amplop(n, 0.002, 0.08) * 1.6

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
        return self.ketuk(2400, 0.04, 0.8) * 0.5 * keras

    def dentum(self, frek=70, lama=0.35):
        n = _s(lama)
        t = np.arange(n) / SR
        return np.sin(2 * np.pi * frek * t * (1 - 0.4 * t / lama)) * np.exp(-t / (lama / 5)) + 0.2 * self.desis(lama, 8)[:n] * np.exp(-t / 0.03)

    def gumam(self, detik, cepat=3.1):
        """Riuh murid: derau berpita bicara yang naik turun (tanpa kata)."""
        x = self.desis(detik, 6, 80)
        t = np.arange(len(x)) / SR
        mod = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * cepat * t) * np.sin(2 * np.pi * 1.3 * t + 1.0))
        return x * mod

    def kikik(self, lama=0.8):
        """Tawa tertahan: rentetan letupan napas berirama."""
        n = _s(lama)
        x = np.zeros(n)
        for k in range(int(lama * 7)):
            i = _s(k / 7)
            b = self.desis(0.06, 3, 30)[:_s(0.06)] * np.hanning(_s(0.06))
            x[i:i + len(b)] += b[:max(0, n - i)]
        return x

    def gemericik(self, detik):
        """Air toples cupang: gelembung kecil acak."""
        n = _s(detik)
        x = np.zeros(n)
        for _ in range(int(detik * 6)):
            i = self.rng.integers(0, max(1, n - 3000))
            fr = self.rng.uniform(900, 2200)
            t = np.arange(2400) / SR
            b = np.sin(2 * np.pi * fr * t * (1 + 2.5 * t)) * np.exp(-t / 0.012)
            x[i:i + 2400] += b * self.rng.uniform(0.3, 1.0)
        return x

    def jepret(self):
        """Rana kamera HP buatan sendiri: dua klik mekanis cepat dengan desir di antaranya."""
        a = self.ketuk(1800, 0.03, 1.0)
        b = self.ketuk(1300, 0.04, 1.0)
        n = _s(0.16)
        out = np.zeros(n)
        out[:len(a)] += a
        out[_s(0.03):_s(0.03) + _s(0.06)] += self.desis(0.06, 2, 20)[:_s(0.06)] * 0.4
        out[_s(0.09):_s(0.09) + len(b)] += b
        return out

    def nada(self, frek, lama, luruh):
        t = np.arange(_s(lama)) / SR
        return sum(a * np.sin(2 * np.pi * frek * h * t) for h, a in ((1, 1.0), (2, 0.3), (3, 0.12))) * np.exp(-t / luruh)

    def kejut(self):
        """Nada kejutan lucu "dun dun dunnn" (tiga nada turun dengan dentum)."""
        out = np.zeros(_s(1.6))
        for i, (fr, lama) in enumerate(((294, 0.22), (277, 0.22), (233, 1.0))):
            x = self.nada(fr, lama + 0.3, lama * 0.8)
            a = _s(i * 0.26)
            out[a:a + len(x)] += x[:len(out) - a]
            d = self.dentum(55, 0.3)
            out[a:a + len(d)] += 0.6 * d[:len(out) - a]
        return out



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
    d = lambda k: _fs(S[k][0])          # noqa: E731
    e = lambda k: _fs(S[k][1] + 1)      # noqa: E731

    def tempat(daftar):
        out = []
        for k in daftar:
            a, b = d(k), e(k)
            if out and abs(out[-1][1] - a) < 0.05:
                out[-1] = (out[-1][0], b)
            else:
                out.append((a, b))
        return out

    urut = [k for k, _ in W.SHOT]
    ruang_tengah = tempat(urut[:urut.index("20a")])
    dapur = tempat(urut[urut.index("20a"):])
    # ---------- suasana rumah
    for a, b in ruang_tengah + dapur:
        c.bentang(a, b, c.desis(b - a + 0.1, 40), 0.03)
    for a, b in ruang_tengah:
        t = np.arange(_s(b - a + 0.1)) / SR
        kipas = c.desis(b - a + 0.1, 30)[:len(t)] * (0.75 + 0.25 * np.sin(2 * np.pi * 0.08 * t))
        c.bentang(a, b, kipas, 0.035, pan=0.4)                  # kipas angin berdiri
        c.bentang(a, b, c.gemericik(b - a + 0.1), 0.015, pan=-0.3)
        for tt in np.arange(a, b, 1.0):
            c.taruh(tt + 0.02, c.detak(0.6), 0.1, pan=-0.5)
        tt = a + 0.5
        while tt < b - 0.3:
            c.taruh(tt, c.cuit(2900), 0.015, pan=0.6)           # burung magrib di luar jendela
            tt += rng.uniform(1.6, 3.2)
    f_padam = _fs(S["26a"][0] + 14)
    for a, b in dapur:
        b2 = min(b, f_padam)
        if b2 > a:
            c.bentang(a, b2, c.desis(b2 - a + 0.1, 2, 160), 0.03, pan=0.3)    # desis wajan
        for tt in np.arange(a, b, 1.0):
            c.taruh(tt + 0.02, c.detak(0.4), 0.05, pan=-0.6)
    # kompor terdengar samar dari pintu dapur di ruang tengah
    for a, b in ruang_tengah:
        c.bentang(a, b, c.desis(b - a + 0.1, 2, 160), 0.006, pan=0.7)
    # centong mengetuk wajan saat Bunda mengaduk
    for k in ("20a", "20b", "22a", "22b"):
        tt = d(k) + 0.3
        while tt < e(k) - 0.2:
            c.taruh(tt, c.ketuk(1500, 0.05, 0.3), 0.07, pan=0.4)
            tt += 0.83
    # ---------- 1: jepret dan flash
    j1 = W.kata(1, 0)[0] + 0.05
    j2 = W.kata(1, 4)[0]
    c.taruh(j1 - 0.02, c.jepret(), 0.6)
    for jj in (j1, j2):
        c.taruh(jj, c.nada(3800, 0.18, 0.08), 0.05)      # dengung kecil kapasitor flash
    c.taruh(j2 - 0.02, c.jepret(), 0.3)
    # ---------- 2: stiker terbentuk, tulisan muncul
    c.taruh(d("2a") + 0.35, c.gesek(0.5, 3), 0.08)
    c.taruh(d("2a") + 1.0, c.ting(1.15), 0.15)
    for k in range(10):
        c.taruh(d("2b") + 0.5 + k * (e("2b") - d("2b") - 1.2) / 10, c.tik(), 0.12)
    # ---------- 5: pesan grup RT bermunculan
    for tt in (0.2, 1.5, 2.3):
        c.taruh(d("5") + tt, c.ting(1.0), 0.15, pan=0.1)
    c.bentang(d("5"), e("5"), c.gesek(e("5") - d("5") + 0.1, 2), 0.03)
    # ---------- 6: kilau pita dan mahkota (dua nada tinggi)
    c.taruh(d("6a") + 0.3, c.nada(1760, 0.4, 0.2), 0.04)
    c.taruh(d("6b") + 0.3, c.nada(2093, 0.5, 0.25), 0.05)
    # ---------- 7: bangga (nada naik)
    for i, fr in enumerate((523, 659, 784)):
        c.taruh(d("7") + 0.4 + 0.12 * i, c.nada(fr, 0.5, 0.25), 0.06)
    # ---------- 8: helaan napas Arga (desis pendek)
    c.bentang(d("8") + 0.4, d("8") + 1.2, c.desis(0.9, 6), 0.05)
    # ---------- 9-11: gulir, kejutan Ratu Dapur, penghitung berputar
    c.bentang(d("9a"), e("9a"), c.gesek(e("9a") - d("9a") + 0.1, 2), 0.05)
    c.taruh(d("9b") + 0.15, c.kejut(), 0.22)
    c.taruh(d("10a") + 0.4, c.tik(), 0.2)
    tt = d("10b")
    while tt < d("10b") + (e("10b") - d("10b")) * 0.8:
        c.taruh(tt, c.tik(), 0.1)
        tt += 0.07
    c.taruh(d("10c") + 0.02, c.dentum(90, 0.3), 0.3)
    c.bentang(d("11"), e("11"), c.gesek(e("11") - d("11") + 0.1, 2), 0.05)
    # ---------- 12-14: tiap stiker dibuka
    for k in ("12a", "13", "14"):
        c.taruh(d(k) + 0.05, c.tik(), 0.25)
        c.taruh(d(k) + 0.1, c.gesek(0.3, 4), 0.05)
    c.taruh(d("13") + 0.2, c.desis(e("13") - d("13"), 20), 0.03)         # kipas di stiker joget
    # ---------- 15: muka merah (dentum), Abah berdiri dari sofa (gesek kain)
    c.taruh(d("15a") + 0.2, c.dentum(70, 0.4), 0.35)
    c.taruh(d("15b") - 0.05, c.gesek(0.5, 6), 0.1)
    # ---------- 16-18: ketuk dan cubit layar
    for tt in (0.4, 1.3, 2.2):
        c.taruh(d("16") + tt, c.tik(), 0.2, pan=-0.2)
    for i in range(3):
        c.taruh(d("17a") + 0.1 + i * 0.25, c.ting(1.0 + 0.1 * i), 0.08)
    c.taruh(d("17a") + 1.7, c.nada(1318, 0.4, 0.2), 0.05)
    c.bentang(d("18a"), e("18a"), c.gesek(e("18a") - d("18a") + 0.1, 3), 0.05)
    c.taruh(d("18b") + 0.25, c.kejut(), 0.2)
    # ---------- 19: hening menegang: detak jam lebih jelas
    for tt in np.arange(d("19"), e("19"), 0.5):
        c.taruh(tt, c.detak(1.0), 0.14, pan=-0.3)
    # ---------- 23-24: HP Bunda bergetar dan berbunyi, konfeti
    tt = d("23b") + 4 / FPS
    while tt < d("23b") + 1.3:
        c.taruh(tt, c.dentum(150, 0.08), 0.18, pan=0.2)
        tt += 0.12
    c.taruh(d("23b") + 0.35, c.ting(1.25), 0.22, pan=0.2)
    c.taruh(d("23b") + 0.6, c.ting(1.5), 0.18, pan=0.2)
    for i, fr in enumerate((784, 988, 1175, 1568)):
        c.taruh(d("24") + 0.4 + 0.1 * i, c.nada(fr, 0.4, 0.2), 0.06)
    # ---------- 25: HP Abah jatuh dan memantul di lantai keramik
    f_jatuh = S["25"][0] + 8
    c.taruh(_fs(f_jatuh + 11), c.ketuk(700, 0.06, 0.7), 0.55)
    c.taruh(_fs(f_jatuh + 11), c.dentum(110, 0.15), 0.3)
    c.taruh(_fs(f_jatuh + 18), c.ketuk(900, 0.04, 0.6), 0.25)
    # ---------- 26a: klik kompor dimatikan, api padam
    c.taruh(f_padam - 0.25, c.ketuk(2400, 0.03, 0.4), 0.3, pan=0.3)
    c.taruh(f_padam - 0.05, c.ketuk(1800, 0.04, 0.5), 0.25, pan=0.3)
    # ---------- 27-28: ketegangan pelan, lalu senyum licik
    for i, fr in enumerate((220, 233)):
        c.taruh(d("27") + 0.2 + 1.0 * i, c.nada(fr, 1.2, 0.6), 0.05)
    c.taruh(_fs(W.F(99.5)), c.nada(1568, 0.3, 0.12), 0.06)                     # "ting" kedipan Bunda
    d_b = _fs(W.PUDAR1) + 0.2
    for i, fr in enumerate((392, 330, 262)):
        c.taruh(d_b + 0.35 * i, c.nada(fr, 1.8, 0.6), 0.12)

    lat = c.buf
    if vo_path and Path(vo_path).exists():
        v = vo(vo_path, durasi)
        env = _rata(np.abs(v), int(0.08 * SR))
        g = 1.0 - 0.45 * np.clip(env / (np.percentile(env, 95) + 1e-9), 0, 1)
        g = np.concatenate([g, np.ones(len(lat) - len(g))]) if len(g) < len(lat) else g[:len(lat)]
        lat = lat * g[:, None]
        vv = np.zeros(len(lat))
        vv[:len(v)] = v[:len(lat)]
        lat = lat + np.stack([vv, vv], axis=1) * 0.95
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
