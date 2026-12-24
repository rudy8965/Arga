"""Suara latar buatan sendiri (numpy) untuk "Mukaku Jadi Stiker WA" Bagian 3, sinkron dengan kejadian di adegan.py.

Ruang tengah malam: dengung ruangan, detak jam dinding (makin terasa di awal), gemericik toples cupang, "ting"
notifikasi tiap pesan atau stiker muncul (beruntun di 5), penghitung berputar, gulir dan ketuk layar, nada sambung
telepon lalu tersambung, nada haru pelan saat Abah jujur, "ting" pengumuman juara dan konfeti, tos.
Kampung malam: jangkrik, kokok pelan ayam, desau angin pelan di pohon pisang. Sabtu pagi: mesin mobil halus dan roda
di jalan berbatu, kicau burung pagi, kokok ayam jago di halaman, pintu mobil dibuka, bunyi jepret kamera HP, hati
bermunculan, lalu nada penutup "Tamat".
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

    def jangkrik(self, detik):
        """Jangkrik: kerikan cepat bernada tinggi berkelompok."""
        n = _s(detik)
        x = np.zeros(n)
        tt = 0.0
        while tt < detik - 0.3:
            for k in range(self.rng.integers(3, 6)):
                i = _s(tt + k * 0.045)
                m = _s(0.03)
                t = np.arange(m) / SR
                b = np.sin(2 * np.pi * 4600 * t) * np.hanning(m)
                x[i:i + m] += b[:max(0, n - i)]
            tt += self.rng.uniform(0.5, 1.1)
        return x

    def kokok(self, tinggi=1.0):
        """Kokok ayam jago buatan sendiri: empat suku nada naik lalu panjang turun, dengan getar kasar."""
        bagian = []
        for fr, lama in ((620, 0.12), (760, 0.14), (900, 0.16), (840, 0.55)):
            n = _s(lama)
            t = np.arange(n) / SR
            f = fr * tinggi * (1 + 0.06 * np.sin(2 * np.pi * 34 * t)) * (1 - 0.12 * t / lama if lama > 0.3 else 1)
            ph = 2 * np.pi * np.cumsum(f) / SR
            b = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.sin(np.pi * t / t[-1]) ** 0.6
            bagian += [b, np.zeros(_s(0.02))]
        return np.concatenate(bagian) * 0.5

    def mesin(self, detik):
        """Mesin mobil kecil halus: dengung rendah berdenyut plus derau kerikil di bawah roda."""
        n = _s(detik)
        t = np.arange(n) / SR
        dengung = np.sin(2 * np.pi * 52 * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)) + 0.4 * np.sin(2 * np.pi * 104 * t)
        kerikil = self.desis(detik, 2, 60)[:n] * (0.6 + 0.4 * (self.rng.random(n) > 0.995).astype(float) * 4)
        return dengung * 0.5 + kerikil * 0.35

    def nada_sambung(self, detik):
        n = _s(detik)
        x = np.zeros(n)
        tt = 0.0
        while tt < detik:
            m = _s(min(0.8, detik - tt))
            t = np.arange(m) / SR
            x[_s(tt):_s(tt) + m] += (np.sin(2 * np.pi * 425 * t) * _amplop(m, 0.01, 0.02))[:max(0, n - _s(tt))]
            tt += 1.6
        return x

    def pintu_mobil(self):
        a = self.ketuk(380, 0.06, 0.8)
        b = self.ketuk(900, 0.03, 0.6)
        out = np.zeros(_s(0.3))
        out[:len(a)] += a
        out[_s(0.08):_s(0.08) + len(b)] += b * 0.6
        out += np.resize(self.gesek(0.3, 4), len(out)) * 0.3
        return out


def vo(path, durasi):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    return x[:_s(durasi)]



def buat(path_keluar, vo_path=None):
    S = W.S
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
    kampung_malam = tempat(["13b", "14", "15a", "15b"])
    rumah = tempat([k for k in urut[:urut.index("23a")] if k not in ("13b", "14", "15a", "15b")])
    sawah = tempat(["23a", "23b"])
    halaman = tempat(urut[urut.index("24a"):])
    # ---------- suasana ruang tengah malam: dengung, detak jam, gemericik toples cupang
    for a, b in rumah:
        c.bentang(a, b, c.desis(b - a + 0.1, 40), 0.03)
        c.bentang(a, b, c.gemericik(b - a + 0.1), 0.012, pan=-0.3)
        for tt in np.arange(a, b, 1.0):
            c.taruh(tt + 0.02, c.detak(0.6), 0.08, pan=-0.4)
    # awal: detak jam makin terasa (1a-2b)
    for tt in np.arange(0.0, e("2b"), 1.0):
        c.taruh(tt + 0.02, c.detak(1.0), 0.16, pan=-0.2)
    # ---------- kampung malam: jangkrik, angin pelan, kokok ayam di kandang
    for a, b in kampung_malam:
        c.bentang(a, b, c.jangkrik(b - a + 0.1), 0.05, pan=0.4)
        c.bentang(a, b, c.jangkrik(b - a + 0.1), 0.035, pan=-0.5)
        c.bentang(a, b, c.desis(b - a + 0.1, 30, 300), 0.04)
    c.taruh(d("14") + 0.4, c.kokok(0.9), 0.06, pan=-0.6)
    # ---------- Sabtu pagi: mesin dan roda (sawah), burung pagi dan ayam (halaman)
    for a, b in sawah:
        c.bentang(a, b, c.mesin(b - a + 0.1), 0.12, naik=0.2, turun=0.3)
    for a, b in sawah + halaman:
        c.bentang(a, b, c.desis(b - a + 0.1, 30, 300), 0.03)
        tt = a + 0.2
        while tt < b - 0.3:
            c.taruh(tt, c.cuit(rng.uniform(2800, 3800)), 0.03, pan=rng.uniform(-0.7, 0.7))
            tt += rng.uniform(0.6, 1.4)
    c.taruh(d("24a") + 0.3, c.kokok(1.0), 0.09, pan=0.5)
    c.taruh(d("27") + 0.4, c.kokok(1.05), 0.05, pan=-0.6)
    # mesin mobil berhenti di depan rumah (25a), pintu belakang dibuka
    c.bentang(d("25a"), d("25a") + 0.5, c.mesin(0.6), 0.06, naik=0.02, turun=0.4)
    c.taruh(d("25a") + 2 / FPS, c.pintu_mobil(), 0.3, pan=-0.2)
    # ---------- 2: peringkat bergeser, angka berkedip
    c.taruh(d("2a") + 0.2, c.gesek(0.5, 3), 0.08)
    for k in range(4):
        c.taruh(d("2b") + 0.1 + k * 0.33, c.nada(1568, 0.12, 0.05), 0.04)
    # ---------- 3: hening sebentar lalu satu "ting"
    c.taruh(d("3") + 0.9, c.ting(1.1), 0.12)
    # ---------- 4: penghitung berputar cepat
    tt = d("4a")
    while tt < e("4b") - 0.2:
        c.taruh(tt, c.tik(), 0.1)
        tt += 0.06
    # ---------- 5: stiker terkirim beruntun, ting ting
    tt = d("5")
    while tt < e("5") - 0.1:
        c.taruh(tt, c.ting(rng.uniform(0.95, 1.25)), 0.1, pan=rng.uniform(-0.3, 0.3))
        tt += 1 / 7
    # ---------- 6-8: ketuk dan gulir layar, coretan, pesan grup bermunculan
    for tt in (0.3, 1.0, 1.7):
        c.taruh(d("6") + tt, c.tik(), 0.2, pan=-0.2)
    c.bentang(d("7a"), e("7a"), c.gesek(e("7a") - d("7a") + 0.1, 2), 0.05)
    for k in range(8):
        c.taruh(d("7a") + 0.25 + k * 0.07, c.gesek(0.08, 2), 0.05)
    c.taruh(d("7b") + 0.15, c.dentum(80, 0.3), 0.25)
    c.taruh(d("7b") + 0.2, c.nada(988, 0.5, 0.2), 0.05)
    for k in range(8):
        c.taruh(d("8") + 0.1 + k * 0.38, c.ting(1.0 if k % 2 == 0 else 1.2), 0.1)
    # ---------- 9-11: pertanyaan dan balasan stiker
    for k in ("9a", "11a"):
        c.taruh(d(k) + 0.05, c.ting(1.0), 0.15)
    c.taruh(d("10") + 0.05, c.ting(1.0), 0.15)
    c.taruh(d("9b") + 0.02, c.ting(1.3), 0.15)
    c.taruh(d("10") + 1.35, c.ting(1.3), 0.15)
    c.taruh(d("11b") + 0.02, c.ting(1.3), 0.15)
    c.bentang(d("9b"), e("9b"), c.desis(e("9b") - d("9b"), 20), 0.03)      # kipas di stiker joget
    for k in range(8):                                                     # huruf "Otw, Bos." muncul
        c.taruh(_fs(S["11b"][0]) + (W.kata(11, 7)[0] - _fs(S["11b"][0])) + k * 0.1, c.tik(), 0.08)
    # ---------- 12-13a: nada sambung lalu tersambung
    c.bentang(d("12"), d("13a") + 0.7, c.nada_sambung(d("13a") + 0.7 - d("12") + 0.1), 0.05, pan=0.2)
    c.taruh(d("13a") + 0.7, c.nada(880, 0.15, 0.06), 0.06)
    # ---------- 15b: ketukan jari gemetar, hapus
    for k in range(12):
        c.taruh(d("15b") + k / 6 + rng.uniform(-0.03, 0.03), c.tik(), 0.12)
    # ---------- 16-20: nada haru pelan (dua nada panjang lembut)
    for i, (fr, tt) in enumerate(((392, d("16b")), (330, d("17") + 1.5), (349, d("19")), (392, d("20b")))):
        c.taruh(tt, c.nada(fr, 2.2, 1.0), 0.035)
    # ---------- 21: lomba ditutup, pengumuman juara, konfeti, tos
    c.taruh(d("21a") + 0.1, c.ting(0.9), 0.2)
    for i, fr in enumerate((784, 988, 1175, 1568)):
        c.taruh(d("21b") + 0.2 + 0.1 * i, c.nada(fr, 0.4, 0.2), 0.07)
    c.taruh(d("21c") + 0.35, c.ketuk(900, 0.05, 0.9), 0.3)
    # ---------- 22a: berdiri dari sofa (gesek kain)
    c.taruh(d("22a") + 0.1, c.gesek(0.5, 6), 0.1)
    # ---------- 26: jepret kamera HP, stiker terbentuk
    c.taruh(d("26a") + 1.2, c.jepret(), 0.5)
    c.taruh(d("26b") + 0.35, c.tik(), 0.2)
    c.taruh(d("26b") + 1.0, c.ting(1.15), 0.15)
    # ---------- 27-28: ketukan mantap Nenek, stiker terkirim, hati bermunculan
    c.taruh(_fs(S["27"][0]) + (S["27"][1] - S["27"][0]) / FPS * 0.55, c.tik(), 0.3)
    c.taruh(_fs(S["27"][0]) + (S["27"][1] - S["27"][0]) / FPS * 0.55 + 0.25, c.ting(1.2), 0.15)
    for k in range(9):
        c.taruh(d("28") + 1.5 + k * 0.22, c.nada(1318 + 60 * k, 0.15, 0.06), 0.04)
    # ---------- Tamat: tiga nada naik yang hangat
    d_b = _fs(W.PUDAR1) + 0.2
    for i, fr in enumerate((262, 330, 392, 523)):
        c.taruh(d_b + 0.32 * i, c.nada(fr, 1.8, 0.7), 0.1)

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
