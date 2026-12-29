"""Jadwal wajah Hewan Penjagaku Cuma Sebutir Batu: ekspresi per shot, kedip otomatis (hanya suara narator, mulut diam)."""
from mesin_game.wajah_game import Jadwal
from . import waktu as W

F = {k: (a, b) for k, a, b in W.SHOT}
TOKOH = {"arga": "arga", "raka": "dodi", "lala": "lala", "dodi": "dodi", "kakek": "pakrt",
         "w1": "buwati", "w2": "busri", "w3": "nenek", "w4": "lala", "w5": "dodi", "w6": "buwati", "arga_k": "arga"}


def jadwal():
    j = {id_: (n, Jadwal(1, W.AKHIR, "netral", 51 + i)) for i, (id_, n) in enumerate(TOKOH.items())}
    E = lambda id_, k, e, d=0: j[id_][1].ekspresi(F[k][0] + d, e)
    for w in ("w1", "w2", "w3", "w4", "w5", "w6"): E(w, "s01", "senang"); E(w, "s13", "kaget"); E(w, "s14", "senang"); E(w, "s52", "senang")
    for x in ("raka", "lala", "dodi"): E(x, "s01", "senang"); E(x, "s13", "kaget"); E(x, "s14", "senang"); E(x, "s29", "marah"); E(x, "s35", "sedih"); E(x, "s37", "kaget"); E(x, "s45", "kaget"); E(x, "s50", "senang")
    E("raka", "s15", "senang")
    E("arga", "s07", "kaget"); E("arga", "s09", "netral"); E("arga", "s11", "kaget"); E("arga", "s13", "sedih"); E("arga", "s16", "sedih")
    E("arga_k", "s18", "sedih")
    E("kakek", "s21", "senang"); E("arga", "s21", "sedih"); E("arga", "s22", "netral"); E("arga", "s23", "sedih"); E("arga", "s24", "netral")
    E("arga", "s25", "kaget"); E("arga", "s38", "sedih"); E("arga", "s40", "marah"); E("arga", "s42", "marah"); E("arga", "s45", "kaget"); E("arga", "s47", "senang"); E("arga", "s51", "senang")
    return j
