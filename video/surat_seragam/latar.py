"""Latar baru untuk 'Surat di Saku Seragam'. Tiga tempat dibangun di satu adegan, berjauhan supaya lampunya
tidak saling mengenai:

- KAMAR (x sekitar -100): kamar Arga pagi hari. Lemari kayu tua dua pintu, kasur, cermin berdiri, jendela ke
  halaman (di luar ada pagar kayu dengan paku menonjol), lampu plafon menyala.
- RUMAH (x sekitar 0): ruang cuci di belakang (mesin cuci bukaan atas, bangku tinggi, keranjang, ember,
  jemuran kain di dekat pintu kaca belakang, bohlam kuning) yang terbuka lebar ke ruang tengah (pintu depan kayu,
  rak sepatu, karpet, sofa, jam dinding, lampu gantung).
- KILAS (x sekitar 100): meja belajar tahun 1998 untuk kilas balik: lampu belajar, buku tulis, surat, pulpen.

Tokoh menghadap -Y saat putaran 0.
"""
import math
import bpy
from mathutils import Vector

from arga import bentuk as B
from arga import bahan as M
from arga import render as R
from arga import gerak_lanjut as GL

KAMAR_X = -100.0
RUMAH_X = 0.0
KILAS_X = 100.0


def _r(d):
    return math.radians(d)


def _dinding_berlubang(nama, x0, x1, y0, y1, z0, z1, lubang, bahan, kol, sumbu="x"):
    a0, a1, b0, b1 = lubang
    tebal = (y1 - y0) if sumbu == "x" else (x1 - x0)
    c = (y0 + y1) / 2 if sumbu == "x" else (x0 + x1) / 2
    lo, hi = (x0, x1) if sumbu == "x" else (y0, y1)
    potong = [(lo, a0, z0, z1), (a1, hi, z0, z1), (a0, a1, z0, b0), (a0, a1, b1, z1)]
    obs = []
    for i, (p0, p1, q0, q1) in enumerate(potong):
        if p1 - p0 < 1e-3 or q1 - q0 < 1e-3:
            continue
        if sumbu == "x":
            ob = B.kotak_uv(f"{nama}_{i}", (p1 - p0, tebal, q1 - q0), ((p0 + p1) / 2, c, (q0 + q1) / 2), bahan, None, kol)
        else:
            ob = B.kotak_uv(f"{nama}_{i}", (tebal, p1 - p0, q1 - q0), (c, (p0 + p1) / 2, (q0 + q1) / 2), bahan, None, kol)
        obs.append(ob)
    return obs


def _bohlam(nama, lokasi, kol, kol_tg, watt=40, hex_="#ffd49a", kap="#e8b04a", tali=1.0):
    """Lampu gantung dengan kap; bohlamnya menyala dan terlihat di gambar."""
    x, y, z = lokasi
    B.silinder(f"{nama}_tali", 0.006, tali, (x, y, z + 0.14 + tali / 2), bahan=M.polos(f"{nama}_tali_b", "#2b2b2b"), koleksi=kol)
    B.silinder(f"{nama}_kap", 0.2, 0.16, (x, y, z + 0.06), jari_atas=0.06, bahan=M.polos(f"{nama}_kap_b", kap, 0.5, kilap=0.2),
               koleksi=kol, tutup=False)
    B.bola(f"{nama}_bola", 0.055, (x, y, z), (1, 1, 1.25), M.cahaya(f"{nama}_nyala", "#fff3dc", 16), None, kol_tg)
    return R.lampu_titik(f"{nama}_cahaya", (x, y, z - 0.08), hex_, watt=watt, jari=0.07, koleksi=kol_tg)


# ================================================================== kamar Arga
def kamar(kol, kol_tg, tx):
    L = {}
    ox = KAMAR_X
    lantai = M.gambar("kamar_lantai", tx["lantai_kamar"], kasar=0.5, ulang=(2.5, 2.5))
    B.lantai("kamar_lantai", 4.6, 4.6, (ox, 0, 0), bahan=lantai, koleksi=kol)
    dind = M.gambar("kamar_dinding", tx["dinding_kamar"], kasar=0.9)
    lis = M.polos("kamar_lis", "#fbf6ec", 0.6)
    # dinding belakang dengan jendela
    _dinding_berlubang("kamar_dinding_blk", ox - 2.3, ox + 2.3, 2.0, 2.1, 0, 3.0, (ox - 0.65, ox + 0.65, 0.95, 2.05), dind, kol)
    B.kotak_uv("kamar_dinding_kiri", (0.1, 4.6, 3.0), (ox - 2.3, 0, 1.5), dind, None, kol)
    B.kotak_uv("kamar_dinding_kanan", (0.1, 4.6, 3.0), (ox + 2.3, 0, 1.5), dind, None, kol)
    for nm, uk, lok in (("blk", (4.6, 0.04, 0.12), (ox, 1.97, 0.06)), ("kiri", (0.04, 4.6, 0.12), (ox - 2.24, 0, 0.06)),
                        ("kanan", (0.04, 4.6, 0.12), (ox + 2.24, 0, 0.06))):
        B.kotak(f"kamar_lis_{nm}", uk, lok, 0.01, bahan=lis, koleksi=kol)
    # jendela: bingkai putih, kaca bening, tirai biru tua
    bingkai = M.polos("kamar_bingkai", "#fdf8ee", 0.5)
    for dx in (-0.66, 0.0, 0.66):
        B.kotak(f"kamar_bingkai_v_{dx}", (0.06, 0.12, 1.14), (ox + dx, 2.0, 1.5), 0.01, bahan=bingkai, koleksi=kol)
    for dz in (-0.56, 0.56):
        B.kotak(f"kamar_bingkai_h_{dz}", (1.38, 0.12, 0.06), (ox, 2.0, 1.5 + dz), 0.01, bahan=bingkai, koleksi=kol)
    B.kotak("kamar_ambang", (1.5, 0.22, 0.05), (ox, 1.92, 0.92), 0.012, bahan=bingkai, koleksi=kol)
    tirai = M.polos("kamar_tirai", "#3d6aa8", 0.9)
    L["tirai"] = []
    for dx in (-0.86, 0.86):
        e = B.kosong(f"kamar_tirai_engsel_{dx}", (ox + dx, 1.9, 2.15), None, kol)
        B.kotak(f"kamar_tirai_{dx}", (0.32, 0.06, 1.35), (0, 0, -0.7), 0.04, bahan=tirai, induk=e, koleksi=kol)
        L["tirai"].append(e)
    B.silinder("kamar_rel_tirai", 0.015, 2.1, (ox, 1.9, 2.2), bahan=M.polos("kamar_rel", "#7a5a3a"), koleksi=kol).rotation_euler = (0, _r(90), 0)
    # halaman pagi di luar: pagar kayu dengan paku, taman buram, cahaya matahari
    taman = M.gambar("kamar_taman", tx["taman"], kasar=1.0, emisi=1.6)
    B.bidang("kamar_taman_bidang", 9, 6, (ox, 6.5, 1.8), (0, 0, 0), taman, None, kol_tg)
    kayu = M.gambar("kamar_pagar", tx["kayu_pagar"], kasar=0.8)
    for i in range(-6, 7):
        B.kotak_uv(f"kamar_pagar_tiang_{i}", (0.14, 0.05, 1.3 + 0.08 * (i % 2)), (ox + i * 0.2, 3.1, 0.65), kayu, None, kol)
    for z in (0.35, 1.05):
        B.kotak_uv(f"kamar_pagar_palang_{z}", (2.7, 0.05, 0.1), (ox, 3.06, z), kayu, None, kol)
    besi = M.polos("kamar_paku", "#8c8c8c", 0.35, kilap=0.4)
    paku = B.silinder("kamar_paku", 0.007, 0.09, (ox + 0.1, 3.0, 1.05), bahan=besi, koleksi=kol)
    paku.rotation_euler = (_r(90), 0, 0)
    B.silinder("kamar_paku_kepala", 0.014, 0.006, (ox + 0.1, 3.035, 1.05), bahan=besi, koleksi=kol).rotation_euler = (_r(90), 0, 0)
    # benang putih tersangkut di paku (sisa seragam yang robek)
    benang = M.polos("kamar_benang", "#f7f7f2", 0.8)
    for i in range(3):
        b = B.silinder(f"kamar_benang_{i}", 0.0025, 0.06 + 0.02 * i, (ox + 0.1 + 0.006 * i, 2.965, 1.05 - 0.03 - 0.01 * i), bahan=benang, koleksi=kol)
        b.rotation_euler = (_r(10 * i), _r(18 - 14 * i), 0)
    L["paku"] = (ox + 0.1, 3.0, 1.05)
    L["matahari"] = R.lampu_bidang("kamar_matahari", (ox + 0.6, 4.0, 3.0), (ox, 1.0, 0.6), "#fff0d0", watt=900, ukuran=1.4, koleksi=kol_tg)
    R.lampu_bidang("kamar_matahari_pagar", (ox - 0.8, 4.2, 2.0), (ox, 3.05, 1.0), "#fff0d0", watt=180, ukuran=1.2, koleksi=kol_tg)

    # lemari kayu tua di dinding kiri, dua pintu (menghadap +X)
    jati = M.polos("kamar_lemari", "#8a5634", 0.5, kilap=0.25)
    jati_muda = M.polos("kamar_lemari_panel", "#9c6640", 0.5, kilap=0.25)
    lx, ly = ox - 1.95, 0.55
    # badan lemari dari papan (depan terbuka, supaya kamera bisa melihat dari dalam)
    dalam = M.polos("kamar_lemari_dalam", "#5a3622", 0.8)
    B.kotak("kamar_lemari_belakang", (0.04, 1.3, 2.0), (lx - 0.28, ly, 1.0), 0.005, bahan=dalam, koleksi=kol)
    for s_ in (-1, 1):
        B.kotak(f"kamar_lemari_sisi_{s_}", (0.6, 0.04, 2.0), (lx, ly + s_ * 0.63, 1.0), 0.005, bahan=jati, koleksi=kol)
    B.kotak("kamar_lemari_atas", (0.6, 1.3, 0.04), (lx, ly, 1.98), 0.005, bahan=jati, koleksi=kol)
    B.kotak("kamar_lemari_bawah", (0.6, 1.3, 0.1), (lx, ly, 0.05), 0.005, bahan=jati, koleksi=kol)
    B.kotak("kamar_lemari_mahkota", (0.68, 1.4, 0.1), (lx, ly, 2.05), 0.02, bahan=jati_muda, koleksi=kol)
    rak = M.polos("kamar_lemari_rak", "#7a4a2c", 0.6)
    for z in (0.55, 1.1, 1.55):
        B.kotak(f"kamar_lemari_rak_{z}", (0.5, 1.2, 0.03), (lx + 0.06, ly, z), 0.005, bahan=rak, koleksi=kol)
    # baju terlipat di rak
    for i, (w, z) in enumerate((("#d65a4a", 0.6), ("#5a7ac8", 0.66), ("#e8c060", 1.15), ("#9a9a9a", 1.21))):
        B.kotak(f"kamar_baju_lipat_{i}", (0.34, 0.36, 0.06), (lx + 0.08, ly - 0.32 + 0.4 * (i % 2), z + 0.02), 0.02,
                bahan=M.polos(f"kamar_baju_lipat_{i}_b", w, 0.85), koleksi=kol)
    L["lemari_rak"] = (lx + 0.1, ly + 0.22, 1.17)  # tempat seragam lama terlipat
    pintu = {}
    for s, nm in ((-1, "kiri"), (1, "kanan")):
        # engsel di tepi luar; daun pintu menghadap +X
        e = B.kosong(f"kamar_lemari_engsel_{nm}", (lx + 0.31, ly + s * 0.64, 1.0), None, kol)
        B.kotak(f"kamar_lemari_daun_{nm}", (0.04, 0.62, 1.88), (0, -s * 0.31, 0), 0.01, bahan=jati_muda, induk=e, koleksi=kol)
        B.kotak(f"kamar_lemari_panel_{nm}", (0.02, 0.46, 0.7), (0.025, -s * 0.31, 0.42), 0.01, bahan=jati, induk=e, koleksi=kol)
        B.kotak(f"kamar_lemari_panel2_{nm}", (0.02, 0.46, 0.7), (0.025, -s * 0.31, -0.42), 0.01, bahan=jati, induk=e, koleksi=kol)
        gg = B.bola(f"kamar_lemari_gagang_{nm}", 0.025, (0.05, -s * 0.56, 0.0), (1, 1, 1), M.polos("kamar_kuningan", "#d4a640", 0.3, kilap=0.6), e, kol)
        pintu[nm] = GL.Pintu(e, gg, sumbu=2)
    L["pintu_lemari"] = pintu
    # kasur di belakang kanan
    kasur_kayu = M.polos("kamar_kasur_kayu", "#a8744c", 0.5)
    sprei = M.polos("kamar_sprei", "#f0e6cf", 0.9)
    selimut = M.polos("kamar_selimut", "#e07a3c", 0.9)
    kx, ky = ox + 1.35, 1.0
    B.kotak("kamar_kasur_rangka", (1.3, 2.0, 0.3), (kx, ky, 0.15), 0.03, bahan=kasur_kayu, koleksi=kol)
    B.kotak("kamar_kasur_kasur", (1.22, 1.92, 0.2), (kx, ky, 0.4), 0.06, bahan=sprei, koleksi=kol)
    B.kotak("kamar_kasur_selimut", (1.24, 1.0, 0.06), (kx, ky - 0.45, 0.52), 0.04, bahan=selimut, koleksi=kol)
    B.kotak("kamar_kasur_bantal", (0.8, 0.4, 0.14), (kx, ky + 0.72, 0.56), 0.07, bahan=M.polos("kamar_bantal", "#fbf7ee", 0.9), koleksi=kol)
    B.kotak("kamar_kasur_kepala", (1.34, 0.08, 0.9), (kx, ky + 1.0, 0.45), 0.03, bahan=kasur_kayu, koleksi=kol)
    L["kasur_atas"] = 0.55
    L["kasur"] = (kx, ky)
    # cermin berdiri di kanan depan
    cx, cy = ox + 1.75, -0.75
    rangka = M.polos("kamar_cermin_rangka", "#3a6a5a", 0.5)
    akar = B.kosong("kamar_cermin", (cx, cy, 0), None, kol)
    akar.rotation_euler = (0, 0, _r(-60))
    B.kotak("kamar_cermin_bingkai", (0.62, 0.05, 1.55), (0, 0, 0.95), 0.02, bahan=rangka, induk=akar, koleksi=kol)
    B.kotak("kamar_cermin_kaca", (0.52, 0.02, 1.42), (0, -0.02, 0.95), 0.0,
            bahan=M.polos("kamar_cermin_kaca_b", "#dfe9ee", 0.02, kilap=1.0), induk=akar, koleksi=kol)
    for s in (-1, 1):
        B.kotak(f"kamar_cermin_kaki_{s}", (0.06, 0.4, 0.06), (s * 0.25, 0, 0.03), 0.01, bahan=rangka, induk=akar, koleksi=kol)
    # meja belajar kecil dan poster jadwal di dinding kanan belakang
    meja = M.polos("kamar_meja", "#c99a62", 0.5)
    B.kotak("kamar_meja_atas", (0.5, 1.0, 0.04), (ox + 2.0, -0.6 + 1.9, 0.75), 0.01, bahan=meja, koleksi=kol)
    # lampu plafon menyala
    L["lampu"] = _bohlam("kamar_lampu", (ox, 0.2, 2.45), kol, kol_tg, watt=35, kap="#f2d27a", tali=0.6)
    return L


# ================================================================== rumah: ruang cuci + ruang tengah
def rumah(kol, kol_tg, tx):
    L = {}
    ox = RUMAH_X
    # ---- lantai
    k_cuci = M.gambar("cuci_lantai", tx["keramik_cuci"], kasar=0.35, ulang=(3, 2.4))
    B.lantai("cuci_lantai", 4.4, 3.2, (ox + 0.8, 2.1, 0), bahan=k_cuci, koleksi=kol)
    k_tengah = M.gambar("tengah_lantai", tx["keramik_tengah"], kasar=0.4, ulang=(3, 2.3))
    B.lantai("tengah_lantai", 6.4, 4.6, (ox, -1.8, 0), bahan=k_tengah, koleksi=kol)
    d_rumah = M.gambar("rumah_dinding", tx["dinding_rumah"], kasar=0.9)
    d_cuci = M.gambar("cuci_dinding", tx["dinding_cuci"], kasar=0.85)
    lis = M.polos("rumah_lis", "#8a6a4a", 0.6)
    # ---- dinding pembatas ruang tengah | ruang cuci (y = 0.6) dengan bukaan lebar
    _dinding_berlubang("rumah_sekat", ox - 3.2, ox + 3.2, 0.55, 0.65, 0, 3.0, (ox - 0.7, ox + 1.7, 0, 2.25), d_rumah, kol)
    B.kotak("rumah_kusen_atas", (2.5, 0.14, 0.08), (ox + 0.5, 0.6, 2.25), 0.01, bahan=lis, koleksi=kol)
    for x in (ox - 0.72, ox + 1.72):
        B.kotak(f"rumah_kusen_{x}", (0.06, 0.14, 2.25), (x, 0.6, 1.125), 0.01, bahan=lis, koleksi=kol)
    # ---- ruang cuci: dinding belakang (pintu kaca ke halaman), kiri, kanan (jendela)
    _dinding_berlubang("cuci_dinding_blk", ox - 1.4, ox + 3.0, 3.6, 3.7, 0, 3.0, (ox - 1.0, ox + 0.0, 0, 2.15), d_cuci, kol)
    B.kotak_uv("cuci_dinding_kiri", (0.1, 3.1, 3.0), (ox - 1.4, 2.15, 1.5), d_cuci, None, kol)
    _dinding_berlubang("cuci_dinding_kanan", ox + 2.95, ox + 3.05, 0.6, 3.7, 0, 3.0, (1.6, 2.6, 1.1, 1.9), d_cuci, kol, sumbu="y")
    for i in range(10):  # ubin dinding setengah tinggi
        B.kotak(f"cuci_ubin_garis_{i}", (4.3, 0.005, 0.006), (ox + 0.8, 3.595, 0.15 + i * 0.12), 0.0,
                bahan=M.polos("cuci_nat", "#b8cfc4", 0.6), koleksi=kol)
    taman = M.gambar("rumah_taman", tx["taman"], kasar=1.0, emisi=1.8)
    B.bidang("cuci_taman", 6, 4, (ox - 0.5, 5.5, 1.6), (0, 0, 0), taman, None, kol_tg)
    B.bidang("cuci_taman_kanan", 4, 3, (ox + 4.5, 2.1, 1.5), (0, 0, _r(90)), taman, None, kol_tg)
    kusen = M.polos("cuci_kusen", "#f7f4ea", 0.4)
    for x in (ox - 1.0, ox + 0.0):
        B.kotak(f"cuci_pintu_kusen_{x}", (0.06, 0.12, 2.15), (x, 3.62, 1.075), 0.01, bahan=kusen, koleksi=kol)
    B.kotak("cuci_pintu_kusen_atas", (1.06, 0.12, 0.06), (ox - 0.5, 3.62, 2.15), 0.01, bahan=kusen, koleksi=kol)
    B.kotak("cuci_pintu_kaca", (0.94, 0.02, 2.05), (ox - 0.5, 3.64, 1.05), 0.0, bahan=M.kaca("cuci_kaca", "#eef6f8", 0.04), koleksi=kol_tg)
    for z in (0.7, 1.4):
        B.kotak(f"cuci_pintu_palang_{z}", (0.94, 0.04, 0.04), (ox - 0.5, 3.63, z), 0.005, bahan=kusen, koleksi=kol)
    L["matahari_cuci"] = R.lampu_bidang("cuci_matahari", (ox - 0.5, 4.6, 2.4), (ox + 0.6, 2.0, 0.6), "#fff1d6", watt=650, ukuran=1.2, koleksi=kol_tg)
    R.lampu_bidang("cuci_matahari_kanan", (ox + 3.9, 2.1, 2.0), (ox + 1.5, 2.1, 1.0), "#fff1d6", watt=300, ukuran=1.0, koleksi=kol_tg)
    # jemuran: tali dan tiga kain yang bergoyang pelan
    B.silinder("cuci_tali_jemuran", 0.008, 2.3, (ox - 0.15, 3.15, 1.95), bahan=M.polos("cuci_tali", "#e8e2d4"), koleksi=kol).rotation_euler = (0, _r(90), 0)
    for x in (ox - 1.3, ox + 1.0):
        B.silinder(f"cuci_tiang_jemuran_{x}", 0.02, 1.95, (x, 3.15, 0.975), bahan=M.polos("cuci_tiang", "#9aa0a6", 0.4), koleksi=kol)
    L["kain"] = []
    for i, (x, nm, tinggi, lebar) in enumerate(((ox - 1.0, "kain_1", 0.8, 0.5), (ox - 0.35, "kain_2", 0.95, 0.6), (ox + 0.4, "kain_3", 0.7, 0.55))):
        e = B.kosong(f"cuci_kain_engsel_{i}", (x, 3.15, 1.94), None, kol)
        kain = B.kotak_uv(f"cuci_kain_{i}", (lebar, 0.02, tinggi), (0, 0, -tinggi / 2), M.gambar(f"cuci_kain_b_{i}", tx[nm], kasar=0.9), e, kol)
        for k in (-1, 1):
            B.kotak(f"cuci_jepit_{i}_{k}", (0.025, 0.03, 0.06), (k * lebar * 0.4, 0, 0.0), 0.005,
                    bahan=M.polos(f"cuci_jepit_b_{i}", ("#e85a8a", "#5ac8e8", "#8ae85a")[i], 0.4), induk=e, koleksi=kol)
        L["kain"].append(e)
    # mesin cuci bukaan atas di kanan belakang
    putih = M.polos("cuci_mesin", "#f6f6f2", 0.3, kilap=0.5)
    mx, my = ox + 2.35, 3.1
    L["mesin"] = (mx, my)
    # badan berongga: empat dinding dan tutup atas berlubang, supaya kamera bisa melihat dari dalam tabung
    cy, h = my - 0.02, 0.17
    for nama_, uk, lok in (("kiri", (0.03, 0.62, 0.84), (mx - 0.295, my, 0.42)), ("kanan", (0.03, 0.62, 0.84), (mx + 0.295, my, 0.42)),
                           ("depan", (0.62, 0.03, 0.84), (mx, my - 0.295, 0.42)), ("belakang", (0.62, 0.03, 0.84), (mx, my + 0.295, 0.42)),
                           ("atas_kiri", (0.31 - h, 0.62, 0.04), (mx - (0.31 + h) / 2, my, 0.84)),
                           ("atas_kanan", (0.31 - h, 0.62, 0.04), (mx + (0.31 + h) / 2, my, 0.84)),
                           ("atas_depan", (2 * h, (cy - h) - (my - 0.31), 0.04), (mx, ((cy - h) + (my - 0.31)) / 2, 0.84)),
                           ("atas_belakang", (2 * h, (my + 0.31) - (cy + h), 0.04), (mx, ((my + 0.31) + (cy + h)) / 2, 0.84))):
        B.kotak(f"cuci_mesin_{nama_}", uk, lok, 0.012, bahan=putih, koleksi=kol)
    # lubang tabung di atas: cincin (pita terbuka) dan air berputar
    B.silinder("cuci_mesin_cincin", 0.24, 0.03, (mx, cy, 0.865), bahan=M.polos("cuci_mesin_cincin_b", "#c9ccd0", 0.3, kilap=0.4), koleksi=kol, tutup=False)
    tabung = B.silinder("cuci_mesin_tabung", 0.22, 0.5, (mx, my - 0.02, 0.62), bahan=M.polos("cuci_tabung", "#b8bec4", 0.25, kilap=0.5), koleksi=kol, tutup=False)
    tabung.rotation_euler = (0, 0, 0)
    air = B.kosong("cuci_air_akar", (mx, my - 0.02, 0.72), None, kol)
    B.silinder("cuci_air", 0.215, 0.02, (0, 0, 0), bahan=M.gambar("cuci_air_b", tx["kain_2"], kasar=0.1), induk=air, koleksi=kol_tg)
    for i in range(10):
        a = i * 2 * math.pi / 10
        B.bola(f"cuci_busa_{i}", 0.025 + 0.01 * (i % 3), (0.13 * math.cos(a), 0.13 * math.sin(a), 0.02), (1, 1, 0.6),
               M.polos("cuci_busa_b", "#ffffff", 0.3), air, kol_tg)
    L["air"] = air
    B.kotak("cuci_mesin_panel", (0.62, 0.14, 0.12), (mx, my + 0.26, 0.92), 0.02, bahan=putih, koleksi=kol)
    for i in range(3):
        B.silinder(f"cuci_mesin_tombol_{i}", 0.02, 0.02, (mx - 0.15 + i * 0.15, my + 0.19, 0.94), bahan=M.polos(f"cuci_tombol_{i}", ("#5ab0e8", "#e8a05a", "#6ad07a")[i], 0.3), koleksi=kol).rotation_euler = (_r(70), 0, 0)
    tutup_e = B.kosong("cuci_tutup_engsel", (mx, my + 0.2, 0.87), None, kol)
    B.kotak("cuci_mesin_tutup", (0.56, 0.5, 0.02), (0, -0.25, 0), 0.01, bahan=M.kaca("cuci_tutup_kaca", "#d8eef6", 0.08), induk=tutup_e, koleksi=kol_tg)
    tutup_e.rotation_euler = (_r(-95), 0, 0)   # terbuka
    # rak sabun di dinding kanan
    rak = M.polos("cuci_rak", "#e8e0d0", 0.5)
    B.kotak("cuci_rak_papan", (0.25, 0.8, 0.03), (ox + 2.85, 2.2, 1.35), 0.01, bahan=rak, koleksi=kol)
    for i, w in enumerate(("#4ab0e8", "#f07ab0", "#f2c44a")):
        B.kotak(f"cuci_botol_{i}", (0.1, 0.1, 0.22), (ox + 2.85, 1.95 + i * 0.22, 1.48), 0.03,
                bahan=M.polos(f"cuci_botol_b_{i}", w, 0.3, kilap=0.4), koleksi=kol)
    # keranjang anyaman dan ember
    any_ = M.gambar("cuci_keranjang", tx["anyaman"], kasar=0.6)
    B.silinder("cuci_keranjang", 0.26, 0.45, (ox + 1.85, 2.05, 0.225), jari_atas=0.3, bahan=any_, koleksi=kol, tutup=False)
    for i, w in enumerate(("#e87a5a", "#5a8ae8", "#f0f0e8")):
        ob = B.bola(f"cuci_baju_tumpuk_{i}", 0.17, (ox + 1.8 + 0.08 * i, 2.05, 0.45 + 0.04 * i), (1.2, 1.0, 0.45),
                    M.polos(f"cuci_baju_tumpuk_b_{i}", w, 0.85), None, kol)
        ob.rotation_euler = (0, 0, i)
    B.silinder("cuci_ember", 0.2, 0.3, (ox - 0.9, 2.7, 0.15), jari_atas=0.24, bahan=M.polos("cuci_ember_b", "#3a8ad8", 0.3, kilap=0.3), koleksi=kol, tutup=False)
    # bohlam kuning di ruang cuci
    L["bohlam_cuci"] = _bohlam("cuci_lampu", (ox + 1.0, 2.2, 2.35), kol, kol_tg, watt=45, kap="#f0c84a", tali=0.7)

    # ---- ruang tengah: dinding kiri dengan pintu depan, dinding kanan dengan jendela
    _dinding_berlubang("tengah_dinding_kiri", ox - 3.25, ox - 3.15, -4.1, 0.6, 0, 3.0, (-2.3, -1.2, 0, 2.2), d_rumah, kol, sumbu="y")
    _dinding_berlubang("tengah_dinding_kanan", ox + 3.15, ox + 3.25, -4.1, 0.6, 0, 3.0, (-2.6, -1.2, 1.0, 2.0), d_rumah, kol, sumbu="y")
    B.kotak("tengah_lis_kiri", (0.04, 4.7, 0.1), (ox - 3.13, -1.75, 0.05), 0.01, bahan=lis, koleksi=kol)
    B.kotak("tengah_lis_blk", (6.4, 0.04, 0.1), (ox, 0.53, 0.05), 0.01, bahan=lis, koleksi=kol)
    B.bidang("tengah_luar_kiri", 5, 4, (ox - 6.0, -1.7, 1.6), (0, 0, _r(-90)), taman, None, kol_tg)
    B.bidang("tengah_luar_kanan", 5, 4, (ox + 6.0, -1.9, 1.6), (0, 0, _r(90)), taman, None, kol_tg)
    kayu_pintu = M.polos("tengah_pintu", "#8a5a36", 0.45, kilap=0.3)
    for y in (-2.3, -1.2):
        B.kotak(f"tengah_kusen_pintu_{y}", (0.14, 0.06, 2.2), (ox - 3.2, y, 1.1), 0.01, bahan=lis, koleksi=kol)
    B.kotak("tengah_kusen_pintu_atas", (0.14, 1.16, 0.06), (ox - 3.2, -1.75, 2.2), 0.01, bahan=lis, koleksi=kol)
    e = B.kosong("tengah_pintu_engsel", (ox - 3.2, -2.27, 1.07), None, kol)
    B.kotak("tengah_pintu_daun", (0.05, 1.04, 2.12), (0, 0.52, 0), 0.01, bahan=kayu_pintu, induk=e, koleksi=kol)
    for dz in (0.5, -0.5):
        B.kotak(f"tengah_pintu_panel_{dz}", (0.06, 0.74, 0.7), (0, 0.52, dz), 0.01, bahan=M.polos("tengah_pintu_panel", "#7a4c2c", 0.5), induk=e, koleksi=kol)
    gg = B.bola("tengah_pintu_gagang", 0.035, (0.06, 0.92, 0.0), (1, 1, 1), M.polos("tengah_kuningan", "#d4a640", 0.3, kilap=0.6), e, kol)
    L["pintu_depan"] = GL.Pintu(e, gg, sumbu=2)
    L["matahari_pintu"] = R.lampu_bidang("tengah_matahari_pintu", (ox - 4.6, -1.75, 2.2), (ox - 2.0, -1.4, 0.4), "#fff0d2", watt=0, ukuran=1.0, koleksi=kol_tg)
    R.lampu_bidang("tengah_matahari_jendela", (ox + 4.6, -1.9, 2.2), (ox + 1.5, -1.8, 0.6), "#fff0d2", watt=420, ukuran=1.2, koleksi=kol_tg)
    # jendela kanan: bingkai dan tirai
    for y in (-2.6, -1.9, -1.2):
        B.kotak(f"tengah_jendela_v_{y}", (0.12, 0.06, 1.04), (ox + 3.2, y, 1.5), 0.01, bahan=kusen, koleksi=kol)
    for z in (1.0, 2.0):
        B.kotak(f"tengah_jendela_h_{z}", (0.12, 1.46, 0.06), (ox + 3.2, -1.9, z), 0.01, bahan=kusen, koleksi=kol)
    tir = M.polos("tengah_tirai", "#d8a24a", 0.9)
    L["tirai_tengah"] = []
    for y in (-2.85, -0.95):
        e2 = B.kosong(f"tengah_tirai_engsel_{y}", (ox + 3.08, y, 2.2), None, kol)
        B.kotak(f"tengah_tirai_{y}", (0.05, 0.36, 1.45), (0, 0, -0.74), 0.04, bahan=tir, induk=e2, koleksi=kol)
        L["tirai_tengah"].append(e2)
    # rak sepatu dekat pintu
    rak2 = M.polos("tengah_rak_sepatu", "#b07a4a", 0.5)
    B.kotak("tengah_rak_sepatu", (0.4, 0.9, 0.55), (ox - 2.9, -0.4, 0.275), 0.02, bahan=rak2, koleksi=kol)
    for i, w in enumerate(("#3a3a3a", "#e85a5a", "#f0f0f0", "#4a7ad8")):
        B.kotak(f"tengah_sepatu_{i}", (0.26, 0.11, 0.1), (ox - 2.85, -0.72 + i * 0.2, 0.6), 0.03, bahan=M.polos(f"tengah_sepatu_b_{i}", w, 0.5), koleksi=kol)
    # karpet, sofa, meja kecil
    B.lantai("tengah_karpet", 2.6, 1.8, (ox + 0.4, -2.2, 0.005), bahan=M.gambar("tengah_karpet_b", tx["karpet"], kasar=0.95), koleksi=kol)
    sofa = M.polos("tengah_sofa", "#4a8a8a", 0.8)
    B.kotak("tengah_sofa_dudukan", (0.8, 2.0, 0.42), (ox + 2.65, -2.2, 0.21), 0.07, bahan=sofa, koleksi=kol)
    B.kotak("tengah_sofa_sandaran", (0.25, 2.0, 0.85), (ox + 3.0, -2.2, 0.45), 0.07, bahan=sofa, koleksi=kol)
    for y in (-3.15, -1.25):
        B.kotak(f"tengah_sofa_tangan_{y}", (0.8, 0.2, 0.62), (ox + 2.65, y, 0.31), 0.07, bahan=sofa, koleksi=kol)
    B.kotak("tengah_bantal_sofa", (0.18, 0.45, 0.42), (ox + 2.8, -2.6, 0.62), 0.08, bahan=M.polos("tengah_bantal", "#f2c44a", 0.85), koleksi=kol)
    # jam dinding di sekat kiri bukaan
    jam = B.kosong("tengah_jam", (ox - 1.7, 0.53, 2.0), None, kol)
    B.silinder("tengah_jam_bingkai", 0.24, 0.05, (0, 0, 0), bahan=M.polos("tengah_jam_b", "#3a7a6e", 0.4), induk=jam, koleksi=kol).rotation_euler = (_r(90), 0, 0)
    B.bidang("tengah_jam_muka", 0.42, 0.42, (0, -0.03, 0), (0, 0, 0), M.gambar("tengah_jam_muka_b", tx["muka_jam"], alpha=True), jam, kol_tg)
    L["jarum"] = []
    for i, (pj, tb) in enumerate(((0.12, 0.014), (0.17, 0.01), (0.18, 0.004))):
        p = B.kosong(f"tengah_jarum_poros_{i}", (0, -0.04 - 0.004 * i, 0), jam, kol)
        B.kotak(f"tengah_jarum_{i}", (tb, 0.004, pj), (0, 0, pj / 2 - 0.02), 0.0, bahan=M.polos(f"tengah_jarum_b_{i}", "#202020" if i < 2 else "#d83a3a"), induk=p, koleksi=kol_tg)
        L["jarum"].append(p)
    L["jarum"][0].rotation_euler = (0, _r(-215), 0)   # jam 07.10 pagi
    L["jarum"][1].rotation_euler = (0, _r(-60), 0)
    # foto keluarga kecil di dinding kanan bukaan
    B.kotak("tengah_pigura", (0.5, 0.03, 0.38), (ox + 2.4, 0.53, 1.7), 0.01, bahan=M.polos("tengah_pigura_b", "#6a4a32"), koleksi=kol)
    B.kotak("tengah_pigura_isi", (0.42, 0.02, 0.3), (ox + 2.4, 0.515, 1.7), 0.0, bahan=M.polos("tengah_pigura_isi_b", "#e8c49a", 0.8), koleksi=kol)
    # tanaman pot
    B.silinder("tengah_pot", 0.17, 0.34, (ox - 2.8, 0.25, 0.17), jari_atas=0.21, bahan=M.polos("tengah_pot_b", "#c76a43", 0.7), koleksi=kol, tumpul=0.02)
    L["daun"] = []
    daun = M.polos("tengah_daun", "#4f9a55", 0.6)
    for i in range(7):
        a = i * 2 * math.pi / 7
        ob = B.bola(f"tengah_daun_{i}", 0.17, (ox - 2.8 + math.cos(a) * 0.12, 0.25 + math.sin(a) * 0.12, 0.66 + (i % 3) * 0.12), (0.6, 0.35, 1.3), daun, None, kol)
        ob.rotation_euler = (math.sin(a) * 0.5, -math.cos(a) * 0.5, a)
        L["daun"].append(ob)
    # lampu gantung ruang tengah
    L["lampu_tengah"] = _bohlam("tengah_lampu", (ox + 0.1, -1.4, 2.35), kol, kol_tg, watt=40, kap="#4a8a7a", tali=0.7)
    return L


# ================================================================== kilas balik 1998
def kilas(kol, kol_tg, tx):
    L = {}
    ox = KILAS_X
    meja = M.polos("kilas_meja", "#9a6a40", 0.45, kilap=0.25)
    B.kotak("kilas_meja_atas", (1.6, 0.9, 0.05), (ox, 0, 0.75), 0.01, bahan=meja, koleksi=kol)
    for sx in (-0.7, 0.7):
        for sy in (-0.35, 0.35):
            B.kotak(f"kilas_meja_kaki_{sx}_{sy}", (0.06, 0.06, 0.73), (ox + sx, sy, 0.365), 0.01, bahan=meja, koleksi=kol)
    B.lantai("kilas_lantai", 6, 6, (ox, 0, 0), bahan=M.polos("kilas_lantai_b", "#7a5a40", 0.7), koleksi=kol)
    B.kotak("kilas_dinding", (6, 0.1, 3), (ox, 0.6, 1.5), 0.0, bahan=M.polos("kilas_dinding_b", "#d8c8a8", 0.9), koleksi=kol)
    z = 0.776
    # buku tulis terbuka di bawah surat
    buku = M.gambar("kilas_buku", tx["sampul_buku"], kasar=0.7)
    B.kotak_uv("kilas_buku", (0.42, 0.3, 0.012), (ox + 0.36, 0.08, z + 0.006), buku, None, kol)
    # surat yang sedang ditulis
    surat = M.gambar("kilas_surat", tx["surat"], kasar=0.8)
    s = B.bidang("kilas_surat", 0.3, 0.4, (ox - 0.05, -0.05, z + 0.002), (_r(-90), 0, _r(4)), surat, None, kol)
    L["surat"] = s
    # foto-foto siluet gadis berkepang dua (19b: satu, terselip di buku; 29a: dua berdampingan)
    f1 = B.bidang("kilas_foto_1", 0.11, 0.136, (ox + 0.34, 0.1, z + 0.016), (_r(-90), 0, _r(-6)), M.gambar("kilas_foto_1_b", tx["foto_1"], kasar=0.4), None, kol)
    f2 = B.bidang("kilas_foto_2", 0.11, 0.136, (ox + 0.47, 0.06, z + 0.017), (_r(-90), 0, _r(5)), M.gambar("kilas_foto_2_b", tx["foto_2"], kasar=0.4), None, kol)
    L["foto"] = (f1, f2)
    # lampu belajar menyala
    hijau = M.polos("kilas_lampu_b", "#3a6a4a", 0.4, kilap=0.4)
    B.silinder("kilas_lampu_kaki", 0.09, 0.03, (ox - 0.55, 0.25, z + 0.015), bahan=hijau, koleksi=kol)
    tangkai = B.silinder("kilas_lampu_tangkai", 0.012, 0.45, (ox - 0.55, 0.25, z + 0.24), bahan=hijau, koleksi=kol)
    kap = B.silinder("kilas_lampu_kap", 0.12, 0.12, (ox - 0.42, 0.18, z + 0.45), jari_atas=0.05, bahan=hijau, koleksi=kol, tutup=False)
    kap.rotation_euler = (_r(-20), _r(-35), 0)
    B.bola("kilas_lampu_bohlam", 0.04, (ox - 0.4, 0.17, z + 0.41), (1, 1, 1), M.cahaya("kilas_bohlam_nyala", "#fff0c8", 18), None, kol_tg)
    L["lampu"] = R.lampu_titik("kilas_lampu_cahaya", (ox - 0.38, 0.14, z + 0.38), "#ffd9a0", watt=30, jari=0.05, koleksi=kol_tg)
    # tangan remaja menulis: lengan seragam putih dan tangan, memegang pulpen
    akar = B.kosong("kilas_tangan", (ox + 0.02, -0.28, z + 0.07), None, kol)
    akar.rotation_euler = (0, 0, _r(25))
    putih = M.polos("kilas_lengan", "#f2f0e6", 0.8)
    kulit = M.polos("kilas_kulit", "#dc9048", 0.5)
    B.kotak("kilas_lengan_baju", (0.11, 0.36, 0.1), (0.0, -0.2, 0.02), 0.04, bahan=putih, induk=akar, koleksi=kol)
    B.bola("kilas_telapak", 0.06, (0.0, 0.02, 0.0), (1.0, 1.2, 0.8), kulit, akar, kol)
    pulpen = B.kosong("kilas_pulpen_akar", (-0.02, 0.06, 0.03), akar, kol)
    pl = B.silinder("kilas_pulpen", 0.008, 0.15, (0, 0, 0), bahan=M.polos("kilas_pulpen_b", "#2a3a9a", 0.4), induk=pulpen, koleksi=kol)
    pl.rotation_euler = (_r(-55), 0, 0)
    L["tangan"] = akar
    return L
