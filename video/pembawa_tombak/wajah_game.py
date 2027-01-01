"""Jadwal wajah Aku Cuma Pembawa Tombak: ekspresi per shot, kedip otomatis (hanya suara narator, mulut diam)."""
import json
from pathlib import Path
from mesin_game.wajah_game import Jadwal

D = Path(__file__).parent
SHOT = json.loads((D / "shot.json").read_text())
F = {k: (a, b) for k, a, b in SHOT}
AKHIR = SHOT[-1][2]
EKS = {
    "arga": {"s01": "netral", "s02": "sedih", "s04": "netral", "s05": "marah", "s06": "marah", "s07": "netral", "s13": "kaget",
             "s18": "kaget", "s20": "kaget", "s21": "marah", "s22": "marah", "s24": "kaget", "s25": "kaget", "s26": "marah", "s28": "sedih",
             "s29": "kaget", "s30": "sedih", "s34": "marah", "s35": "marah", "s36": "marah", "s38": "kaget", "s40": "netral", "s42": "sedih",
             "s43": "netral", "s44": "kaget", "s45": "senang", "s46": "senang", "s47": "senang"},
    "wira": {"s03": "senang", "s12": "marah", "s13": "marah", "s16": "kaget", "s17": "sedih", "s43": "sedih", "s44": "senang", "s45": "senang", "s46": "senang"},
}
NAMA = {"arga": "arga", "wira": "pakrt"}


def jadwal():
    j = {}
    for i, (id_, nama) in enumerate(NAMA.items()):
        jd = Jadwal(1, AKHIR, "netral", 31 + i)
        for k, e in EKS[id_].items(): jd.ekspresi(F[k][0], e)
        j[id_] = (nama, jd)
    return j
