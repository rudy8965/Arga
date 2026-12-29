"""Jadwal wajah Aku Lahir Tanpa Sihir: ekspresi per shot, kedip otomatis (hanya suara narator, mulut diam)."""
from mesin_game.wajah_game import Jadwal
from . import waktu as W

F = {k: (a, b) for k, a, b in W.SHOT}
TOKOH = {"arga": "arga", "abah": "abah", "bunda": "bunda", "nayla": "nayla",
         "w_pakrt": "pakrt", "w_busri": "busri", "w_buwati": "buwati", "w_nenek": "nenek", "w_dodi": "dodi", "w_beku": "busri",
         "abah_r": "abah", "bunda_r": "bunda", "nayla_r": "nayla", "lala_r": "lala",
         "m0": "dodi", "m1": "lala", "m2": "dodi", "m3": "lala", "m4": "dodi", "arga_k": "arga"}


def jadwal():
    j = {id_: (n, Jadwal(1, W.AKHIR, "netral", 31 + i)) for i, (id_, n) in enumerate(TOKOH.items())}
    E = lambda id_, k, e, d=0: j[id_][1].ekspresi(F[k][0] + d, e)
    for w in ("w_pakrt", "w_busri", "w_buwati", "w_nenek", "w_dodi"): E(w, "s01", "senang"); E(w, "s16", "kaget"); E(w, "s21", "marah")
    E("abah_r", "s03", "senang"); E("abah_r", "s06", "sedih"); E("bunda_r", "s04", "senang"); E("bunda_r", "s06", "sedih"); E("nayla_r", "s06", "sedih")
    E("lala_r", "s04", "sedih"); E("lala_r", "s04", "senang", 45)
    E("nayla", "s05", "marah"); E("nayla", "s27", "marah")
    E("arga", "s07", "netral"); E("arga", "s08", "kaget"); E("arga", "s09", "sedih"); E("arga", "s13", "sedih"); E("arga", "s15", "sedih")
    for i in range(5): E(f"m{i}", "s11", "senang"); E(f"m{i}", "s12", "netral"); E(f"m{i}", "s46", "senang")
    E("arga_k", "s10", "sedih"); E("arga_k", "s46", "senang")
    E("abah", "s13", "netral"); E("abah", "s14", "senang"); E("abah", "s23", "marah"); E("abah", "s24", "kaget")
    E("bunda", "s25", "marah"); E("bunda", "s26", "kaget")
    for x in ("abah", "bunda", "nayla"): E(x, "s31", "sedih"); E(x, "s36", "senang"); E(x, "s45", "senang")
    E("arga", "s31", "kaget"); E("arga", "s33", "sedih"); E("arga", "s34", "marah"); E("arga", "s35", "marah"); E("arga", "s40", "kaget"); E("arga", "s41", "senang", 0)
    E("arga", "s43", "marah"); E("arga", "s45", "senang")
    return j
