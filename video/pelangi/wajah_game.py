"""Jadwal wajah Aku Harus Mengumpulkan 7 Warna Pelangi: ekspresi per shot, kedip otomatis (hanya suara narator, mulut diam)."""
from mesin_game.wajah_game import Jadwal
from . import waktu as W

F = {k: (a, b) for k, a, b in W.SHOT}
TOKOH = {"arga": "arga", "raka": "dodi", "lala": "lala", "dodi": "dodi", "wali": "pakrt",
         "w1": "buwati", "w2": "busri", "w3": "nenek", "w4": "lala"}


def jadwal():
    j = {id_: (n, Jadwal(1, W.AKHIR, "netral", 61 + i)) for i, (id_, n) in enumerate(TOKOH.items())}
    E = lambda id_, k, e, d=0: j[id_][1].ekspresi(F[k][0] + d, e)
    for x in ("raka", "lala", "dodi", "w1", "w2", "w3", "w4"):
        E(x, "s01", "senang"); E(x, "s03", "kaget"); E(x, "s06", "sedih"); E(x, "s09", "sedih"); E(x, "s10", "kaget"); E(x, "s47", "kaget"); E(x, "s48", "senang")
    E("wali", "s07", "sedih"); E("wali", "s09", "sedih"); E("wali", "s10", "kaget")
    for k, e in [("s01", "senang"), ("s09", "kaget"), ("s10", "senang"), ("s13", "senang"), ("s14", "netral"), ("s15", "senang"), ("s18", "kaget"),
                 ("s19", "senang"), ("s20", "kaget"), ("s21", "senang"), ("s23", "netral"), ("s24", "senang"), ("s25", "kaget"), ("s26", "senang"),
                 ("s28", "netral"), ("s31", "senang"), ("s32", "sedih"), ("s34", "kaget"), ("s36", "sedih"), ("s38", "sedih"), ("s39", "netral"),
                 ("s40", "senang"), ("s45", "kaget"), ("s46", "senang")]:
        E("arga", k, e)
    return j
