"""Waktu tiap shot Lomba Masak bagian 1 (30 fps).

Sementara: durasi diperkirakan dari jumlah kata (2,6 kata per detik + jeda), minimal 3,6 detik, supaya still
dan pratinjau bisa dibuat sebelum VO jadi. Setelah VO per tokoh jadi, angka diganti dari transkrip VO.
"""
FPS = 30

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
LAMA_KHUSUS = {"2": 2.6, "akhir": 2.5, "9": 3.8, "22": 4.0}


def _lama(kode, teks):
    if kode in LAMA_KHUSUS:
        return LAMA_KHUSUS[kode]
    return max(3.6, len(teks.split()) / 2.6 + 0.8)


S = {}
_f = 1
for _k, _p, _t in SHOT:
    _n = int(round(_lama(_k, _t) * FPS))
    S[_k] = (_f, _f + _n - 1)
    _f += _n
AKHIR = _f - 1
PENUTUR = {k: p for k, p, _ in SHOT}
TEKS = {k: t for k, _, t in SHOT}


def tengah(kode, x=0.6):
    f0, f1 = S[kode]
    return int(f0 + (f1 - f0) * x)
