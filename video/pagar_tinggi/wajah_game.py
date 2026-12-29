"""Jadwal wajah Pagar Tinggi di Sekolah: ekspresi per shot, kedip otomatis (hanya suara narator, mulut diam)."""
from mesin_game.wajah_game import Jadwal
from . import waktu as W

F = {k: (a, b) for k, a, b in W.SHOT}
TOKOH = {"arga": "arga", "raka": "dodi", "dodi": "dodi", "b1": "arga", "b2": "dodi",
         "lala": "lala", "sari": "nayla", "g1": "nayla", "g2": "lala", "g3": "nayla", "kepsek": "buwati"}


def jadwal():
    j = {id_: (n, Jadwal(1, W.AKHIR, "netral", 71 + i)) for i, (id_, n) in enumerate(TOKOH.items())}
    E = lambda id_, k, e, d=0: j[id_][1].ekspresi(F[k][0] + d, e)
    ANAK = ("arga", "raka", "dodi", "b1", "b2", "lala", "sari", "g1", "g2", "g3")
    for x in ANAK:
        E(x, "s02", "netral"); E(x, "s07" if x in ANAK[:5] else "s09", "netral"); E(x, "s08", "senang"); E(x, "s10", "senang")
        E(x, "s16", "kaget"); E(x, "s21", "kaget"); E(x, "s22", "senang"); E(x, "s26", "senang"); E(x, "s28", "senang")
        E(x, "s31", "kaget"); E(x, "s34", "sedih"); E(x, "s35", "sedih"); E(x, "s36", "kaget"); E(x, "s40", "netral"); E(x, "s42", "netral")
        E(x, "s44", "senang"); E(x, "s48", "netral"); E(x, "s51", "senang"); E(x, "s54", "netral"); E(x, "s55", "senang"); E(x, "s56", "senang")
    E("dodi", "s13", "senang"); E("dodi", "s14", "kaget"); E("raka", "s11", "netral"); E("sari", "s11", "senang")
    E("lala", "s20", "senang"); E("sari", "s27", "senang"); E("raka", "s29", "sedih"); E("raka", "s37", "sedih")
    E("arga", "s38", "netral"); E("arga", "s39", "senang"); E("lala", "s41", "netral"); E("lala", "s45", "senang"); E("raka", "s46", "kaget")
    E("raka", "s47", "senang"); E("g3", "s50", "kaget"); E("g3", "s50", "senang", 70)
    E("kepsek", "s52", "kaget"); E("kepsek", "s53", "netral"); E("kepsek", "s53", "senang", 45); E("kepsek", "s54", "senang")
    return j
