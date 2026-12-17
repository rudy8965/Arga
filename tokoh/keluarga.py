"""Pemeran tetap: keluarga Arga. Rancangan sendiri, berbeda dari tokoh akun lain.

- Arga: remaja laki-laki, rambut jabrik cokelat tua, kaos mustard bergaris biru tua.
- Bunda: kerudung terakota, baju krem panjang, celemek hijau zaitun bermotif bunga.
- Abah: rambut pendek beruban di samping, kacamata kotak hitam, kemeja batik biru tua, celana krem.
- Kak Nayla: rambut hitam sebahu berponi rata, jepit kuning, hoodie marun, celana jins.
"""
import math
from arga import bahan as M
from arga.tokoh import Tokoh
from . import tekstur_keluarga as TK

R = math.radians


# ---------------- Arga ----------------
def rambut_arga(t):
    m = M.polos("arga_rambut", "#2e1f18", kasar=0.6)
    kw, kd, kh = t.ukuran_kepala
    atas = kh + 0.02
    t.bagian("rambut_tudung", (kw * 1.06, kd * 1.06, 0.13), (0, 0.0, atas - 0.03), m, tumpul=0.05)
    t.bagian("rambut_belakang", (kw * 1.06, 0.13, kh * 0.55), (0, kd / 2 - 0.035, atas - kh * 0.27), m, tumpul=0.04)
    for sisi in (-1, 1):
        t.bagian(f"rambut_samping_{sisi}", (0.065, kd * 0.75, 0.17), (sisi * (kw / 2 + 0.005), 0.04, atas - 0.11), m, tumpul=0.025)
    # jabrik: balok runcing condong ke belakang
    duri = [(-0.2, -0.12, -25, 18), (-0.07, -0.14, -32, 6), (0.07, -0.13, -30, -6), (0.2, -0.11, -24, -18),
            (-0.13, 0.02, -45, 12), (0.0, 0.03, -50, 0), (0.13, 0.02, -45, -12)]
    for i, (x, y, rx, ry) in enumerate(duri):
        ob = t.bagian(f"rambut_duri_{i}", (0.12, 0.12, 0.17), (x, y, atas + 0.05), m, tumpul=0.035, lancip=0.35)
        ob.rotation_euler = (R(rx), R(ry), 0)
    # poni pendek miring
    ob = t.bagian("rambut_poni", (kw * 0.7, 0.07, 0.08), (-0.06, -kd / 2 + 0.005, atas - 0.045), m, tumpul=0.03)
    ob.rotation_euler = (0, R(-7), 0)


# ---------------- Bunda ----------------
def kerudung_bunda(t):
    """Kerudung bulat lembut yang membingkai wajah dan jatuh menutup bahu."""
    m = M.polos("bunda_kerudung", "#b4532f", kasar=0.85)
    kw, kd, kh = t.ukuran_kepala
    atas = kh + 0.02
    tengah = kh / 2 + 0.02
    tudung = t.bagian("kerudung", (kw + 0.09, kd + 0.08, kh + 0.12), (0, 0.0, tengah + 0.02), m, tumpul=0.1)
    pemotong = t.bagian("kerudung_lubang", (kw * 0.9, 0.3, kh * 0.84), (0, -kd / 2 - 0.02, tengah - 0.025), m, tumpul=0.1)
    pemotong.hide_render = True
    pemotong.display_type = "WIRE"
    for kol in list(pemotong.users_collection):
        kol.objects.unlink(pemotong)
    t.kol_tg.objects.link(pemotong)
    bol = tudung.modifiers.new("lubang_wajah", "BOOLEAN")
    bol.operation = "DIFFERENCE"
    bol.object = pemotong
    bol.solver = "EXACT"
    tudung.modifiers.move(len(tudung.modifiers) - 1, 1)
    t.bagian("kerudung_dagu", (kw + 0.09, kd + 0.06, 0.14), (0, 0.0, 0.0), m, tumpul=0.065)
    # kain yang jatuh menutup bahu dan dada (ikut badan)
    bw, bd, bh = t.ukuran_badan
    t.bagian("kerudung_jatuh", (bw + 0.16, bd + 0.12, 0.28), (0, 0.0, bh - 0.08), m, tumpul=0.08, induk=t.badan, lancip=0.72)


def celemek_bunda(t, tx):
    bw, bd, bh = t.ukuran_badan
    m = M.gambar("bunda_celemek", tx["celemek_bunda"], kasar=0.8)
    from arga import bentuk as B
    B.kotak_uv(f"{t.nama}_celemek", (bw * 0.8, 0.03, bh * 0.75), (0, -bd / 2 - 0.012, bh * 0.4), m, t.badan, t.kol, tumpul=0.01)
    B.kotak_uv(f"{t.nama}_celemek_bawah", (bw * 0.82, 0.03, 0.2), (0, -bd / 2 - 0.016, -0.08), m, t.pinggul, t.kol, tumpul=0.01)


# ---------------- Abah ----------------
def rambut_abah(t):
    hitam = M.polos("abah_rambut", "#2b2420", kasar=0.6)
    uban = M.polos("abah_uban", "#8d8781", kasar=0.6)
    kw, kd, kh = t.ukuran_kepala
    atas = kh + 0.02
    t.bagian("rambut_tudung", (kw * 1.04, kd * 1.04, 0.09), (0, 0.0, atas - 0.025), hitam, tumpul=0.04)
    ob = t.bagian("rambut_sibak", (kw * 0.62, kd * 0.9, 0.07), (0.07, -0.01, atas + 0.035), hitam, tumpul=0.03)
    ob.rotation_euler = (0, R(-6), 0)
    t.bagian("rambut_belakang", (kw * 1.04, 0.11, kh * 0.45), (0, kd / 2 - 0.03, atas - kh * 0.22), uban, tumpul=0.04)
    for sisi in (-1, 1):
        t.bagian(f"rambut_samping_{sisi}", (0.06, kd * 0.8, 0.2), (sisi * (kw / 2 + 0.005), 0.03, atas - 0.12), uban, tumpul=0.025)


def aksesori_abah(t, tx):
    t.tempel_wajah("kacamata", tx["kacamata_abah"], dy=0.008)
    t.tempel_wajah("janggut", tx["kumis_tipis_abah"], dy=0.003)
    jam = M.polos("abah_jam", "#c9a04c", kasar=0.3)
    t.bulat("jam_tangan", 0.045, (0, 0, -0.21), jam, (1.1, 1.1, 0.45), induk=t.bahu["L"])


# ---------------- Kak Nayla ----------------
def rambut_nayla(t):
    m = M.polos("nayla_rambut", "#1c1614", kasar=0.45)
    kw, kd, kh = t.ukuran_kepala
    atas = kh + 0.02
    t.bagian("rambut_tudung", (kw * 1.07, kd * 1.07, 0.14), (0, 0.0, atas - 0.03), m, tumpul=0.06)
    t.bagian("rambut_belakang", (kw * 1.08, 0.15, kh + 0.12), (0, kd / 2 - 0.02, atas - (kh + 0.12) / 2 + 0.02), m, tumpul=0.06)
    for sisi in (-1, 1):
        t.bagian(f"rambut_sisi_{sisi}", (0.08, kd * 0.9, kh + 0.08), (sisi * (kw / 2 + 0.02), 0.02, atas - (kh + 0.08) / 2 + 0.01), m, tumpul=0.04)
    t.bagian("rambut_poni", (kw * 1.02, 0.07, 0.11), (0, -kd / 2 - 0.005, atas - 0.06), m, tumpul=0.035)
    jepit = M.polos("nayla_jepit", "#f2c230", kasar=0.3, kilap=0.4)
    ob = t.bagian("jepit", (0.12, 0.035, 0.04), (kw * 0.3, -kd / 2 - 0.035, atas - 0.075), jepit, tumpul=0.015)
    ob.rotation_euler = (0, R(-20), 0)


def buat(folder, kol, kol_tg, siapa=("arga", "bunda", "abah", "nayla")):
    """Bangun anggota keluarga yang diminta. Kembalikan dict nama -> Tokoh."""
    tx = TK.semua(folder + "/tekstur_keluarga" if isinstance(folder, str) else folder / "tekstur_keluarga")
    wajah = (folder + "/wajah_keluarga") if isinstance(folder, str) else folder / "wajah_keluarga"
    spek = {
        "arga": {
            "kulit": "#d6843f",
            "kepala": (0.56, 0.48, 0.5),
            "badan": (0.46, 0.3, 0.4),
            "tinggi_kaki": 0.3,
            "baju": lambda t: M.gambar("arga_kaos", tx["kaos_arga"], kasar=0.8),
            "celana": lambda t: M.gambar("arga_celana", tx["celana_arga"], kasar=0.85),
            "sepatu": "#e8e6e0",
            "rambut": rambut_arga,
            "wajah": {"jarak": 0.16, "y": 0.5, "rx": 0.052, "ry": 0.072, "alis": (40, 26, 20, 255),
                      "tebal_alis": 0.02, "y_mulut": 0.69, "lebar_mulut": 0.05, "pipi": (232, 104, 92, 110)},
        },
        "bunda": {
            "kulit": "#dc9255",
            "kepala": (0.54, 0.47, 0.48),
            "badan": (0.48, 0.32, 0.42),
            "tinggi_kaki": 0.3,
            "sarung": True,
            "lengan_panjang": True,
            "baju": lambda t: M.gambar("bunda_gamis", tx["gamis_bunda"], kasar=0.8),
            "celana": lambda t: M.gambar("bunda_rok", tx["rok_bunda"], kasar=0.85),
            "sepatu": "#7a5238",
            "rambut": kerudung_bunda,
            "aksesori": lambda t: celemek_bunda(t, tx),
            "wajah": {"jarak": 0.155, "y": 0.5, "rx": 0.046, "ry": 0.062, "alis": (70, 44, 32, 255),
                      "tebal_alis": 0.013, "bulu_mata": True, "y_mulut": 0.68, "lebar_mulut": 0.045,
                      "pipi": (238, 112, 110, 140)},
        },
        "abah": {
            "kulit": "#bd7038",
            "kepala": (0.6, 0.5, 0.52),
            "badan": (0.6, 0.38, 0.46),
            "lancip_badan": 0.88,
            "tinggi_kaki": 0.32,
            "celana_panjang": True,
            "baju": lambda t: M.gambar("abah_batik", tx["batik_abah"], kasar=0.75),
            "celana": lambda t: M.gambar("abah_celana", tx["celana_abah"], kasar=0.85),
            "sepatu": "#4a3426",
            "rambut": rambut_abah,
            "aksesori": lambda t: aksesori_abah(t, tx),
            "wajah": {"jarak": 0.16, "y": 0.48, "rx": 0.04, "ry": 0.052, "alis": (34, 28, 24, 255),
                      "tebal_alis": 0.026, "y_mulut": 0.67, "lebar_mulut": 0.055, "pipi": (210, 100, 80, 70)},
        },
        "nayla": {
            "kulit": "#d98a4c",
            "kepala": (0.54, 0.46, 0.48),
            "badan": (0.44, 0.29, 0.4),
            "tinggi_kaki": 0.32,
            "celana_panjang": True,
            "lengan_panjang": True,
            "baju": lambda t: M.gambar("nayla_hoodie", tx["hoodie_kakak"], kasar=0.85),
            "celana": lambda t: M.gambar("nayla_jins", tx["jins_kakak"], kasar=0.85),
            "sepatu": "#f0ede6",
            "rambut": rambut_nayla,
            "wajah": {"jarak": 0.155, "y": 0.52, "rx": 0.05, "ry": 0.07, "alis": (30, 22, 20, 255),
                      "tebal_alis": 0.014, "bulu_mata": True, "y_mulut": 0.7, "lebar_mulut": 0.045,
                      "pipi": (240, 110, 112, 150)},
        },
    }
    return {n: Tokoh(n, spek[n], wajah, kol, kol_tg) for n in siapa}
