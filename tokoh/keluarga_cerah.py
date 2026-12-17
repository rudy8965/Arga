"""Keluarga Arga versi cerah (versi tokoh baru, contoh untuk disetujui Xb, 17 Des 2026).

Tubuh, rambut, baju dan aksesori tetap rancangan keluarga di tokoh/keluarga.py (diimpor, tidak diubah).
Yang baru di versi ini:
- wajah dari tokoh/wajah_cerah.py (mata oval mengilap, alis tipis melengkung, pipi merah muda,
  mulut lengkung kecil, ekspresi tambahan "khawatir" dan mulut "gelombang");
- kulit sedikit lebih terang dan hangat.

Cara pakai sama dengan keluarga.buat(): kembalikan dict nama -> Tokoh.
"""
from pathlib import Path
import bpy
from arga import bahan as M
from arga.tokoh import Tokoh
from . import keluarga
from . import tekstur_keluarga as TK
from . import wajah_cerah as WC

# Arga kelas 3 SMA (17-18 tahun, kata Xb 17 Des): lebih tinggi dari Kak Nayla, sedikit di bawah Abah.
# Kak Nayla setara Arga (kata Xb 17 Des): tinggi dan tingkat usia sama.
SKALA = {"abah": 1.34, "bunda": 1.28, "nayla": 1.22, "arga": 1.22}

KULIT = {"arga": "#eda24e", "bunda": "#f0ad66", "abah": "#dc9048", "nayla": "#efa85c"}

WAJAH = {
    # remaja akhir: mata lebih kecil dan sedikit lebih rendah, alis lebih tebal dan lurus, pipi tipis
    "arga": {"jarak": 0.155, "y": 0.51, "rx": 0.036, "ry": 0.052, "alis": (40, 26, 20, 255), "tebal_alis": 0.015,
             "y_mulut": 0.68, "lebar_mulut": 0.044, "pipi": (238, 118, 98, 105)},
    "bunda": {"jarak": 0.15, "y": 0.5, "rx": 0.04, "ry": 0.06, "alis": (78, 48, 34, 255), "tebal_alis": 0.01,
              "bulu_mata": True, "y_mulut": 0.665, "lebar_mulut": 0.036, "pipi": (248, 126, 120, 180)},
    "abah": {"jarak": 0.16, "y": 0.48, "rx": 0.035, "ry": 0.05, "alis": (40, 32, 28, 255), "tebal_alis": 0.015,
             "y_mulut": 0.66, "lebar_mulut": 0.045, "pipi": (236, 118, 96, 140)},
    # setara Arga: mata sedikit lebih kecil, pipi lebih tipis, tetap dengan bulu mata
    "nayla": {"jarak": 0.15, "y": 0.52, "rx": 0.037, "ry": 0.055, "alis": (34, 24, 22, 255), "tebal_alis": 0.012,
              "bulu_mata": True, "y_mulut": 0.69, "lebar_mulut": 0.038, "pipi": (246, 122, 120, 140)},
}


def _ganti_gambar(ob, path):
    for n in ob.active_material.node_tree.nodes:
        if n.type == "TEX_IMAGE":
            n.image = bpy.data.images.load(str(path), check_existing=True)


def _warna_kulit(t, hex_):
    m = t.bahan_kulit
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Base Color"].default_value = M.warna(hex_)
    m.diffuse_color = M.warna(hex_)


LAPIS_WAJAH = ("_pipi", "_mata_", "_mulut_", "_kacamata", "_janggut")


def _majukan_wajah(t):
    """Kepala dibuat lancip (bagian atas 4% lebih tebal), jadi bagian atas muka menonjol melewati
    lapisan wajah yang hanya 2 sampai 8 mm di depan. Akibatnya alis, kilau mata dan pipi tertutup.
    Di versi ini semua lapisan wajah dimajukan setebal tonjolan itu ditambah 3 mm,
    urutan jarak antar lapisan tetap sama."""
    kw, kd, kh = t.ukuran_kepala
    tonjol = kd * (t.spek.get("lancip_kepala", 1.04) - 1.0) / 2
    for ob in t.kepala.children:
        if any(ob.name.startswith(t.nama + k) for k in LAPIS_WAJAH):
            ob.location.y -= tonjol + 0.003


def _arga_remaja(folder, kol, kol_tg):
    """Arga kelas 3 SMA: badan lebih tinggi dan ramping, kaki panjang bercelana panjang, kepala sedikit
    lebih kecil dibanding badan. Rambut jabrik dan kaos mustard bergaris tetap rancangan keluarga."""
    folder = Path(folder)
    tx = TK.semua(folder / "tekstur_keluarga")
    spek = {
        "kulit": KULIT["arga"],
        "kepala": (0.54, 0.46, 0.49),
        "badan": (0.47, 0.3, 0.47),
        "lancip_badan": 0.92,
        "tinggi_kaki": 0.4,
        "celana_panjang": True,
        "baju": lambda t: M.gambar("arga_kaos", tx["kaos_arga"], kasar=0.8),
        "celana": lambda t: M.gambar("arga_celana", tx["celana_arga"], kasar=0.85),
        "sepatu": "#e8e6e0",
        "rambut": keluarga.rambut_arga,
        "wajah": dict(WAJAH["arga"]),
    }
    return Tokoh("arga", spek, folder / "wajah_keluarga", kol, kol_tg)


def _nayla_remaja(folder, kol, kol_tg):
    """Kak Nayla setara Arga: tinggi badan dan panjang kaki sama dengan Arga remaja.
    Rambut sebahu berponi, jepit kuning, hoodie marun dan jins tetap rancangan keluarga."""
    folder = Path(folder)
    tx = TK.semua(folder / "tekstur_keluarga")
    spek = {
        "kulit": KULIT["nayla"],
        "kepala": (0.53, 0.45, 0.48),
        "badan": (0.45, 0.29, 0.46),
        "tinggi_kaki": 0.4,
        "celana_panjang": True,
        "lengan_panjang": True,
        "baju": lambda t: M.gambar("nayla_hoodie", tx["hoodie_kakak"], kasar=0.85),
        "celana": lambda t: M.gambar("nayla_jins", tx["jins_kakak"], kasar=0.85),
        "sepatu": "#f0ede6",
        "rambut": keluarga.rambut_nayla,
        "wajah": dict(WAJAH["nayla"]),
    }
    return Tokoh("nayla", spek, folder / "wajah_keluarga", kol, kol_tg)


REMAJA = {"arga": _arga_remaja, "nayla": _nayla_remaja}


def buat(folder, kol, kol_tg, siapa=("arga", "bunda", "abah", "nayla")):
    lain = tuple(n for n in siapa if n not in REMAJA)
    kel = keluarga.buat(folder, kol, kol_tg, lain) if lain else {}
    for n in siapa:
        if n in REMAJA:
            kel[n] = REMAJA[n](folder, kol, kol_tg)
    folder_wajah = Path(folder) / "wajah_cerah"
    for nama, t in kel.items():
        _warna_kulit(t, KULIT[nama])
        gaya = dict(WAJAH[nama])
        gambar = WC.buat_semua(folder_wajah, nama, gaya)
        _ganti_gambar(t.pipi, gambar["pipi"])
        for k, p in gambar["mata"].items():
            if k in t.lapis_mata:
                _ganti_gambar(t.lapis_mata[k], p)
            else:
                t.lapis_mata[k] = t.tempel_wajah(f"mata_{k}", p, 0.005)
        for k, p in gambar["mulut"].items():
            if k in t.lapis_mulut:
                _ganti_gambar(t.lapis_mulut[k], p)
            else:
                t.lapis_mulut[k] = t.tempel_wajah(f"mulut_{k}", p, 0.004)
        _majukan_wajah(t)
    return kel
