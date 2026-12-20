"""Mulut bicara sinkron dengan suara VO (file baru, 20 Des 2026). Dipakai bersama tokoh/wajah_hidup.py
dan arga/ekspresi_wajah.py.

Cara kerja, tanpa model atau internet (cukup numpy dan ffmpeg):
1. Suara dibaca lewat ffmpeg (mp3 atau wav), lalu dihitung energinya tiap 10 ms dan seberapa banyak bunyi desis
   (frekuensi tinggi, untuk s, c, sy).
2. Teks kalimat dipecah jadi suku kata bahasa Indonesia. Setiap suku kata punya vokal (a, i, u, e, o, ai, au)
   dan konsonan di depannya. Bahasa Indonesia ditulis seperti diucapkan, jadi vokal langsung menentukan bentuk mulut.
3. Suku kata ditaruh di puncak-puncak energi suara: posisi awal dibagi menurut energi, lalu ditarik ke puncak
   terdekat. Hasilnya setiap suku kata tahu kapan dia terdengar.
4. Tiap frame video memilih bentuk mulut: vokal suku kata yang sedang terdengar, dibesar-kecilkan mengikuti
   kerasnya suara (a pelan jadi a_kecil, o pelan jadi u, e pelan jadi i). Bibir rapat sebentar sebelum m, b, p;
   gigi menggigit bibir untuk f, v; desis s, c memakai bentuk i. Saat suara hilang, mulut kembali diam.
   Bentuk yang hanya muncul satu frame digabung supaya mulut tidak berkedip.

Contoh:
    from arga import mulut_sinkron as MS
    suara = MS.Suara("vo.mp3")
    u = MS.Ucapan(suara, "arga", 32.20, 34.27, "Tadi sore Kakak yang nonton drama!", geser=-31.4)
    u.jadwal(fps=30)        # [(frame, bentuk), ...] untuk ekspresi_wajah
    u.tekanan(fps=30)       # frame suku kata yang paling keras (untuk alis naik dan angguk kepala)

geser = detik yang ditambahkan ke waktu suara supaya cocok dengan waktu video
(misalnya potongan VO detik 32,2 diputar di video detik 0,8: geser = -31,4).
"""
import math
import re
import subprocess

import numpy as np

SR = 16000
HOP = 0.01          # detik per langkah analisis
VOKAL = "aiueo"
DIFTONG = ("ai", "au", "oi", "ei")
BIBIR = set("mbp")
GIGI_BIBIR = set("fv")
DESIS = set("sczj")
BULAT = set("w")


class Suara:
    """Rekaman suara utuh. Energi dan desis dihitung sekali untuk seluruh file."""

    def __init__(self, path):
        self.path = str(path)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", self.path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        self.x = np.frombuffer(raw, dtype=np.float32).copy()
        self.durasi = len(self.x) / SR
        n = int(self.durasi / HOP)
        win = int(0.025 * SR)
        hop = int(HOP * SR)
        pad = np.pad(self.x, (win // 2, win))
        rms = np.zeros(n)
        desis = np.zeros(n)
        jendela = np.hanning(win)
        frek = np.fft.rfftfreq(win, 1 / SR)
        tinggi = frek > 3800
        bicara = (frek > 150) & (frek < 3800)
        for i in range(n):
            s = pad[i * hop:i * hop + win] * jendela
            rms[i] = math.sqrt(float(np.mean(s * s)) + 1e-12)
            sp = np.abs(np.fft.rfft(s)) ** 2
            desis[i] = sp[tinggi].sum() / (sp[bicara].sum() + sp[tinggi].sum() + 1e-12)
        self.rms = rms
        self.energi = _halus(rms, 3)
        self.desis = _halus(desis, 2)
        self.lantai = float(np.percentile(self.energi, 12))

    def potong(self, t0, t1):
        a, b = max(0, int(t0 / HOP)), min(len(self.energi), int(t1 / HOP) + 1)
        return a, b


def _halus(v, r):
    if r <= 0:
        return v
    k = np.hanning(2 * r + 3)[1:-1]
    k = k / k.sum()
    return np.convolve(v, k, mode="same")


# ------------------------------------------------------------------ suku kata
def suku_kata(teks):
    """Pecah teks jadi suku kata: daftar dict {vokal, depan (konsonan di depan), kata (indeks kata),
    akhir_kata, belakang (konsonan penutup kata)}. Sederhana tapi cukup untuk bentuk mulut."""
    hasil = []
    kata_kata = re.findall(r"[a-zA-Z']+", teks.lower().replace("'", ""))
    for ik, kata in enumerate(kata_kata):
        kata = kata.replace("ng", "N").replace("ny", "Y").replace("sy", "S").replace("kh", "K")
        i = 0
        depan = ""
        suku = []
        while i < len(kata):
            c = kata[i]
            if c in VOKAL:
                v = c
                if kata[i:i + 2] in DIFTONG and (i + 2 >= len(kata) or kata[i + 2] not in VOKAL):
                    v = kata[i:i + 2]
                    i += 1
                suku.append({"vokal": v, "depan": depan, "kata": ik, "belakang": ""})
                depan = ""
            else:
                depan += c
            i += 1
        if suku:
            # konsonan sisa di akhir kata jadi penutup suku terakhir; konsonan di tengah dibagi:
            # yang terakhir milik suku berikutnya, sisanya menutup suku sebelumnya
            suku[-1]["belakang"] = depan
            for a, b in zip(suku, suku[1:]):
                if len(b["depan"]) > 1:
                    a["belakang"] = b["depan"][:-1]
                    b["depan"] = b["depan"][-1]
            suku[-1]["akhir_kata"] = True
        hasil.extend(suku)
    return hasil


# ------------------------------------------------------------------ ucapan
class Ucapan:
    """Satu kalimat yang diucapkan satu tokoh. t0, t1 = detik di file suara."""

    def __init__(self, suara, tokoh, t0, t1, teks, geser=0.0):
        self.s, self.tokoh, self.t0, self.t1, self.teks, self.geser = suara, tokoh, t0, t1, teks, geser
        self.suku = suku_kata(teks)
        self._tempatkan()

    # ---- menaruh suku kata di puncak energi
    def _tempatkan(self):
        s = self.s
        a, b = s.potong(self.t0, self.t1)
        e = s.energi[a:b]
        puncak_e = float(np.percentile(e, 95)) if len(e) else 1.0
        ambang = s.lantai + 0.14 * (puncak_e - s.lantai)
        self.ambang = ambang
        self.puncak_e = puncak_e
        bersuara = e > ambang
        # sebaran awal: rata menurut waktu bersuara, sedikit ditimbang energi
        massa = np.where(bersuara, 0.7 + 0.3 * (e - ambang) / max(1e-9, puncak_e - ambang), 0.0)
        kum = np.cumsum(massa)
        self._bersuara = (a, bersuara)
        n = len(self.suku)
        if n == 0 or kum[-1] <= 0:
            for su in self.suku:
                su["t"] = self.t0
            return
        # puncak energi (kandidat inti suku kata)
        puncak = [i for i in range(1, len(e) - 1) if e[i] >= e[i - 1] and e[i] > e[i + 1] and bersuara[i]]
        posisi = []
        for k in range(n):
            target = kum[-1] * (k + 0.5) / n
            posisi.append(int(np.searchsorted(kum, target)))
        dipakai = set()
        lalu = -1
        for k, p in enumerate(posisi):
            calon = [q for q in puncak if abs(q - p) <= 7 and q > lalu and q not in dipakai]
            if calon:
                q = max(calon, key=lambda q: e[q] - 0.004 * abs(q - p) * puncak_e)
                dipakai.add(q)
                p = q
            p = max(p, lalu + 4)
            posisi[k] = p
            lalu = p
        for su, p in zip(self.suku, posisi):
            su["i"] = a + p
            su["t"] = (a + p) * HOP
        # batas antar suku kata: titik energi terendah di antara dua inti
        for k, su in enumerate(self.suku):
            if k == 0:
                mulai = a + int(np.argmax(bersuara)) if bersuara.any() else su["i"] - 6
                su["mulai"] = min(mulai, su["i"] - 2)
            else:
                lalu_su = self.suku[k - 1]
                i0, i1 = lalu_su["i"], su["i"]
                seg = s.energi[i0:i1 + 1]
                su["mulai"] = i0 + int(np.argmin(seg)) if len(seg) > 2 else (i0 + i1) // 2
                lalu_su["selesai"] = su["mulai"]
        akhir = self.suku[-1]
        ekor = np.where(bersuara[akhir["i"] - a:])[0]
        akhir["selesai"] = akhir["i"] + (int(ekor[-1]) if len(ekor) else 6) + 1

    # ---- bentuk mulut per waktu
    def _bentuk(self, t):
        s = self.s
        i = int(round(t / HOP))
        if i < 0 or i >= len(s.energi):
            return None
        su = None
        for x in self.suku:
            if x["mulai"] <= i < x["selesai"]:
                su = x
                break
        if su is None:
            return None
        e = s.energi[i]
        kuat = (e - self.ambang) / max(1e-9, self.puncak_e - self.ambang)
        dekat_awal = (i - su["mulai"]) * HOP
        sampai_akhir = (su["selesai"] - i) * HOP
        depan = su["depan"]
        if kuat < 0.06:
            if su["belakang"][-1:] in BIBIR and sampai_akhir < 0.06:
                return "rapat"
            # jeda pendek di tengah kalimat (konsonan k, t, d): mulut sedikit terbuka, bukan menutup
            a0, bs = self._bersuara
            j = i - a0
            dekat = bs[max(0, j - 7):j + 8]
            return "kecil" if dekat.any() and kuat > -0.5 else "diam"
        if dekat_awal < 0.045 and depan[-1:] in BIBIR:
            return "rapat"
        if dekat_awal < 0.045 and depan[-1:] in GIGI_BIBIR:
            return "f"
        if dekat_awal < 0.04 and depan[-1:] in BULAT:
            return "u"
        if su["belakang"][-1:] in BIBIR and sampai_akhir < 0.04:
            return "rapat"
        if s.desis[i] > 0.42 and (depan[-1:] in DESIS or su["belakang"][-1:] in DESIS):
            return "i"
        v = su["vokal"]
        if v in ("au",):
            v = "a" if (t - su["t"]) < 0.06 else "u"
        elif v in ("ai", "ei"):
            v = "a" if (t - su["t"]) < 0.06 else "i"
        elif v == "oi":
            v = "o" if (t - su["t"]) < 0.06 else "i"
        if v == "a":
            return "a" if kuat > 0.55 else ("a_kecil" if kuat > 0.22 else "kecil")
        if v == "o":
            return "o" if kuat > 0.4 else "u"
        if v == "e":
            return "e" if kuat > 0.3 else "i"
        if v == "i":
            return "i" if kuat > 0.15 else "kecil"
        if v == "u":
            return "u"
        return "kecil"

    def jadwal(self, fps=30, tutup="diam", maju=1):
        """[(frame, bentuk)] mulai dari frame awal kalimat sampai mulut kembali diam. Frame dihitung dari
        waktu video (waktu suara + geser), frame 1 = detik 0. maju = bentuk mulut muncul sekian frame lebih dulu
        dari suaranya (mata menangkap gambar sedikit lebih lambat dari telinga, jadi terasa pas)."""
        f0 = int(math.floor((self.t0 + self.geser) * fps)) + 1
        f1 = int(math.ceil((self.t1 + self.geser) * fps)) + 1
        mentah = []
        for f in range(f0, f1 + 1):
            t = (f - 1) / fps - self.geser
            # rata-rata kecil: bentuk dipilih di tengah frame
            b = self._bentuk(t + 0.5 / fps) or tutup
            mentah.append([f, b])
        # bentuk yang hanya 1 frame diganti tetangganya (mulut tidak berkedip)
        for k in range(1, len(mentah) - 1):
            if mentah[k][1] != mentah[k - 1][1] and mentah[k][1] != mentah[k + 1][1] and mentah[k][1] != "rapat":
                mentah[k][1] = mentah[k - 1][1]
        out = []
        for f, b in mentah:
            if not out or out[-1][1] != b:
                out.append((f - maju, b))
        if out and out[-1][1] != tutup:
            out.append((f1 + 1 - maju, tutup))
        return out

    def tekanan(self, fps=30, banyak=None):
        """Frame inti suku kata yang paling keras (untuk alis terangkat dan angguk kecil saat bicara)."""
        if not self.suku:
            return []
        ada = [(self.s.energi[su["i"]], su) for su in self.suku]
        ada.sort(key=lambda x: -x[0])
        banyak = banyak or max(1, len(self.suku) // 4)
        pilih = sorted(su["t"] for _, su in ada[:banyak])
        return [int(round((t + self.geser) * fps)) + 1 for t in pilih]

    def rentang_frame(self, fps=30):
        return (int(math.floor((self.t0 + self.geser) * fps)) + 1, int(math.ceil((self.t1 + self.geser) * fps)) + 1)
