"""Suara latar buatan sendiri (numpy) untuk "Mukaku Jadi Stiker WA" Bagian 1, sinkron dengan kejadian di adegan.py.

Sekolah: kicau burung pagi, angin halaman pelan, bunyi notifikasi chat "ting" (buatan sendiri) tiap stiker muncul,
riuh murid di lorong, dengung kipas angin kelas, dahi Arga terbentur meja, dengung bohlam pos satpam.
Rumah sore: dengung ruangan, detak jam dinding (terdengar jelas saat hening), gemericik air toples cupang,
TV tabung samar, uap panci dan centong mengetuk panci, kerupuk digigit, ketukan jari di layar HP, gulir layar,
kerupuk jatuh ke meja, burung sore dan anak-anak kampung samar di balik jendela, nada kejutan saat "Raja Stiker 1975",
tawa Abah ditahan, bunyi jepret kamera HP, lalu nada "Bersambung".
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
        """Gabung shot berurutan jadi rentang waktu (detik)."""
        out = []
        for k in daftar:
            a, b = d(k), e(k)
            if out and abs(out[-1][1] - a) < 0.05:
                out[-1] = (out[-1][0], b)
            else:
                out.append((a, b))
        return out

    sekolah_luar = tempat(["1a", "1b", "2a", "2b", "3"]) + tempat(["7a", "7b", "8"])
    lorong = tempat(["4"])
    kelas = tempat(["5a", "5b", "5c", "6a", "6b"])
    ruang_tengah = tempat(["9", "10"]) + tempat(["25", "26a", "26b", "26c", "27", "28a", "28b"])
    dapur = tempat(["11", "12a", "12b", "13", "14a", "14b"]) + tempat(["16", "17", "18", "19", "20a", "20b", "21", "22a", "22b",
                                                                        "23a", "23b", "24a", "24a2", "24b"])
    teras = tempat(["15a", "15b", "15c"])
    # ---------- suasana
    for a, b in sekolah_luar:
        c.bentang(a, b, c.desis(b - a + 0.1, 30), 0.05)
        c.bentang(a, b, c.gumam(b - a + 0.1, 2.0), 0.02, pan=0.4)
        t = a + 0.3
        while t < b - 0.3:
            c.taruh(t, c.cuit(), 0.03, pan=rng.uniform(-0.7, 0.7))
            t += rng.uniform(1.0, 2.4)
    for a, b in lorong:
        c.bentang(a, b, c.gumam(b - a + 0.1, 3.4), 0.09)
        for k in range(5):
            c.taruh(a + 0.3 + k * 0.45, c.kikik(0.5), 0.05, pan=rng.uniform(-0.6, 0.6))
    for a, b in kelas:
        t = np.arange(_s(b - a)) / SR
        kipas = c.desis(b - a + 0.1, 40)[:len(t)] * (0.7 + 0.3 * np.sin(2 * np.pi * 3.0 * t))
        c.bentang(a, b, kipas, 0.07)
        c.bentang(a, b, c.gumam(b - a + 0.1, 2.6), 0.03, pan=-0.3)
    for a, b in ruang_tengah + dapur + teras:
        c.bentang(a, b, c.desis(b - a + 0.1, 40), 0.035)
    for a, b in ruang_tengah:
        c.bentang(a, b, c.gemericik(b - a + 0.1), 0.02, pan=-0.4)
        c.bentang(a, b, c.gumam(b - a + 0.1, 1.7) * 0.5, 0.012, pan=0.6)    # TV tabung samar
    for a, b in dapur:
        c.bentang(a, b, c.desis(b - a + 0.1, 2, 160), 0.012, pan=0.5)        # uap panci
    for a, b in teras + [(d("22b"), e("22b"))]:
        t = a + 0.2
        while t < b - 0.2:
            c.taruh(t, c.cuit(2600), 0.03, pan=-0.5)
            t += rng.uniform(0.7, 1.5)
        c.bentang(a, b, c.gemericik(b - a + 0.1), 0.03)
    for a, b in [(d("22b"), e("22b"))]:
        c.bentang(a, b, c.gumam(b - a + 0.1, 2.2), 0.02, pan=0.3)            # anak-anak kampung di kejauhan
    # detak jam dinding sepanjang adegan rumah (lebih jelas saat hening menjelang akhir)
    for a, b in ruang_tengah:
        for t in np.arange(a, b, 1.0):
            c.taruh(t + 0.02, c.detak(1.0 if t > d("26a") else 0.6), 0.12, pan=-0.3)

    # ---------- notifikasi tiap stiker atau pesan muncul di layar
    from . import layar as LY   # noqa: F401  (urutan pesan mengikuti layar.py)
    for k, waktu in (("1a", (0.3, 1.3, 2.2)), ("5a", (0.2,)), ("5b", (0.15,)), ("6a", (0.15,)), ("6b", (0.1, 0.45, 0.8)),
                     ("7b", (0.4,))):
        for t in waktu:
            c.taruh(d(k) + t, c.ting(1.0 if k != "7b" else 0.89), 0.16 if k != "7b" else 0.1, pan=0.1)
    c.taruh(d("1a") + 2.9, c.ting(1.12), 0.12)
    # ketukan dan gulir layar
    c.taruh(d("16") + 0.5, c.tik(), 0.35)
    c.taruh(d("16") + 1.6, c.tik(), 0.35)
    c.bentang(d("17"), d("17") + 1.4, c.gesek(1.4, 2), 0.05)
    c.bentang(d("23a"), e("23a"), c.gesek(e("23a") - d("23a") + 0.1, 2), 0.06)
    c.taruh(d("18") + 0.05, c.tik(), 0.3)
    c.taruh(d("20a") + 0.05, c.tik(), 0.3)
    c.taruh(d("21") + 0.05, c.tik(), 0.3)
    c.bentang(d("15c"), e("15c"), c.gesek(e("15c") - d("15c") + 0.1, 2), 0.06)
    for k in range(4):
        c.taruh(d("14b") + 6 / FPS + 8 / FPS + k * 12 / FPS, c.ketuk(1600, 0.03, 0.5), 0.2)   # centong mengetuk layar
    # ---------- 3: tulisan muncul huruf demi huruf
    for k in range(9):
        c.taruh(d("3") + 0.9 + k * 1.2 / 9, c.tik(), 0.15)
    # ---------- 5c: dahi terbentur meja
    c.taruh(d("5c") + 6 / FPS, c.dentum(120, 0.2), 0.45)
    c.taruh(d("5c") + 6 / FPS, c.ketuk(260, 0.08, 0.5), 0.3)
    # ---------- 8: tekad (nada naik pendek)
    for i, fr in enumerate((392, 494, 587)):
        c.taruh(d("8") + 0.3 + 0.12 * i, c.nada(fr, 0.5, 0.25), 0.06)
    # ---------- 11, 16-19: kerupuk digigit, jatuh ke meja
    for t in (0.15, 0.7):
        c.taruh(d("11") + t, c.kriuk(), 0.35, pan=-0.2)
    c.taruh(d("17") + 0.6, c.kriuk(), 0.2, pan=-0.3)
    c.taruh(_fs(S["19"][0] + 18), c.ketuk(500, 0.05, 0.6), 0.3, pan=-0.2)
    c.taruh(_fs(S["19"][0] + 20), c.ketuk(400, 0.04, 0.6), 0.15, pan=-0.2)
    # ---------- 14a, 20b: centong mengetuk panci sambil mengaduk
    for k in ("14a", "20b"):
        t = d(k) + 0.2
        while t < e(k) - 0.2:
            c.taruh(t, c.ketuk(1400, 0.05, 0.3), 0.08, pan=0.5)
            t += 0.72
    # ---------- 15a: jari mengetuk toples
    for k in range(3):
        c.taruh(_fs(S["15a"][0] + 14) + k * 10 / FPS, c.ketuk(2600, 0.03, 0.4), 0.18)
    # ---------- 23b: kejutan "Raja Stiker 1975"
    c.taruh(d("23b") + 0.1, c.kejut(), 0.22)
    # ---------- 26c: tawa Abah tertahan
    c.taruh(d("26c") + 0.2, c.kikik(1.4), 0.12)
    # ---------- 28b: jepret kamera, lalu nada stiker tersimpan
    c.taruh(_fs(W.JEPRET) - 0.02, c.jepret(), 0.6)
    c.taruh(_fs(W.JEPRET) + 0.8, c.ting(1.2), 0.15)
    # Bersambung: tiga nada pelan di layar hitam
    d_b = _fs(W.PUDAR1) + 0.2
    for i, fr in enumerate((392, 330, 262)):
        c.taruh(d_b + 0.35 * i, c.nada(fr, 1.8, 0.6), 0.12)

    # ---------- bebek: latar mengecil saat VO terdengar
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
