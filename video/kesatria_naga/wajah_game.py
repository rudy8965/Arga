"""Jadwal wajah Kesatria Naga Terkecil: ekspresi per shot, kedip otomatis (hanya suara narator, mulut diam)."""
from mesin_game.wajah_game import Jadwal
from . import waktu as W

F = {k: (a, b) for k, a, b in W.SHOT}
TOKOH = {"raka": "dodi", "bayu": "abah", "k1": "arga", "k2": "pakrt", "k3": "nayla", "k4": "lala", "k5": "busri", "ratu": "buwati"}


def jadwal():
    j = {id_: (n, Jadwal(1, W.AKHIR, "netral", 31 + i)) for i, (id_, n) in enumerate(TOKOH.items())}
    E = lambda id_, k, e, d=0: j[id_][1].ekspresi(F[k][0] + d, e)
    KS = ("bayu", "k1", "k2", "k3", "k4", "k5")
    for x in KS:
        E(x, "s02", "netral"); E(x, "s07", "netral"); E(x, "s11", "senang"); E(x, "s12", "netral"); E(x, "s18", "marah"); E(x, "s21", "kaget")
        E(x, "s23", "kaget"); E(x, "s43", "netral"); E(x, "s44", "sedih"); E(x, "s45", "netral"); E(x, "s46", "senang")
    E("raka", "s02", "netral"); E("raka", "s08", "netral"); E("raka", "s09", "senang"); E("raka", "s10", "sedih"); E("raka", "s11", "sedih")
    E("raka", "s25", "sedih"); E("raka", "s26", "sedih"); E("raka", "s27", "kaget"); E("raka", "s31", "marah"); E("raka", "s36", "marah"); E("raka", "s42", "senang")
    E("raka", "s45", "kaget"); E("raka", "s45", "senang", 60); E("raka", "s46", "senang"); E("raka", "s48", "senang")
    E("bayu", "s05", "netral"); E("bayu", "s06", "senang"); E("bayu", "s24", "kaget"); E("bayu", "s45", "senang", 40)
    E("ratu", "s13", "marah"); E("ratu", "s15", "marah"); E("ratu", "s16", "marah"); E("ratu", "s29", "marah"); E("ratu", "s38", "kaget"); E("ratu", "s41", "kaget")
    return j
