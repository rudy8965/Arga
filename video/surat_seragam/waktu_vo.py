# Waktu tiap kalimat di VO (detik), dari transkrip otomatis faster-whisper (model medium, waktu per kata)
# atas VO kedua Xb (20 Des 2026), lihat transkrip_vo.json. VO berakhir di kalimat 28 (permintaan Xb).
# Catatan: di rekaman ini tidak terdengar "kataku" (kalimat 11) dan "goda Kak Nayla" (kalimat 24).
KALIMAT = {
    1: (0.00, 2.94),    # Minggu lalu, seragam sekolahku robek kena paku.
    2: (3.36, 8.14),    # Jadi Bunda memberiku seragam lama Abah dari lemari. Dulu, sekolah kami sama.
    3: (8.54, 10.84),   # Pagi ini, Bunda mencuci seragam itu.
    4: (11.22, 15.02),  # Dari saku dadanya, jatuh selembar kertas kecil yang terlipat empat.
    5: (15.28, 16.00),  # Bunda membukanya.
    6: (16.50, 21.34),  # Lalu Bunda memanggil ... "Arga, sini sebentar."
    7: (21.68, 24.96),  # Aku tahu, suara tenang Bunda itu yang paling berbahaya.
    8: (25.34, 28.18),  # Kak Nayla ikut datang, seperti mencium ada berita besar.
    9: (28.22, 34.22),  # Bunda mengangkat kertas itu. Di atasnya tertulis: "Untuk gadis ..."
    10: (34.36, 37.30),  # Kak Nayla menutup mulut. "Arga punya pacar!"
    11: (37.46, 38.34),  # "Bukan punyaku!"
    12: (38.52, 41.36),  # Kak Nayla merebut kertas itu dan membacanya keras-keras.
    13: (41.48, 45.78),  # "Kalau kamu mau, tunggu aku di bawah pohon jambu, sepulang sekolah."
    14: (45.88, 49.42),  # Kak Nayla menahan tawa. Aku ingin menghilang ke dalam mesin cuci.
    15: (49.64, 52.10),  # Lalu Bunda menunjuk tulisan kecil di pojok kertas.
    16: (52.40, 55.72),  # Ada tahunnya: 1998.
    17: (56.10, 57.28),  # Kami bertiga terdiam.
    18: (57.28, 59.60),  # Tahun itu, aku belum lahir.
    19: (59.80, 63.66),  # Pelan-pelan, Bunda tersenyum. Dulu, Bunda juga berkepang dua.
    20: (64.00, 68.72),  # Pipinya memerah. "Jadi ini surat dari Abah... untuk Bunda."
    21: (68.80, 72.56),  # Tepat saat itu, pintu depan terbuka. Abah pulang dari pasar.
    22: (72.84, 74.62),  # Abah melihat kertas di tangan Bunda.
    23: (74.78, 77.72),  # Kantong belanjanya jatuh. Tomat menggelinding ke kaki kami.
    24: (78.04, 79.86),  # "Abah romantis juga ya, dulu,"
    25: (80.10, 83.16),  # Tapi Abah tidak tersenyum. Abah menelan ludah.
    26: (83.32, 86.44),  # Bunda membaca suratnya sekali lagi, lalu menatap Abah.
    27: (86.44, 90.06),  # "Tapi Bah... kok surat ini tidak pernah sampai ke Bunda?"
    28: (90.34, 92.80),  # Abah membuka mulut. Lalu menutupnya lagi.
}

# Titik waktu di dalam kalimat (detik), dari waktu per kata
TITIK = {
    "dulu_2": 6.62,           # "Dulu, sekolah kami sama."
    "jatuh_4": 12.58,         # "jatuh selembar kertas"
    "kutip_6": 19.62,         # "Arga, sini sebentar."
    "atasnya_9": 30.38,       # "Di atasnya tertulis"
    "kutip_10": 35.72,        # "Arga punya pacar!"
    "mesin_14": 47.50,        # "Aku ingin menghilang ke dalam mesin cuci."
    "kepang_19": 61.82,       # "Dulu, Bunda juga berkepang dua."
    "kutip_20": 65.26,        # "Jadi ini surat dari Abah..."
    "abah_21": 71.36,         # "Abah pulang dari pasar."
    "jatuh_23": 75.48,        # "Kantong belanjanya jatuh."
    "tomat_23": 76.20,        # "Tomat menggelinding ke kaki kami."
    "ludah_25": 81.92,        # "Abah menelan ludah."
    "menatap_26": 85.40,      # "lalu menatap Abah."
    "tutup_28": 91.66,        # "Lalu menutupnya lagi."
}
