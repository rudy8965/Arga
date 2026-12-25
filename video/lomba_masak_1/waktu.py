"""Waktu tiap shot Lomba Masak bagian 1 (30 fps), dari VO per tokoh (ElevenLabs, 25 Des 2026).

Tiap baris VO ada di vo/vo_NN.mp3, dengan waktu tiap kata di vo/vo_kata.json (dari ElevenLabs).
Satu shot = jeda awal 0,35 detik + panjang VO + jeda akhir, paling pendek 4 detik (panduan: shot ditahan 4-7 detik).
Narator dan Arga: suara Angkasa. Pak RT: Si Ulik. Bu Wati: Putri Maharani. Kak Nayla: Shamalia. Abah: Dewasko.
Bunda: Dhea.
"""
import json
from pathlib import Path

FPS = 30
FOLDER_VO = Path(__file__).resolve().parent / "vo"
VO_GABUNG = Path(__file__).resolve().parent / "vo.wav"

# (kode, penutur, teks VO) ; penutur None = narator Arga, "-" = tanpa suara
SHOT = [
    ("1", None, "Pagi ini, namaku tertempel di papan pos ronda, peserta nomor 7 lomba masak malam tahun baru."),
    ("2", "-", ""),
    ("3", None, "Masalahnya, aku masak mi instan saja gosong."),
    ("4", "pak_rt", "Selamat, Arga! Hadiah juara satunya kompor gas dua tungku!"),
    ("5", "arga", "Pak, saya nggak pernah daftar."),
    ("6", "pak_rt", "Formulirnya masuk kotak surat pos ronda. Lengkap dengan biaya pendaftarannya."),
    ("7", None, "Biayanya lima belas ribu, dibayar pakai tiga puluh koin lima ratusan."),
    ("8", "bu_wati", "Wah, saingan baru. Masak apa nanti, Dik?"),
    ("9", "arga", "Masak... air, Bu."),
    ("10", None, "Pendaftarnya pasti orang rumah. Tersangka pertama, Kak Nayla."),
    ("11", "nayla", "Aku? Kalau aku yang daftarin, aku pasti nunggu di dapur sambil bawa kamera."),
    ("12", None, "Masuk akal. Tersangka kedua, Abah."),
    ("13", "abah", "Abah juga baru tahu. Tapi Abah siap jadi pencicip. Asal jangan mi gosong lagi."),
    ("14", None, "Tersangka ketiga, Bunda. Tapi Bunda sedang sibuk menyalakan kompor."),
    ("15", None, "Kompor Bunda tinggal satu tungku yang mau menyala, itu pun harus dipancing korek."),
    ("16", "bunda", "Ikut saja, Ga. Siapa tahu kamu berbakat."),
    ("17", None, "Aku kembali ke pos ronda dan minta melihat formulirnya."),
    ("18", "pak_rt", "Nih. Tulisannya lucu, kayak tulisan anak kecil."),
    ("19", None, "Hurufnya besar-besar, huruf R-nya terbalik."),
    ("20", None, "Dan di pojok kanan bawah, ada gambar bintang kecil."),
    ("21", None, "Dulu, aku selalu menggambar bintang di semua tugasku."),
    ("22", "arga", "Ini... tulisanku sendiri."),
    ("23", None, "Padahal aku yakin, aku tidak pernah menulisnya."),
    ("akhir", "-", ""),
]
LAMA_KHUSUS = {"2": 2.6, "akhir": 3.0}
JEDA_AWAL = 0.35
JEDA_AKHIR = {"22": 1.4, "23": 1.2, "9": 1.0}   # jeda lucu atau tegang setelah kalimat
MIN_SHOT = 4.0

KATA = json.loads((FOLDER_VO / "vo_kata.json").read_text()) if (FOLDER_VO / "vo_kata.json").exists() else {}


def _lama(kode):
    if kode in LAMA_KHUSUS:
        return LAMA_KHUSUS[kode]
    d = KATA[kode]["durasi"]
    return max(MIN_SHOT, JEDA_AWAL + d + JEDA_AKHIR.get(kode, 0.6))


S = {}
_f = 1
for _k, _p, _t in SHOT:
    _n = int(round(_lama(_k) * FPS))
    S[_k] = (_f, _f + _n - 1)
    _f += _n
AKHIR = _f - 1
PENUTUR = {k: p for k, p, _ in SHOT}
TEKS = {k: t for k, _, t in SHOT}
# akhir: gambar memudar ke hitam lalu tulisan Bersambung
PUDAR0 = S["akhir"][0]
PUDAR1 = S["akhir"][0] + 20


def detik(f):
    return (f - 1) / FPS


def mulai_vo(kode):
    """Detik video saat VO kalimat ini mulai."""
    return detik(S[kode][0]) + JEDA_AWAL


# ucapan tokoh di layar (untuk mulut sinkron): (siapa, t0, t1, teks) dalam detik video
UCAPAN = [(p, mulai_vo(k), mulai_vo(k) + KATA[k]["durasi"], t) for k, p, t in SHOT if p not in (None, "-") and k in KATA]


def potongan_subtitle(maks_kata=3):
    """[(f0, f1, teks, penutur)]: subtitle 1-3 kata mengikuti waktu kata VO. penutur None = narator."""
    hasil = []
    for k, p, t in SHOT:
        if k not in KATA:
            continue
        kata = [w for w in KATA[k]["kata"] if w.get("type", "word") == "word"]
        t0 = mulai_vo(k)
        i = 0
        while i < len(kata):
            grup = [kata[i]]
            while len(grup) < maks_kata and i + len(grup) < len(kata):
                if grup[-1]["text"].rstrip().endswith((".", ",", "?", "!", "...")):
                    break
                grup.append(kata[i + len(grup)])
            f0 = int(round((t0 + grup[0]["start"]) * FPS)) + 1
            f1 = int(round((t0 + grup[-1]["end"]) * FPS)) + 1
            teks = " ".join(w["text"] for w in grup).rstrip(",.")
            hasil.append([f0, min(f1, S[k][1]), teks, None if p is None else p, S[k][1]])
            i += len(grup)
    # tiap potongan bertahan sampai potongan berikutnya (paling lama 0,6 detik setelah kata terakhir), tidak lewat shot
    for j, h in enumerate(hasil):
        nxt = hasil[j + 1][0] - 1 if j + 1 < len(hasil) else h[1] + 18
        h[1] = min(max(h[1], min(nxt, h[1] + 18)), h[4])
    return [tuple(h[:4]) for h in hasil]


def tengah(kode, x=0.6):
    f0, f1 = S[kode]
    return int(f0 + (f1 - f0) * x)
