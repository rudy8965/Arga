"""Jadwal wajah Aku Cuma Pembawa Tombak: ekspresi per shot, kedip otomatis (hanya suara narator, mulut diam)."""
import json
from pathlib import Path
from mesin_game.wajah_game import Jadwal

D = Path(__file__).parent
SHOT = json.loads((D / "shot.json").read_text())
F = {s[3]: (s[1], s[2]) for s in SHOT}
AKHIR = SHOT[-1][2]
EKS = {
    "arga": {"b05": "netral", "b11": "netral", "b12": "netral", "b14": "sedih", "b15": "sedih", "b16": "sedih", "s03": "sedih", "b17": "kaget", "b18": "sedih",
             "s05": "marah", "s06": "marah", "s20": "kaget", "b21": "marah", "s21": "marah", "s22": "marah", "s24": "kaget", "s25": "kaget", "s29": "kaget", "s30": "sedih",
             "s35": "marah", "s36": "marah", "b22": "sedih", "s43": "netral", "b23": "kaget", "s42": "sedih", "s47": "senang"},
    "wira": {"b15": "senang", "b16": "senang", "s03": "netral", "s16": "kaget", "s17": "sedih", "s43": "sedih", "b23": "sedih"},
    "petani": {"b01": "senang", "b02": "senang"}, "nelayan": {"b01": "senang", "b03": "senang"}, "pandai": {"b04": "marah"},
    "anak1": {"b05": "netral", "b08": "kaget", "b09": "senang"}, "anak2": {"b05": "netral", "b08": "kaget", "b10": "senang"},
}
NAMA = {"arga": "arga", "wira": "pakrt", "petani": "busri", "nelayan": "dodi", "pandai": "buwati", "anak1": "dodi", "anak2": "lala"}


def jadwal():
    j = {}
    for i, (id_, nama) in enumerate(NAMA.items()):
        jd = Jadwal(1, AKHIR, "netral", 31 + i)
        for k, e in sorted(EKS[id_].items(), key=lambda x: F.get(x[0], (10**9,))[0]):
            if k in F: jd.ekspresi(F[k][0], e)
        j[id_] = (nama, jd)
    return j
