"""Jadwal wajah Raja Kegelapan bagian 1: ekspresi per shot, kedip otomatis. Mulut menyusul setelah VO ada."""
from mesin_game.wajah_game import Jadwal
from . import waktu as W

F = {k: (a, b) for k, a, b, _ in W.SHOT}

# id tokoh -> nama resep tubuh (bentuk sama, baju baru di adegan_game.js)
TOKOH = {
    "arga_kamar": "arga",
    "arga": "arga", "abah": "abah", "bunda": "bunda", "nayla": "nayla",
    "arga_b": "arga", "abah_b": "abah", "bunda_b": "bunda", "nayla_b": "nayla",
    "prajurit": "pakrt", "w_busri": "busri", "w_buwati": "buwati", "w_lala": "lala", "w_nenek": "nenek", "w_dodi": "dodi",
}


def jadwal():
    j = {}
    for i, (id_, nama) in enumerate(TOKOH.items()):
        j[id_] = (nama, Jadwal(1, W.AKHIR, "netral", 11 + i))
    J = lambda k: j[k][1]
    J("arga_kamar").ekspresi(F["k2a"][0] + 30, "kaget")
    for w in ("w_busri", "w_buwati", "w_lala", "w_nenek", "w_dodi"): J(w).ekspresi(F["k3b"][0], "kaget")
    J("prajurit").ekspresi(1, "kaget")
    J("abah_b").ekspresi(F["k7b"][0], "kaget"); J("abah_b").ekspresi(F["k8"][0], "sedih"); J("abah_b").ekspresi(F["k9a"][0], "netral")
    J("arga_b").ekspresi(F["k7b"][0], "kaget"); J("arga_b").ekspresi(F["k9b"][0], "senang")
    J("bunda_b").ekspresi(F["k8"][0], "sedih"); J("bunda_b").ekspresi(F["k10a"][0], "netral")
    J("nayla_b").ekspresi(F["k10b"][0], "marah"); J("nayla_b").ekspresi(F["k11"][0] + 40, "senang")
    for k in ("arga", "abah", "bunda", "nayla"): J(k).ekspresi(F["k12"][0], "marah"); J(k).ekspresi(F["k13b"][0], "kaget")
    return j
