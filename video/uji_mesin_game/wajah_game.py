"""Jadwal wajah klip uji mesin game: ekspresi, kedip otomatis, mulut ikut suara."""
from mesin_game.wajah_game import Jadwal
from . import waktu as W


def jadwal():
    j = {n: Jadwal(1, W.AKHIR, e, s) for n, e, s in (("arga", "senang", 4), ("bunda", "netral", 5), ("nayla", "netral", 6), ("abah", "netral", 7))}
    j["arga"].ekspresi(50, "kaget"); j["arga"].ekspresi(102, "sedih"); j["arga"].ekspresi(230, "senang")
    j["nayla"].ekspresi(30, "kaget"); j["nayla"].ekspresi(100, "senang")
    j["bunda"].ekspresi(162, "senang"); j["abah"].ekspresi(210, "senang")
    for f0, file, siapa, teks in W.UCAPAN:
        j[siapa].bicara(W.VO / file, f0, teks)
    return j
