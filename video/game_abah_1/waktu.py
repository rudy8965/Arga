"""Waktu tiap shot "Aku Terjebak di Game Buatan Abah Waktu Umur 12, Nyawaku Tinggal 3" bagian 1 (30 fps).

Panjang shot = jeda awal + panjang VO + jeda akhir, paling pendek 3,5 detik. VO per tokoh dari ElevenLabs:
narator dan Arga Angkasa, Kak Nayla Shamalia, Abah Dewasko, Bunda Dhea, suara game Shea Momogi (diberi gema).
vo/vo_kata.json menyimpan waktu tiap kata (dari ElevenLabs) untuk subtitle 1-3 kata.
"""
import json
from pathlib import Path

FPS = 30
FOLDER_VO = Path(__file__).resolve().parent / "vo"
VO_GABUNG = Path(__file__).resolve().parent / "vo.wav"

# (kode, penutur, teks VO) ; penutur None = narator Arga, "-" = tanpa suara
SHOT = [
    ("1", None, "Malam ini, aku dan keluargaku tersedot ke dalam game. Nyawa kami masing-masing cuma tiga."),
    ("2", None, "Gara-garanya kaset game tua di laci meja Abah, bertuliskan: jangan dimainkan."),
    ("3", "nayla", "Ga, tulisannya jelas. Jangan dimainkan."),
    ("4", "arga", "Justru itu, Kak. Aku jadi penasaran."),
    ("5", None, "Begitu kasetnya kupasang, TV menyala sendiri. Muncul tulisan: pemain ditemukan, empat."),
    ("6", "abah", "Siapa yang menyalakan konsol Abah?!"),
    ("7", None, "Terlambat. Cahaya dari layar menarik kami berempat."),
    ("8", None, "Waktu membuka mata, kami masih di ruang tamu. Tapi semuanya jadi kotak-kotak."),
    ("9", "bunda", "Ga... kenapa tangan Bunda kotak?"),
    ("10", None, "Di atas kepala kami melayang tiga hati merah."),
    ("11", "game", "Selamat datang. Selesaikan tujuh level, sebelum matahari terbit."),
    ("12", "abah", "Kalau tidak selesai?"),
    ("13", "game", "Kalian tinggal di sini. Selamanya."),
    ("14", None, "Level satu, Lantai Panas. Lantai ruang tamu berubah jadi lava."),
    ("15", "nayla", "Naik ke sofa! Cepat!"),
    ("16", None, "Kami melompat dari sofa, ke meja, ke rak sepatu yang melayang."),
    ("17", "abah", "Gampang! Dulu Abah juara lompat karung!"),
    ("18", None, "Abah jatuh. Satu hatinya pecah, dan Abah muncul lagi di bendera awal."),
    ("19", "abah", "Itu tadi pemanasan."),
    ("20", None, "Bunda justru sampai duluan di pintu keluar. Di sampingnya ada papan kayu kecil."),
    ("21", None, "Tulisannya: Level ini dibuat oleh Abah, umur dua belas tahun."),
    ("22", "arga", "Abah... ini game buatan Abah?"),
    ("akhir", "-", ""),
]
LAMA_KHUSUS = {"akhir": 3.0}
JEDA_AWAL = 0.35
JEDA_AKHIR = {"6": 0.9, "7": 1.2, "13": 1.4, "15": 0.8, "18": 0.8, "19": 1.0, "21": 1.2, "22": 2.2}
MIN_SHOT = 3.5

KATA = json.loads((FOLDER_VO / "vo_kata.json").read_text()) if (FOLDER_VO / "vo_kata.json").exists() else {}


def _lama(kode, teks):
    if kode in LAMA_KHUSUS:
        return LAMA_KHUSUS[kode]
    d = KATA[kode]["durasi"] if kode in KATA else len(teks.split()) / 2.5 + 0.3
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
    """Detik video saat VO kalimat ini mulai."""
    return detik(S[kode][0]) + JEDA_AWAL


def potongan_subtitle(maks_kata=3, maks_huruf=16):
    """[(f0, f1, teks, penutur)]: subtitle 1-3 kata mengikuti waktu kata VO. penutur None = narator."""
    hasil = []
    for k, p, t in SHOT:
        if k not in KATA:
            continue
        kata = KATA[k]["kata"]
        t0 = mulai_vo(k)
        i = 0
        while i < len(kata):
            grup = [kata[i]]
            while len(grup) < maks_kata and i + len(grup) < len(kata):
                if grup[-1]["text"].rstrip().endswith((".", ",", "?", "!", "...", ":")):
                    break
                if len(" ".join(w["text"] for w in grup + [kata[i + len(grup)]])) > maks_huruf:
                    break
                grup.append(kata[i + len(grup)])
            f0 = int(round((t0 + grup[0]["start"]) * FPS)) + 1
            f1 = int(round((t0 + grup[-1]["end"]) * FPS)) + 1
            teks = " ".join(w["text"] for w in grup).rstrip(",.:")
            hasil.append([f0, min(f1, S[k][1]), teks, p, S[k][1]])
            i += len(grup)
    for j, h in enumerate(hasil):
        nxt = hasil[j + 1][0] - 1 if j + 1 < len(hasil) else h[1] + 18
        h[1] = min(max(h[1], min(nxt, h[1] + 18)), h[4])
    return [tuple(h[:4]) for h in hasil]
