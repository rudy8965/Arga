"""Sinkron bibir: mulut tokoh mengikuti suku kata dari rekaman suara.

File baru. Tidak mengubah tokoh, wajah atau gerak yang sudah ada; hanya menambah
lapisan mulut baru (m, e, i, u, a_kecil) di depan wajah tokoh, lalu mengisi
jadwal mulut tokoh (t.jadwal_mulut) dari suara.

Cara kerja suara (tanpa alat luar, cukup numpy dan ffmpeg):
- tiap frame video diukur kerasnya suara (RMS) di pita bicara 250 sampai 3500 Hz;
- frame bersuara dianalisis dengan LPC untuk mencari forman F1 dan F2;
- F1 dan F2 menentukan vokal (a, e, i, o, u), kerasnya menentukan lebar bukaan;
- lekukan pendek di tengah ucapan dianggap konsonan, mulut menutup sebentar (m);
- hasilnya dihaluskan (tiap bentuk tahan minimal 2 frame) dan dimajukan 1 frame,
  karena mulut selalu bergerak sedikit sebelum bunyi terdengar.

Pakai (sesudah keluarga_cerah.buat, sebelum gerak.terapkan):

    import arga.sinkron_bibir as SB
    sb = SB.Bibir(arga, folder_gambar)           # menambah lapisan mulut baru
    sb.dari_suara(vo_wav, f_mulai=31, detik=(0.4, 1.9), fps=30)
    sb.aksen_kepala(g_arga)                        # angguk kecil di suku kata keras
    G.terapkan(arga)

`detik` adalah potongan rekaman (detik di file) yang diucapkan tokoh ini,
`f_mulai` frame video saat detik pertama potongan itu terdengar.
"""
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import ImageDraw

import tokoh.keluarga_cerah as KC
import tokoh.wajah_cerah as WC

SR = 16000
MULUT_BARU = ("m", "e", "i", "u", "a_kecil")


# ---------------------------------------------------------------- gambar mulut
def gambar_mulut(keadaan, gaya):
    """Bentuk mulut tambahan, gaya garis dan warna sama dengan wajah cerah."""
    im = WC._kanvas()
    d = ImageDraw.Draw(im)
    garis = gaya.get("warna_mulut", (58, 24, 18, 255))
    dalam = (130, 42, 44, 255)
    lidah = (232, 116, 118, 255)
    cx, cy = 0.5, gaya.get("y_mulut", 0.675)
    w = gaya.get("lebar_mulut", 0.04)
    t = 0.01
    if keadaan == "m":
        # bibir terkatup rapat, garis lurus sedikit ditekan
        WC._garis(d, [(cx - w * 0.6, cy - 0.006), (cx, cy - 0.003), (cx + w * 0.6, cy - 0.006)], t * 1.15, garis)
    elif keadaan == "u":
        # bulat kecil, bibir maju
        WC._elips(d, cx, cy, w * 0.24 + 0.007, 0.022 + 0.007, garis)
        WC._elips(d, cx, cy, w * 0.24, 0.022, dalam)
    elif keadaan == "a_kecil":
        rx, ry = w * 0.5, 0.017
        WC._elips(d, cx, cy, rx + 0.006, ry + 0.006, garis)
        WC._elips(d, cx, cy, rx, ry, dalam)
        WC._elips(d, cx, cy + ry * 0.45, rx * 0.6, ry * 0.4, lidah)
    elif keadaan in ("e", "i"):
        # lebar mendatar, gigi atas terlihat; i lebih sempit
        rx = w * (0.82 if keadaan == "e" else 0.9)
        ry = 0.024 if keadaan == "e" else 0.014
        WC._elips(d, cx, cy, rx + 0.006, ry + 0.006, garis)
        WC._elips(d, cx, cy, rx, ry, dalam)
        if keadaan == "e":
            WC._elips(d, cx, cy + ry * 0.5, rx * 0.5, ry * 0.4, lidah)
        x0, y0 = WC._p(cx - rx * 0.78, cy - ry * 0.95)
        x1, y1 = WC._p(cx + rx * 0.78, cy - ry * 0.25)
        d.rectangle((x0, y0, x1, y1), fill=WC.PUTIH)
    else:
        raise ValueError(keadaan)
    return WC._kecil(im)


# ---------------------------------------------------------------- suara
def baca_suara(path, mulai=0.0, selesai=None):
    """Baca rekaman jadi larik mono 16 kHz (lewat ffmpeg)."""
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(mulai)]
    if selesai is not None:
        cmd += ["-t", str(selesai - mulai)]
    cmd += ["-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def _pita(x, lo=250.0, hi=3500.0):
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1.0 / SR)
    X[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(X, len(x))


def _lpc(x, orde):
    r = np.correlate(x, x, "full")[len(x) - 1:len(x) + orde]
    if r[0] <= 0:
        return None
    a = np.zeros(orde + 1)
    a[0] = 1.0
    e = r[0]
    for i in range(1, orde + 1):
        k = -(r[i] + np.dot(a[1:i], r[i - 1:0:-1])) / e
        a[1:i] = a[1:i] + k * a[i - 1:0:-1]
        a[i] = k
        e *= 1 - k * k
        if e <= 0:
            return None
    return a


def _forman(x, sr):
    """F1, F2 (Hz) dari satu jendela suara, atau None."""
    x = np.append(x[0], x[1:] - 0.63 * x[:-1]) * np.hamming(len(x))
    a = _lpc(x, 2 + sr // 1000)
    if a is None:
        return None
    akar = [z for z in np.roots(a) if np.imag(z) > 0.01]
    f = []
    for z in akar:
        fz = math.atan2(z.imag, z.real) * sr / (2 * math.pi)
        lebar = -0.5 * sr / math.pi * math.log(abs(z))
        if 290 < fz < 3800 and lebar < 500:
            f.append(fz)
    f.sort()
    if len(f) < 2:
        return None
    return f[0], f[1]


def analisis(sinyal, fps=30):
    """Ukuran per frame video: keras (0..1), F1, F2 (Hz, nan bila tak bersuara)."""
    bicara = _pita(sinyal)
    n = int(len(sinyal) / SR * fps) + 1
    jendela = int(0.032 * SR)
    sr_turun = 10000
    keras, f1, f2 = np.zeros(n), np.full(n, np.nan), np.full(n, np.nan)
    for i in range(n):
        c = int((i + 0.5) / fps * SR)
        s = bicara[max(0, c - jendela // 2):c + jendela // 2]
        if len(s) < jendela // 2:
            continue
        keras[i] = math.sqrt(float(np.mean(s * s)))
    puncak = np.percentile(keras[keras > 0], 95) if np.any(keras > 0) else 1.0
    keras = np.clip(keras / max(puncak, 1e-6), 0, 1.2)
    for i in range(n):
        if keras[i] < 0.22:
            continue
        c = int((i + 0.5) / fps * SR)
        s = sinyal[max(0, c - jendela // 2):c + jendela // 2]
        s = np.interp(np.arange(0, len(s), SR / sr_turun), np.arange(len(s)), s)
        fm = _forman(s, sr_turun)
        if fm:
            f1[i], f2[i] = fm
    return keras, f1, f2


def _vokal(f1, f2):
    if np.isnan(f1):
        return "a"
    if f1 > 680:
        return "a"
    if f2 < 1150:
        return "o" if f1 > 430 else "u"
    if f2 > 1950 and f1 < 430:
        return "i"
    if f2 > 1650:
        return "e"
    return "a"


def jadwal_dari_suara(keras, f1, f2, ambang=0.12):
    """Daftar bentuk mulut per frame."""
    n = len(keras)
    halus = np.convolve(keras, [0.25, 0.5, 0.25], "same")
    bentuk = []
    for i in range(n):
        k = halus[i]
        if k < ambang:
            bentuk.append(None)          # diam
            continue
        v = _vokal(f1[i], f2[i])
        if v == "a":
            bentuk.append("a" if k > 0.6 else ("buka" if k > 0.33 else "a_kecil"))
        elif v == "o":
            bentuk.append("o" if k > 0.35 else "u")
        else:
            bentuk.append(v)
    # lekukan pendek di tengah ucapan = konsonan, bibir menutup sebentar
    for i in range(1, n - 1):
        if bentuk[i] is not None and halus[i] < 0.6 * min(halus[i - 1], halus[i + 1]) and halus[i] < 0.45:
            bentuk[i] = "m"
    for i in range(n):
        if bentuk[i] is None:
            kiri = any(b is not None for b in bentuk[max(0, i - 4):i])
            kanan = any(b is not None for b in bentuk[i + 1:i + 5])
            if kiri and kanan:
                bentuk[i] = "m"            # jeda singkat antarkata
    # tahan minimal 2 frame: frame tunggal ikut tetangganya
    for i in range(1, n - 1):
        if bentuk[i] != bentuk[i - 1] and bentuk[i] != bentuk[i + 1]:
            bentuk[i] = bentuk[i - 1]
    return bentuk


# ---------------------------------------------------------------- dengan teks
VOKAL = "aiueo"
LABIAL = set("mbp")
KECIL = {"a": "a_kecil", "buka": "a_kecil", "a_kecil": "m", "o": "u", "e": "i"}


def suku_kata(teks):
    """Pecah kalimat Indonesia jadi suku kata sederhana: (awal, vokal, akhir)."""
    hasil = []
    for kata in teks.lower().replace("-", " ").split():
        kata = "".join(c for c in kata if c.isalpha())
        kata = kata.replace("ng", "N").replace("ny", "Y").replace("kh", "K").replace("sy", "S")
        i, n = 0, len(kata)
        bagian = []
        while i < n:
            j = i
            while j < n and kata[j] not in VOKAL:
                j += 1
            if j >= n:
                if bagian:
                    a, v, e = bagian[-1]
                    bagian[-1] = (a, v, e + kata[i:])
                break
            awal, v = kata[i:j], kata[j]
            k = j + 1
            if k < n and kata[j:k + 1] in ("ai", "au", "oi") and (k + 1 >= n or kata[k + 1] not in VOKAL):
                k += 1
            bagian.append((awal, v, ""))
            i = k
        # konsonan di antara dua vokal: satu ke suku berikut, sisanya akhir suku ini
        for b in range(len(bagian) - 1):
            a2 = bagian[b + 1][0]
            if len(a2) > 1:
                a, v, e = bagian[b]
                bagian[b] = (a, v, e + a2[:-1])
                bagian[b + 1] = (a2[-1], bagian[b + 1][1], bagian[b + 1][2])
        hasil.extend(bagian)
    return hasil


def jadwal_dari_teks(keras, teks, ambang=0.12):
    """Waktu dari suara, vokal dari teks: tiap suku kata ditaruh di puncak suara terdekat."""
    n = len(keras)
    sk = suku_kata(teks)
    h = np.convolve(keras, [0.25, 0.5, 0.25], "same")
    bersuara = h >= ambang
    massa = np.cumsum(np.where(bersuara, h, 0.0))
    if massa[-1] <= 0 or not sk:
        return [None] * n
    puncak = [i for i in range(1, n - 1) if bersuara[i] and h[i] >= h[i - 1] and h[i] >= h[i + 1]]
    pusat = []
    for q in range(len(sk)):
        target = (q + 0.5) / len(sk) * massa[-1]
        c = int(np.searchsorted(massa, target))
        dekat = [p for p in puncak if abs(p - c) <= 3]
        if dekat:
            c = min(dekat, key=lambda p: abs(p - c))
        if pusat and c <= pusat[-1]:
            c = pusat[-1] + 1
        pusat.append(min(c, n - 1))
    bentuk = [None] * n
    for q, (awal, v, akhir) in enumerate(sk):
        c = pusat[q]
        kiri = (pusat[q - 1] + c) // 2 + 1 if q else c - 3
        kanan = (c + pusat[q + 1]) // 2 if q + 1 < len(sk) else c + 3
        if v == "a":
            k = h[c]
            rupa = "a" if k > 0.6 else ("buka" if k > 0.33 else "a_kecil")
        elif v == "o":
            rupa = "o" if h[c] > 0.35 else "u"
        else:
            rupa = v
        for f in range(max(0, kiri), min(n, kanan + 1)):
            if bersuara[f] or abs(f - c) <= 1:
                bentuk[f] = rupa
        # rahang sedikit menutup di awal suku kata, supaya tiap suku terlihat
        if awal and awal[-1] not in LABIAL and q and 0 <= kiri < n:
            bentuk[kiri] = KECIL.get(rupa, rupa)
        # bibir menutup untuk m, b, p di awal suku kata
        if awal and awal[-1] in LABIAL:
            f = max(0, kiri)
            bentuk[f] = "m"
            if kanan - kiri >= 5 and f + 1 < n:
                bentuk[f + 1] = "m"
    for i in range(n):
        if bentuk[i] is None:
            kiri = any(b is not None for b in bentuk[max(0, i - 4):i])
            kanan = any(b is not None for b in bentuk[i + 1:i + 5])
            if kiri and kanan:
                bentuk[i] = "m"
    for i in range(1, n - 1):
        if bentuk[i] is None and bentuk[i - 1] is not None and bentuk[i + 1] is not None:
            bentuk[i] = "m"
    return bentuk


# ---------------------------------------------------------------- tokoh
class Bibir:
    def __init__(self, t, folder, gaya=None, mulut_diam="diam"):
        self.t = t
        self.diam = mulut_diam
        self.aksen = []
        gaya = gaya or dict(KC.WAJAH[t.nama])
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        for k in MULUT_BARU:
            if k in t.lapis_mulut:
                continue
            p = folder / f"{t.nama}_bibir_{k}.png"
            gambar_mulut(k, gaya).save(p)
            t.lapis_mulut[k] = t.tempel_wajah(f"mulut_{k}", p, 0.004)
            t.lapis_mulut[k].hide_render = True
        t.lapis_mulut[self.diam].hide_render = False

    def dari_suara(self, path, f_mulai, detik, fps=30, maju=1, tutup=None, teks=None):
        """Isi jadwal mulut dari potongan rekaman `detik` = (mulai, selesai).
        Bila `teks` (kalimat yang diucapkan) diberikan, vokal diambil dari teks dan
        waktunya dari suara; ini lebih tepat daripada menebak vokal dari suara saja."""
        s = baca_suara(path, *detik)
        keras, f1, f2 = analisis(s, fps)
        bentuk = jadwal_dari_teks(keras, teks) if teks else jadwal_dari_suara(keras, f1, f2)
        j = self.t.jadwal_mulut
        sebelum = None
        for i, b in enumerate(bentuk):
            k = b or self.diam
            f = f_mulai + i - maju
            if k != sebelum:
                j[f] = k
                sebelum = k
        j[f_mulai + len(bentuk) - maju] = tutup or self.diam
        # suku kata keras untuk aksen kepala
        h = np.convolve(keras, np.ones(3) / 3, "same")
        terakhir = -99
        for i in range(1, len(h) - 1):
            if h[i] > 0.75 and h[i] >= h[i - 1] and h[i] >= h[i + 1] and i - terakhir > 9:
                self.aksen.append((f_mulai + i, float(h[i])))
                terakhir = i
        return bentuk

    def aksen_kepala(self, g, kuat=1.0):
        """Angguk kecil pada suku kata yang ditekan (dipanggil sebelum g.tanam / Siku.tanam)."""
        for f, h in self.aksen:
            g.angguk(f - 2, (2.5 + 3.0 * min(h, 1.0)) * kuat, int(0.35 * g.fps))
