"""Waktu tiap shot Lomba Masak bagian 2 (30 fps).

Kalau vo/vo_kata.json sudah ada (VO per tokoh ElevenLabs), panjang shot = jeda awal + panjang VO + jeda akhir, paling
pendek 4 detik. Sebelum VO jadi (untuk still), panjang diperkirakan dari jumlah kata.
Narator dan Arga: Angkasa. Kak Nayla: Shamalia. Abah: Dewasko. Bunda: Dhea.
"""
import json
from pathlib import Path

FPS = 30
FOLDER_VO = Path(__file__).resolve().parent / "vo"
VO_GABUNG = Path(__file__).resolve().parent / "vo.wav"

# (kode, penutur, teks VO) ; penutur None = narator Arga, "-" = tanpa suara
SHOT = [
    ("1", None, "Tiga hari sebelum lomba, aku masih belum tahu kapan aku menulis formulir itu."),
    ("2", None, "Jadi aku memutuskan latihan dulu, sambil menyelidiki."),
    ("3", "abah", "Latihan pertama: telur ceplok. Paling gampang."),
    ("4", None, "Telurnya menempel di wajan. Abah tetap memakannya. Abah tersedak."),
    ("5", "nayla", "Latihan kedua: nasi goreng. Garamnya sedikit saja."),
    ("6", "abah", "Ini nasi goreng atau air laut, Ga?"),
    ("7", None, "Di tengah latihan, aku teringat koin lima ratusan itu."),
    ("8", None, "Dulu aku punya celengan ayam, isinya cuma koin lima ratusan."),
    ("9", "bunda", "Celenganmu? Bunda simpan di gudang, di kardus barang-barangmu waktu SD."),
    ("10", "bunda", "Minggu lalu Kak Nayla yang membereskan gudang."),
    ("11", None, "Aku menatap Kak Nayla. Kak Nayla tiba-tiba sibuk mencuci piring yang sudah bersih."),
    ("12", "nayla", "Aku cuma beres-beres. Nggak buka apa-apa."),
    ("13", None, "Malam itu aku menyelinap ke gudang."),
    ("14", None, "Kardus bertuliskan Barang Arga SD sudah terbuka."),
    ("15", None, "Celengan ayamku ada di dalamnya. Lubang bawahnya terbuka, dan isinya kosong."),
    ("16", None, "Di bawah celengan, ada buku tulis kelas dua."),
    ("17", None, "Satu halamannya sobek rapi, tepat di tengah."),
    ("18", None, "Lalu aku menemukan sebuah amplop cokelat."),
    ("19", None, "Di depannya tertulis, dengan huruf R terbalik: Dibuka tujuh tahun lagi."),
    ("20", None, "Amplop itu sudah dibuka."),
    ("21", None, "Dan isinya hilang."),
    ("22", "nayla", "Kamu nyari ini, Ga?"),
    ("akhir", "-", ""),
]
LAMA_KHUSUS = {"akhir": 3.0}
JEDA_AWAL = 0.35
JEDA_AKHIR = {"4": 1.0, "6": 1.0, "12": 1.0, "21": 1.4, "22": 1.6}
MIN_SHOT = 4.0

KATA = json.loads((FOLDER_VO / "vo_kata.json").read_text()) if (FOLDER_VO / "vo_kata.json").exists() else {}


def _lama(kode, teks):
    if kode in LAMA_KHUSUS:
        return LAMA_KHUSUS[kode]
    if kode in KATA:
        d = KATA[kode]["durasi"]
    else:
        d = len(teks.split()) / 2.5 + 0.3
    return max(MIN_SHOT, JEDA_AWAL + d + JEDA_AKHIR.get(kode, 0.6))


S = {}
_f = 1
for _k, _p, _t in SHOT:
    _n = int(round(_lama(_k, _t) * FPS))
    S[_k] = (_f, _f + _n - 1)
    _f += _n
AKHIR = _f - 1
PENUTUR = {k: p for k, p, _ in SHOT}
TEKS = {k: t for k, _, t in SHOT}
PUDAR0 = S["akhir"][0]
PUDAR1 = PUDAR0 + 20


def detik(f):
    return (f - 1) / FPS


def mulai_vo(kode):
    return S[kode][0] + int(round(JEDA_AWAL * FPS))


def _ucapan():
    """(tokoh, frame mulai, frame selesai, teks) untuk tokoh yang bicara di layar (mulut sinkron)."""
    hasil = []
    for k, p, t in SHOT:
        if p in (None, "-") or k not in KATA:
            continue
        m = mulai_vo(k)
        hasil.append((p, m, m + int(round(KATA[k]["durasi"] * FPS)), t))
    return hasil


UCAPAN = _ucapan()


def potongan_subtitle(maks_kata=3):
    """Subtitle 1-3 kata dari waktu tiap kata VO: (frame mulai, frame selesai, teks, penutur)."""
    hasil = []
    for k, p, t in SHOT:
        if k not in KATA:
            continue
        m = mulai_vo(k)
        kata = [w for w in KATA[k]["kata"] if w.get("type", "word") == "word"]
        akhir_shot = S[k][1]
        for i in range(0, len(kata), maks_kata):
            g = kata[i:i + maks_kata]
            f0 = m + int(round(g[0]["start"] * FPS))
            f1 = m + int(round(g[-1]["end"] * FPS)) + 4
            if i + maks_kata < len(kata):
                f1 = min(f1, m + int(round(kata[i + maks_kata]["start"] * FPS)))
            hasil.append((f0, min(f1, akhir_shot), " ".join(w["text"] for w in g), p))
    return hasil


def tengah(kode, x=0.6):
    f0, f1 = S[kode]
    return int(f0 + (f1 - f0) * x)
