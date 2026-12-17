"""Benda kecil buatan baru untuk 'Remot yang Hilang': kaki duduk, gelas es kopi, remot (biasa dan beku),
sendok sayur, HP dengan senter, konsol game, tetes keringat."""
import math
import bpy
from arga import bentuk as B
from arga import bahan as M
from arga import render as R


def _r(d):
    return math.radians(d)


def kaki_asli(t):
    """Bagian kaki bawaan tokoh (paha, betis, sepatu, sarung) yang disembunyikan saat duduk."""
    return [o for o in t.pinggul.children if any(k in o.name for k in ("_paha_", "_betis_", "_sepatu_", "_sarung"))]


def kaki_kursi(t, kol, tinggi_pinggul):
    """Kaki duduk di kursi/sofa: paha mendatar ke depan, betis turun ke lantai.
    tinggi_pinggul = tinggi pinggul dari lantai dalam ukuran lokal tokoh (sebelum skala)."""
    bw, bd, _ = t.ukuran_badan
    celana = t.bahan_celana
    betis_bahan = celana if (t.spek.get("celana_panjang") or t.spek.get("sarung")) else t.bahan_kulit
    sepatu = M.polos(f"{t.nama}_sepatu_duduk", t.spek.get("sepatu", "#f2f2ee"), 0.5)
    obs = []
    for s in (-1, 1):
        obs.append(B.kotak(f"{t.nama}_paha_duduk_{s}", (bw * 0.4, 0.4, 0.15), (s * bw * 0.22, -0.13, 0.0), 0.05,
                           bahan=celana, induk=t.pinggul, koleksi=kol))
        h = tinggi_pinggul - 0.05
        obs.append(B.kotak(f"{t.nama}_betis_duduk_{s}", (bw * 0.3, 0.15, h), (s * bw * 0.22, -0.3, -h / 2), 0.045,
                           bahan=betis_bahan, induk=t.pinggul, koleksi=kol))
        obs.append(B.kotak(f"{t.nama}_sepatu_duduk_{s}", (bw * 0.36, 0.24, 0.09), (s * bw * 0.22, -0.34, -tinggi_pinggul + 0.045), 0.04,
                           bahan=sepatu, induk=t.pinggul, koleksi=kol))
    return obs


def kaki_bersila(t, kol):
    """Kaki bersila di lantai: paha menyamping, betis bersilang di depan."""
    bw, bd, _ = t.ukuran_badan
    celana = t.bahan_celana
    kulit = t.bahan_kulit
    obs = []
    for s in (-1, 1):
        p = B.kotak(f"{t.nama}_paha_sila_{s}", (0.36, 0.17, 0.14), (s * bw * 0.42, -0.08, -0.03), 0.05, bahan=celana, induk=t.pinggul, koleksi=kol)
        p.rotation_euler = (0, 0, _r(s * 35))
        b = B.kotak(f"{t.nama}_betis_sila_{s}", (0.42, 0.13, 0.12), (0.0, -0.24 - (0.03 if s > 0 else 0), -0.03 + (0.03 if s > 0 else 0)), 0.045,
                    bahan=kulit, induk=t.pinggul, koleksi=kol)
        b.rotation_euler = (0, 0, _r(s * 14))
        obs += [p, b]
        obs.append(B.kotak(f"{t.nama}_telapak_sila_{s}", (0.1, 0.16, 0.08), (s * 0.24, -0.27, -0.04), 0.035,
                           bahan=M.polos(f"{t.nama}_telapak_{s}", t.spek.get("sepatu", "#f2f2ee"), 0.6), induk=t.pinggul, koleksi=kol))
    return obs


def tempel_tangan(t, sisi, nama, kol):
    """Kosong di telapak tangan tokoh (ikut lengan) untuk menempel benda."""
    return B.kosong(f"{t.nama}_pegang_{sisi}_{nama}", (0, -0.06, -0.31), t.bahu[sisi], kol)


def gelas_es_kopi(nama, kol, kol_tg, induk=None, lokasi=(0, 0, 0)):
    akar = B.kosong(nama, lokasi, induk, kol)
    kaca = B.silinder(f"{nama}_kaca", 0.05, 0.15, (0, 0, 0.075), jari_atas=0.056, bahan=M.kaca(f"{nama}_kaca_b", "#f4fbff", 0.03),
                      induk=akar, koleksi=kol_tg, tutup=True)
    kaca.visible_shadow = False
    B.silinder(f"{nama}_kopi", 0.045, 0.1, (0, 0, 0.055), jari_atas=0.049, bahan=M.polos(f"{nama}_kopi_b", "#6b3b1c", 0.15, kilap=0.4),
               induk=akar, koleksi=kol)
    B.silinder(f"{nama}_susu", 0.049, 0.025, (0, 0, 0.115), jari_atas=0.051, bahan=M.polos(f"{nama}_susu_b", "#c99a6a", 0.4),
               induk=akar, koleksi=kol)
    es = M.kaca(f"{nama}_es_b", "#eaf8ff", 0.2)
    for k, (dx, dy, dz, rz) in enumerate(((-0.015, 0.01, 0.13, 20), (0.018, -0.008, 0.135, -15), (0.0, 0.02, 0.105, 40))):
        ob = B.kotak(f"{nama}_es_{k}", (0.03, 0.03, 0.03), (dx, dy, dz), 0.006, bahan=es, induk=akar, koleksi=kol_tg)
        ob.rotation_euler = (_r(10), _r(-8), _r(rz))
    sedotan = B.silinder(f"{nama}_sedotan", 0.006, 0.2, (0.02, 0.0, 0.15), bahan=M.polos(f"{nama}_sedotan_b", "#e2533a", 0.4),
                         induk=akar, koleksi=kol)
    sedotan.rotation_euler = (0, _r(14), 0)
    # embun di luar gelas
    embun = M.kaca(f"{nama}_embun_b", "#ffffff", 0.05)
    for k in range(9):
        a = k * 40
        B.bola(f"{nama}_embun_{k}", 0.004, (0.052 * math.cos(_r(a)), 0.052 * math.sin(_r(a)), 0.03 + (k % 4) * 0.025), (1, 1, 1.4),
               embun, akar, kol_tg, seg=8)
    return akar


def remot(nama, kol, kol_tg, tx, induk=None, lokasi=(0, 0, 0), beku=False):
    """Remot TV hitam. beku=True: berlapis bunga es dan butiran es."""
    akar = B.kosong(nama, lokasi, induk, kol)
    badan = B.kotak(f"{nama}_badan", (0.06, 0.022, 0.2), (0, 0, 0), 0.01, bahan=M.polos(f"{nama}_hitam", "#1e1e22", 0.35, kilap=0.3),
                    induk=akar, koleksi=kol)
    B.bidang(f"{nama}_tombol", 0.052, 0.19, (0, -0.0115, 0), (0, 0, 0), M.gambar(f"{nama}_tombol_b", tx["tombol_remot"], 0.4),
             akar, kol_tg)
    lapis = []
    if beku:
        bunga = M.gambar(f"{nama}_bunga_es", tx["bunga_es"], 0.3, alpha=True)
        lapis.append(B.bidang(f"{nama}_es_depan", 0.07, 0.21, (0, -0.014, 0), (0, 0, 0), bunga, akar, kol_tg))
        es = M.kaca(f"{nama}_butir_es_b", "#e8f8ff", 0.25)
        for k in range(14):
            x = -0.025 + (k * 37 % 50) / 1000
            z = -0.09 + (k * 53 % 180) / 1000
            lapis.append(B.bola(f"{nama}_butir_{k}", 0.004 + (k % 3) * 0.002, (x, -0.013, z), (1, 0.6, 1), es, akar, kol_tg, seg=8))
        selimut = B.kotak(f"{nama}_selimut_es", (0.068, 0.03, 0.208), (0, 0, 0), 0.012, bahan=M.kaca(f"{nama}_selimut_b", "#dff3ff", 0.35),
                          induk=akar, koleksi=kol_tg)
        selimut.visible_shadow = False
        lapis.append(selimut)
    return akar, lapis


def sendok_sayur(nama, kol, induk=None, lokasi=(0, 0, 0)):
    akar = B.kosong(nama, lokasi, induk, kol)
    logam = M.polos(f"{nama}_logam", "#c9ced2", 0.2, kilap=0.6)
    B.silinder(f"{nama}_gagang", 0.012, 0.3, (0, 0, 0.12), bahan=logam, induk=akar, koleksi=kol)
    mangkuk = B.bola(f"{nama}_mangkuk", 0.06, (0, -0.02, 0.29), (1, 1, 0.6), logam, akar, kol)
    B.silinder(f"{nama}_ujung", 0.018, 0.06, (0, 0, -0.04), bahan=M.polos(f"{nama}_pegangan", "#2b2b2b", 0.5), induk=akar, koleksi=kol)
    return akar


def hp_senter(nama, kol, kol_tg, induk=None, lokasi=(0, 0, 0)):
    """HP dengan lampu senter yang menyala (lampu sorot ikut HP)."""
    akar = B.kosong(nama, lokasi, induk, kol)
    B.kotak(f"{nama}_badan", (0.08, 0.012, 0.16), (0, 0, 0), 0.008, bahan=M.polos(f"{nama}_hp_b", "#3a5fa8", 0.3, kilap=0.5), induk=akar, koleksi=kol)
    B.kotak(f"{nama}_layar", (0.07, 0.004, 0.145), (0, -0.007, 0), 0.004, bahan=M.cahaya(f"{nama}_layar_c", "#cfe4ff", 1.5), induk=akar, koleksi=kol_tg)
    B.bola(f"{nama}_senter", 0.008, (0.022, 0.008, 0.06), (1, 0.5, 1), M.cahaya(f"{nama}_senter_c", "#ffffff", 60), akar, kol_tg, seg=12)
    d = bpy.data.lights.new(f"{nama}_sorot", "SPOT")
    d.energy = 18
    d.spot_size = _r(55)
    d.spot_blend = 0.5
    d.shadow_soft_size = 0.01
    d.color = (1.0, 0.97, 0.9)
    sorot = bpy.data.objects.new(f"{nama}_sorot", d)
    kol_tg.objects.link(sorot)
    sorot.parent = akar
    sorot.location = (0.022, 0.012, 0.06)
    sorot.rotation_euler = (_r(-90), 0, 0)  # menyorot ke +y lokal (punggung HP)
    return akar, sorot


def hp_meja(nama, kol, lokasi, rz=0):
    ob = B.kotak(nama, (0.08, 0.16, 0.012), lokasi, 0.008, bahan=M.polos(f"{nama}_b", "#3a5fa8", 0.3, kilap=0.5), koleksi=kol)
    ob.rotation_euler = (0, 0, _r(rz))
    return ob


def konsol_game(nama, kol, kol_tg, lokasi, rot=(0, 0, 0)):
    akar = B.kosong(nama, lokasi, None, kol)
    akar.rotation_euler = tuple(_r(a) for a in rot)
    B.kotak(f"{nama}_badan", (0.24, 0.1, 0.03), (0, 0, 0), 0.03, bahan=M.polos(f"{nama}_b", "#e84a5f", 0.4, kilap=0.3), induk=akar, koleksi=kol)
    B.kotak(f"{nama}_layar", (0.11, 0.07, 0.004), (0, 0, 0.016), 0.003, bahan=M.cahaya(f"{nama}_layar_c", "#7ee0a0", 2.0), induk=akar, koleksi=kol_tg)
    for k, (x, warna) in enumerate(((-0.085, "#2b2b2b"), (0.075, "#f2c230"), (0.095, "#3d7fbf"))):
        B.silinder(f"{nama}_tombol_{k}", 0.012, 0.01, (x, (k - 1) * 0.012, 0.018), bahan=M.polos(f"{nama}_tombol_{k}", warna, 0.4), induk=akar, koleksi=kol)
    return akar


def tetes_keringat(nama, kol_tg, induk, lokasi):
    ob = B.bola(nama, 0.035, lokasi, (0.8, 0.5, 1.25), M.polos(f"{nama}_b", "#8fd3ff", 0.1, kilap=0.8), induk, kol_tg)
    ob.visible_shadow = False
    return ob


def es_batu(nama, kol_tg, induk=None, lokasi=(0, 0, 0)):
    return B.kotak(nama, (0.035, 0.035, 0.035), lokasi, 0.007, bahan=M.kaca(f"{nama}_b", "#eaf8ff", 0.2), induk=induk, koleksi=kol_tg)
