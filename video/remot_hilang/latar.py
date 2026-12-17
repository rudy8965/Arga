"""Rumah keluarga Arga untuk video 'Remot yang Hilang' (dibuat baru untuk video ini).

Denah (meter, kamera biasanya di sisi -y):
- Ruang keluarga di kiri: sofa biru di dinding belakang, meja kecil dengan lampu meja dan kotak remot,
  karpet merah di depan sofa, bufet TV di dinding depan (laci dan pintu lemari bisa dibuka), jam dinding.
- Ruang makan di kanan: meja makan dengan lampu gantung, kulkas dua pintu (pintu freezer bisa dibuka,
  isinya es batu dan remot beku), keranjang cucian.
- Dapur di balik pintu dinding belakang, lampunya terlihat dari ruang tengah.
- Jendela di dinding kiri menghadap rumah tetangga (jendelanya menyala, ada orang yang bersorak).
"""
import math
import bpy
from arga import bentuk as B
from arga import bahan as M
from arga import render as R

LEBAR_X = (-3.6, 3.6)
Y_DEPAN, Y_BELAKANG = -2.5, 3.0
TINGGI = 2.9
PINTU_DAPUR = (0.0, 0.95)      # rentang x lubang pintu dapur di dinding belakang
JENDELA = (-0.35, 0.95, 0.95, 2.0)  # y0, y1, z0, z1 jendela dinding kiri

# titik penting untuk adegan
SOFA_X, SOFA_Y, DUDUK_Z = -1.8, 2.5, 0.59
ABAH_DUDUK = (-2.35, 2.42)
MEJA_KECIL = (-3.18, 2.45, 0.56)
KARPET = (-1.75, 1.05)
BUFET = (-1.8, -2.22)
MEJA_MAKAN = (1.55, 1.75, 0.74)
KULKAS = (3.0, 2.62)
KERANJANG = (2.95, 0.15)


def _r(d):
    return math.radians(d)


def _dinding_berlubang(nama, x0, x1, y0, y1, z0, z1, lubang, bahan, kol, sumbu="x"):
    """Dinding kotak dengan satu lubang persegi (pintu/jendela). lubang = (a0, a1, b0, b1) pada sumbu
    sepanjang dinding (a) dan tinggi (b). sumbu = arah panjang dinding."""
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


def buat(kol, kol_tg, tx):
    L = {}
    x0, x1 = LEBAR_X
    lantai = M.gambar("lantai_kayu", tx["lantai_kayu"], 0.5)
    B.lantai("lantai", 7.4, 5.8, (0, 0.25, 0), (2.6, 2.0), lantai, kol)
    pl = B.lantai("plafon", 7.4, 5.8, (0, 0.25, TINGGI), (1, 1), M.polos("plafon", "#f3ead6", 0.9), kol)
    pl.rotation_euler = (math.pi, 0, 0)
    cat = M.gambar("dinding", tx["dinding"], 0.9)
    cat_luar = M.polos("cat_luar", "#e8d6b0", 0.85)
    plint = M.polos("plint", "#6e4a30", 0.5)

    # dinding belakang dengan pintu dapur
    _dinding_berlubang("dinding_belakang", x0, x1, Y_BELAKANG, Y_BELAKANG + 0.1, 0, TINGGI, (PINTU_DAPUR[0], PINTU_DAPUR[1], 0, 2.1), cat, kol)
    # dinding depan, kanan
    B.kotak_uv("dinding_depan", (7.3, 0.1, TINGGI), (0, Y_DEPAN - 0.05, TINGGI / 2), cat, None, kol)
    B.kotak_uv("dinding_kanan", (0.1, 5.6, TINGGI), (x1 + 0.05, 0.25, TINGGI / 2), cat, None, kol)
    # dinding kiri dengan jendela: dalam (cat) dan luar (cat rumah)
    jy0, jy1, jz0, jz1 = JENDELA
    _dinding_berlubang("dinding_kiri", x0 - 0.06, x0, Y_DEPAN, Y_BELAKANG + 0.1, 0, TINGGI, (jy0, jy1, jz0, jz1), cat, kol, sumbu="y")
    _dinding_berlubang("dinding_kiri_luar", x0 - 0.16, x0 - 0.06, Y_DEPAN - 0.3, Y_BELAKANG + 0.3, 0, TINGGI + 0.1, (jy0, jy1, jz0, jz1), cat_luar, kol, sumbu="y")
    # plint (list bawah dinding)
    B.kotak("plint_belakang_kiri", (PINTU_DAPUR[0] - x0, 0.03, 0.1), ((x0 + PINTU_DAPUR[0]) / 2, Y_BELAKANG - 0.015, 0.05), 0.005, bahan=plint, koleksi=kol)
    B.kotak("plint_belakang_kanan", (x1 - PINTU_DAPUR[1], 0.03, 0.1), ((x1 + PINTU_DAPUR[1]) / 2, Y_BELAKANG - 0.015, 0.05), 0.005, bahan=plint, koleksi=kol)
    B.kotak("plint_kiri", (0.03, 5.5, 0.1), (x0 + 0.015, 0.25, 0.05), 0.005, bahan=plint, koleksi=kol)
    # kusen pintu dapur
    kayu = M.polos("kayu_kusen", "#7b4a2a", 0.55)
    for sx in PINTU_DAPUR:
        B.kotak(f"kusen_pintu_{sx}", (0.08, 0.16, 2.12), (sx, Y_BELAKANG + 0.05, 1.06), 0.01, bahan=kayu, koleksi=kol)
    B.kotak("kusen_pintu_atas", (PINTU_DAPUR[1] - PINTU_DAPUR[0] + 0.16, 0.16, 0.08), (sum(PINTU_DAPUR) / 2, Y_BELAKANG + 0.05, 2.12), 0.01, bahan=kayu, koleksi=kol)

    _ruang_keluarga(L, kol, kol_tg, tx, kayu)
    _ruang_makan(L, kol, kol_tg, tx, kayu)
    _dapur(L, kol, kol_tg, tx, kayu)
    _luar(L, kol, kol_tg, tx, kayu)
    _cahaya(L, kol_tg)
    return L


def _ruang_keluarga(L, kol, kol_tg, tx, kayu):
    sofa = M.gambar("kain_sofa", tx["kain_sofa"], 0.85, ulang=(3, 3))
    kaki = M.polos("kaki_sofa", "#4a2e1c", 0.5)
    sx, sy = SOFA_X, SOFA_Y
    # kaki sofa 24 cm supaya kolongnya bisa diintip
    B.kotak_uv("sofa_alas", (2.3, 0.9, 0.18), (sx, sy, 0.33), sofa, None, kol, tumpul=0.05)
    for i, x in enumerate((-0.55, 0.55)):
        B.kotak_uv(f"sofa_dudukan_{i}", (1.08, 0.78, 0.16), (sx + x, sy - 0.04, 0.5), sofa, None, kol, tumpul=0.07)
    B.kotak_uv("sofa_sandaran", (2.3, 0.26, 0.62), (sx, sy + 0.34, 0.86), sofa, None, kol, tumpul=0.09)
    for s in (-1, 1):
        B.kotak_uv(f"sofa_lengan_{s}", (0.2, 0.9, 0.4), (sx + s * 1.1, sy, 0.64), sofa, None, kol, tumpul=0.08)
        for t in (-1, 1):
            B.kotak(f"sofa_kaki_{s}_{t}", (0.06, 0.06, 0.24), (sx + s * 1.05, sy + t * 0.38, 0.12), 0.01, bahan=kaki, koleksi=kol)
    # barang di kolong sofa: kelereng, kaus kaki, kerupuk tua (ditemukan Kak Nayla)
    L["kolong"] = {}
    kel = []
    for k, (dx, dy, warna) in enumerate(((0.0, 0.0, "#3d8fd9"), (0.07, 0.04, "#e2533a"), (-0.05, 0.06, "#3fae6a"), (0.03, -0.06, "#f2c230"))):
        kel.append(B.bola(f"kelereng_{k}", 0.022, (sx + 0.35 + dx, sy - 0.25 + dy, 0.022), (1, 1, 1),
                          M.kaca(f"kelereng_{k}_kaca", warna, 0.02), None, kol_tg))
    L["kolong"]["kelereng"] = kel
    kaus = B.kotak("kaus_kaki", (0.09, 0.26, 0.03), (sx - 0.1, sy - 0.2, 0.016), 0.014, bahan=M.polos("kaus_kaki_bahan", "#f1ece0", 0.9), koleksi=kol)
    kaus.rotation_euler = (0, 0, _r(35))
    B.kotak("kaus_kaki_garis", (0.092, 0.05, 0.032), (sx - 0.1 - 0.06, sy - 0.2 + 0.08, 0.016), 0.012, bahan=M.polos("kaus_kaki_garis_b", "#d9534f", 0.9), koleksi=kol).rotation_euler = (0, 0, _r(35))
    L["kolong"]["kaus"] = kaus
    krp = B.silinder("kerupuk_tua", 0.075, 0.012, (sx - 0.62, sy - 0.22, 0.008), bahan=M.gambar("kerupuk_tua_b", tx["kerupuk_tua"], 0.8), koleksi=kol)
    for v in krp.data.vertices:
        v.co.x *= 1.0 + 0.12 * math.sin(v.co.y * 40)
    _uv_atas(krp, 0.17, 0.17)
    L["kolong"]["kerupuk"] = krp
    B.kotak("debu_kolong", (2.1, 0.8, 0.002), (sx, sy, 0.001), 0, bahan=M.polos("debu", "#8a7a66", 0.95), koleksi=kol)
    # tiga bantal sandaran yang nanti diangkat Arga
    bantal = M.gambar("kain_bantal", tx["kain_bantal"], 0.85, ulang=(1.5, 1.5))
    L["bantal"] = []
    for i, x in enumerate((-0.68, 0.0, 0.68)):
        ob = B.kotak_uv(f"bantal_{i}", (0.5, 0.16, 0.42), (sx + x, sy + 0.16, 0.84), bantal, None, kol, tumpul=0.07)
        ob.rotation_euler = (_r(-14), 0, _r((-1, 1, -1)[i] * 3))
        L["bantal"].append(ob)

    # meja kecil di samping sofa, lampu meja dan kotak remot yang kosong
    mx, my, mz = MEJA_KECIL
    jati = M.polos("kayu_jati", "#8a5530", 0.45, kilap=0.2)
    B.kotak("meja_kecil_atas", (0.5, 0.5, 0.05), (mx, my, mz - 0.025), 0.012, bahan=jati, koleksi=kol)
    B.kotak("meja_kecil_rak", (0.44, 0.44, 0.03), (mx, my, 0.2), 0.01, bahan=jati, koleksi=kol)
    for a in (-1, 1):
        for b in (-1, 1):
            B.kotak(f"meja_kecil_kaki_{a}_{b}", (0.04, 0.04, mz - 0.05), (mx + a * 0.21, my + b * 0.21, (mz - 0.05) / 2), 0.008, bahan=jati, koleksi=kol)
    B.kotak("buku_rak_meja", (0.26, 0.2, 0.06), (mx, my, 0.245), 0.006, bahan=M.polos("buku_rak", "#3d6aa8", 0.6), koleksi=kol)
    # lampu meja (sumber cahaya yang terlihat)
    B.silinder("lampu_meja_kaki", 0.07, 0.04, (mx - 0.08, my + 0.1, mz + 0.02), bahan=M.polos("kuningan", "#b8893a", 0.3, kilap=0.4), koleksi=kol)
    B.silinder("lampu_meja_tiang", 0.012, 0.32, (mx - 0.08, my + 0.1, mz + 0.18), bahan=M.polos("kuningan2", "#b8893a", 0.3), koleksi=kol)
    kap = B.silinder("lampu_meja_kap", 0.15, 0.2, (mx - 0.08, my + 0.1, mz + 0.42), jari_atas=0.09,
                     bahan=_kap_menyala("kap_meja", "#f6d9a2", 2.2), koleksi=kol, tutup=False)
    kap.modifiers.new("tebal", "SOLIDIFY").thickness = 0.01
    B.bola("lampu_meja_bohlam", 0.04, (mx - 0.08, my + 0.1, mz + 0.38), bahan=M.cahaya("bohlam_meja", "#ffe3b0", 30), koleksi=kol_tg)
    L["titik_meja"] = R.lampu_titik("cahaya_lampu_meja", (mx - 0.08, my + 0.1, mz + 0.38), "#ffb866", watt=28, jari=0.05, koleksi=kol_tg)
    # kotak remot kayu bertulisan REMOT (kosong) dan tatakan gelas
    kr = M.gambar("kotak_remot", tx["kotak_remot"], 0.6)
    B.kotak("kotak_remot_dasar", (0.2, 0.09, 0.02), (mx + 0.1, my - 0.13, mz + 0.01), 0.004, bahan=M.polos("kotak_remot_kayu", "#8c5c34", 0.6), koleksi=kol)
    B.kotak("kotak_remot_dinding_b", (0.2, 0.015, 0.07), (mx + 0.1, my - 0.09, mz + 0.035), 0.003, bahan=M.polos("kotak_remot_kayu2", "#8c5c34", 0.6), koleksi=kol)
    B.bidang("kotak_remot_depan", 0.2, 0.07, (mx + 0.1, my - 0.178, mz + 0.035), (0, 0, 0), kr, None, kol)
    B.kotak("kotak_remot_dinding_d", (0.2, 0.012, 0.07), (mx + 0.1, my - 0.172, mz + 0.035), 0.003, bahan=M.polos("kotak_remot_kayu3", "#8c5c34", 0.6), koleksi=kol)
    for s in (-1, 1):
        B.kotak(f"kotak_remot_sisi_{s}", (0.012, 0.09, 0.07), (mx + 0.1 + s * 0.094, my - 0.13, mz + 0.035), 0.003, bahan=M.polos(f"kotak_remot_s{s}", "#8c5c34", 0.6), koleksi=kol)
    B.silinder("tatakan", 0.05, 0.008, (mx + 0.12, my + 0.12, mz + 0.004), bahan=M.polos("tatakan", "#c94f3d", 0.7), koleksi=kol)

    # jam dinding di atas sofa: muka gambar, jarum 3D
    jx, jy, jz = -1.8, Y_BELAKANG - 0.03, 2.12
    bingkai = B.silinder("jam_bingkai", 0.2, 0.06, (jx, jy, jz), bahan=M.polos("jam_kayu", "#6a3f22", 0.45), koleksi=kol, tumpul=0.012)
    bingkai.rotation_euler = (math.pi / 2, 0, 0)
    B.bidang("jam_muka", 0.36, 0.36, (jx, jy - 0.035, jz), (0, 0, 0), M.gambar("muka_jam", tx["muka_jam"], 0.4, alpha=True), None, kol_tg)
    hitam = M.polos("jarum_hitam", "#231c18", 0.4)
    L["jarum"] = {}
    for nama, panjang, lebar, dy, bahan in (("jam", 0.09, 0.016, 0.04, hitam), ("menit", 0.13, 0.011, 0.045, hitam),
                                            ("detik", 0.15, 0.004, 0.05, M.polos("jarum_merah", "#c8281e", 0.4))):
        poros = B.kosong(f"poros_{nama}", (jx, jy - dy, jz), None, kol_tg)
        B.kotak(f"jarum_{nama}", (lebar, 0.004, panjang), (0, 0, panjang / 2 - 0.015), 0.001, bahan=bahan, induk=poros, koleksi=kol_tg)
        L["jarum"][nama] = poros
    B.silinder("jam_pusat", 0.012, 0.014, (jx, jy - 0.055, jz), bahan=M.polos("jam_pusat", "#c8281e", 0.4), koleksi=kol_tg).rotation_euler = (math.pi / 2, 0, 0)
    L["jam_muka"] = bpy.data.objects["jam_muka"]

    # foto keluarga dan lukisan
    for nama, gb, x, z, w, h in (("foto_keluarga", tx["foto_keluarga"], -0.95, 1.62, 0.44, 0.33), ("lukisan", tx["gambar_dinding"], -2.72, 1.6, 0.6, 0.38)):
        B.kotak(f"{nama}_bingkai", (w + 0.06, 0.03, h + 0.06), (x, Y_BELAKANG - 0.015, z), 0.008, bahan=kayu, koleksi=kol)
        B.bidang(f"{nama}_gambar", w, h, (x, Y_BELAKANG - 0.032, z), (0, 0, 0), M.gambar(nama, gb, 0.7), None, kol_tg)

    # karpet
    kp = B.kotak_uv("karpet", (2.8, 1.75, 0.02), (KARPET[0], KARPET[1], 0.01), None, None, kol, tumpul=0.005)
    _uv_atas(kp, 2.8, 1.75)
    kp.data.materials.append(M.gambar("karpet", tx["karpet"], 0.95))

    # bufet TV di dinding depan: dua laci (kiri) dan pintu lemari (kanan); TV di atasnya
    bx, by = BUFET
    bufet = M.polos("bufet", "#7a4a2a", 0.45, kilap=0.15)
    muka = M.polos("bufet_muka", "#8f5a34", 0.45, kilap=0.15)
    gagang = M.polos("gagang_kuningan", "#c9a04c", 0.3, kilap=0.4)
    # badan bufet: kiri pejal (laci), kanan berongga (lemari) supaya isinya terlihat saat pintu dibuka
    B.kotak("bufet_badan_kiri", (1.1, 0.46, 0.56), (bx - 0.5, by, 0.3), 0.015, bahan=bufet, koleksi=kol)
    for nama, uk, lok in (("bufet_belakang", (1.0, 0.03, 0.56), (bx + 0.55, by - 0.215, 0.3)),
                          ("bufet_dasar", (1.0, 0.44, 0.03), (bx + 0.55, by, 0.035)),
                          ("bufet_rak_tengah", (0.98, 0.4, 0.02), (bx + 0.55, by, 0.33)),
                          ("bufet_sisi_kanan", (0.03, 0.46, 0.56), (bx + 1.035, by, 0.3))):
        B.kotak(nama, uk, lok, 0.006, bahan=bufet, koleksi=kol)
    B.kotak("bufet_atas", (2.16, 0.5, 0.04), (bx, by, 0.6), 0.01, bahan=bufet, koleksi=kol)
    yd = by + 0.235
    L["laci"] = []
    for i, z in enumerate((0.47, 0.3)):
        laci = B.kosong(f"laci_{i}", (bx - 0.55, yd, z), None, kol)
        B.kotak(f"laci_muka_{i}", (0.92, 0.03, 0.15), (0, 0, 0), 0.01, bahan=muka, induk=laci, koleksi=kol)
        B.kotak(f"laci_gagang_{i}", (0.16, 0.03, 0.025), (0, 0.025, 0.0), 0.008, bahan=gagang, induk=laci, koleksi=kol)
        # isi laci: dasar dengan barang kecil (terlihat saat laci ditarik)
        B.kotak(f"laci_dasar_{i}", (0.86, 0.4, 0.02), (0, -0.22, -0.06), 0.004, bahan=bufet, induk=laci, koleksi=kol)
        for k, (w, warna) in enumerate(((0.16, "#e8e2d0"), (0.1, "#3d7fbf"), (0.2, "#d9534f"), (0.08, "#f2c230"))):
            B.kotak(f"laci_isi_{i}_{k}", (w, 0.12, 0.04), (-0.3 + k * 0.2, -0.2, -0.03), 0.01, bahan=M.polos(f"laci_isi_{i}_{k}", warna, 0.6), induk=laci, koleksi=kol)
        L["laci"].append(laci)
    B.kotak("laci_bawah", (0.92, 0.03, 0.12), (bx - 0.55, yd, 0.13), 0.01, bahan=muka, koleksi=kol)
    engsel = B.kosong("lemari_engsel", (bx + 1.02, yd + 0.01, 0.31), None, kol)
    B.kotak("lemari_pintu", (0.98, 0.03, 0.54), (-0.5, 0, 0), 0.012, bahan=muka, induk=engsel, koleksi=kol)
    B.kotak("lemari_gagang", (0.025, 0.03, 0.14), (-0.9, 0.025, 0.05), 0.008, bahan=gagang, induk=engsel, koleksi=kol)
    L["lemari"] = engsel
    for k, warna in enumerate(("#c94f3d", "#3d6aa8", "#5fa06b", "#e5b04a", "#8a5ab0")):
        B.kotak(f"lemari_isi_{k}", (0.06, 0.24, 0.24), (bx + 0.2 + k * 0.08, by - 0.02, 0.48), 0.008, bahan=M.polos(f"lemari_isi_{k}", warna, 0.6), koleksi=kol)
    B.kotak("lemari_album", (0.4, 0.3, 0.12), (bx + 0.6, by - 0.02, 0.11), 0.01, bahan=M.polos("lemari_album_b", "#6a4a8a", 0.6), koleksi=kol)
    B.kotak("lemari_kotak_kue", (0.26, 0.26, 0.14), (bx + 0.85, by - 0.02, 0.12), 0.02, bahan=M.polos("kaleng_kue", "#2f5fa8", 0.3, kilap=0.3), koleksi=kol)
    # TV
    hitam_tv = M.polos("tv_bingkai", "#141416", 0.25, kilap=0.4)
    B.kotak("tv_kaki", (0.4, 0.2, 0.03), (bx, by, 0.635), 0.01, bahan=hitam_tv, koleksi=kol)
    B.kotak("tv_leher", (0.08, 0.05, 0.12), (bx, by + 0.02, 0.7), 0.01, bahan=hitam_tv, koleksi=kol)
    B.kotak("tv_badan", (1.36, 0.07, 0.8), (bx, by, 1.16), 0.02, bahan=hitam_tv, koleksi=kol)
    layar = M.gambar("layar_drama", tx["layar_drama"], 0.3, emisi=2.2)
    L["layar"] = B.bidang("tv_layar", 1.28, 0.72, (bx, by + 0.037, 1.16), (0, 0, math.pi), layar, None, kol_tg)
    pita = M.gambar("teks_berjalan", tx["teks_berjalan"], 0.3, emisi=2.4, ulang=(0.5, 1))
    L["pita"] = B.bidang("tv_pita", 1.28, 0.065, (bx, by + 0.039, 0.835), (0, 0, math.pi), pita, None, kol_tg)
    L["pita_bahan"] = pita
    # speaker dan pot tanaman di atas bufet
    B.kotak("speaker_kiri", (0.12, 0.14, 0.3), (bx - 0.88, by, 0.77), 0.02, bahan=hitam_tv, koleksi=kol)
    _pot_tanaman("pot_bufet", (bx + 0.9, by, 0.62), kol, 0.7)

    # tas sekolah Arga bersandar di lengan sofa (tutupnya bisa dibuka)
    tas = M.gambar("tas_sekolah", tx["tas_sekolah"], 0.75)
    tx_, ty_ = -0.38, 2.28
    B.kotak_uv("tas_badan", (0.42, 0.22, 0.5), (tx_, ty_, 0.26), tas, None, kol, tumpul=0.06)
    for k, warna in enumerate(("#e8e2d0", "#c94f3d", "#3d6aa8")):
        B.kotak(f"tas_buku_{k}", (0.32, 0.03, 0.4), (tx_ - 0.04 + k * 0.04, ty_ - 0.03 + k * 0.05, 0.3), 0.005, bahan=M.polos(f"tas_buku_{k}", warna, 0.6), koleksi=kol)
    tutup = B.kosong("tas_tutup_engsel", (tx_, ty_ + 0.1, 0.52), None, kol)
    B.kotak_uv("tas_tutup", (0.44, 0.24, 0.05), (0, -0.11, 0.0), M.polos("tas_tutup_bahan", "#2f6fae", 0.7), tutup, kol, tumpul=0.02)
    L["tas_tutup"] = tutup
    L["tas"] = (tx_, ty_)

    # lampu plafon ruang keluarga (terlihat)
    B.silinder("lampu_plafon_dasar", 0.2, 0.03, (-1.75, 0.9, TINGGI - 0.015), bahan=M.polos("plafon_logam", "#d8d0c0", 0.4), koleksi=kol)
    B.bola("lampu_plafon_kubah", 0.2, (-1.75, 0.9, TINGGI - 0.03), (1, 1, 0.45), M.cahaya("kubah_plafon", "#fff1d6", 6), None, kol_tg)
    L["titik_plafon"] = R.lampu_titik("cahaya_plafon", (-1.75, 0.9, TINGGI - 0.2), "#ffd9a8", watt=70, jari=0.18, koleksi=kol_tg)


def _ruang_makan(L, kol, kol_tg, tx, kayu):
    mx, my, mz = MEJA_MAKAN
    taplak = M.polos("taplak_makan", "#f2e6cc", 0.8)
    B.kotak("meja_makan_atas", (1.5, 0.86, 0.05), (mx, my, mz - 0.025), 0.012, bahan=taplak, koleksi=kol)
    B.kotak("meja_makan_juntai", (1.52, 0.88, 0.16), (mx, my, mz - 0.1), 0.01, bahan=M.polos("taplak_juntai", "#e8d8b8", 0.8), koleksi=kol)
    for a in (-1, 1):
        for b in (-1, 1):
            B.kotak(f"meja_makan_kaki_{a}_{b}", (0.06, 0.06, mz - 0.15), (mx + a * 0.68, my + b * 0.36, (mz - 0.15) / 2), 0.01, bahan=kayu, koleksi=kol)
    # kursi di belakang meja (tempat Kak Nayla) dan di samping
    for i, (cx, cy, rz) in enumerate(((mx + 0.05, my + 0.62, 0), (mx - 0.95, my, 90), (mx + 0.95, my, -90))):
        induk = B.kosong(f"kursi_{i}", (cx, cy, 0), None, kol)
        induk.rotation_euler = (0, 0, _r(rz))
        B.kotak(f"kursi_dudukan_{i}", (0.46, 0.44, 0.05), (0, 0, 0.46), 0.01, bahan=kayu, induk=induk, koleksi=kol)
        B.kotak(f"kursi_sandaran_{i}", (0.46, 0.05, 0.5), (0, 0.2, 0.74), 0.01, bahan=kayu, induk=induk, koleksi=kol)
        for a in (-1, 1):
            for b in (-1, 1):
                B.kotak(f"kursi_kaki_{i}_{a}_{b}", (0.04, 0.04, 0.44), (a * 0.2, b * 0.19, 0.22), 0.006, bahan=kayu, induk=induk, koleksi=kol)
    # isi meja: teh manis, piring pisang goreng, HP Kak Nayla
    B.silinder("gelas_teh", 0.045, 0.12, (mx - 0.25, my - 0.1, mz + 0.06), bahan=M.kaca("kaca_teh", "#fff8ee"), koleksi=kol_tg).visible_shadow = False
    B.silinder("isi_teh", 0.04, 0.08, (mx - 0.25, my - 0.1, mz + 0.045), bahan=M.polos("teh", "#8a3f12", 0.1), koleksi=kol_tg)
    B.silinder("piring_pisang", 0.15, 0.02, (mx + 0.35, my - 0.05, mz + 0.01), bahan=M.polos("piring_putih", "#fbfbf6", 0.3, kilap=0.3), koleksi=kol, tumpul=0.008)
    pisang = M.polos("pisang_goreng", "#c98a2e", 0.6)
    for k, (dx, dy, rz) in enumerate(((-0.05, -0.02, 20), (0.05, 0.03, -30), (0.0, 0.06, 70))):
        ob = B.kotak(f"pisang_{k}", (0.12, 0.05, 0.035), (mx + 0.35 + dx, my - 0.05 + dy, mz + 0.04 + k * 0.012), 0.015, bahan=pisang, koleksi=kol)
        ob.rotation_euler = (0, 0, _r(rz))
    # lampu gantung ruang makan (terlihat)
    kap = B.silinder("lampu_makan_kap", 0.26, 0.18, (mx, my, 2.12), jari_atas=0.06, bahan=M.polos("kap_makan", "#c45a2c", 0.45), koleksi=kol, tutup=False)
    kap.modifiers.new("tebal", "SOLIDIFY").thickness = 0.012
    B.silinder("tali_lampu_makan", 0.008, TINGGI - 2.2, (mx, my, 2.2 + (TINGGI - 2.2) / 2), bahan=M.polos("tali_hitam", "#2b2b2b", 0.4), koleksi=kol)
    B.bola("bohlam_makan", 0.055, (mx, my, 2.04), (1, 1, 1.15), M.cahaya("bohlam_makan_c", "#ffe1a8", 24), None, kol_tg)
    L["titik_makan"] = R.lampu_titik("cahaya_makan", (mx, my, 1.98), "#ffbe73", watt=75, jari=0.06, koleksi=kol_tg)
    # kalender
    B.bidang("kalender", 0.3, 0.42, (2.3, Y_BELAKANG - 0.01, 1.6), (0, 0, 0), M.gambar("kalender", tx["kalender"], 0.7), None, kol)

    # kulkas dua pintu: freezer di atas (bisa dibuka, ada isinya), pintu bawah tertutup
    kx, ky = KULKAS
    putih = M.polos("kulkas_badan", "#e6eef0", 0.3, kilap=0.3)
    dalam = M.polos("kulkas_dalam", "#f4f8fa", 0.4)
    w, d, h = 0.76, 0.66, 1.86
    yf = ky - d / 2  # muka depan
    # dinding badan (berongga di bagian freezer)
    B.kotak("kulkas_bawah", (w, d, 1.2), (kx, ky, 0.62), 0.03, bahan=putih, koleksi=kol)
    B.kotak("kulkas_atas_tutup", (w, d, 0.06), (kx, ky, h - 0.03), 0.02, bahan=putih, koleksi=kol)
    B.kotak("kulkas_belakang", (w, 0.05, 0.66), (kx, ky + d / 2 - 0.025, 1.52), 0.01, bahan=putih, koleksi=kol)
    for s in (-1, 1):
        B.kotak(f"kulkas_sisi_{s}", (0.05, d, 0.66), (kx + s * (w / 2 - 0.025), ky, 1.52), 0.01, bahan=putih, koleksi=kol)
    B.kotak("freezer_lapis_bawah", (w - 0.1, d - 0.06, 0.04), (kx, ky + 0.02, 1.24), 0.005, bahan=dalam, koleksi=kol)
    B.kotak("freezer_lapis_belakang", (w - 0.1, 0.02, 0.6), (kx, ky + d / 2 - 0.06, 1.52), 0.005, bahan=dalam, koleksi=kol)
    es_dinding = M.gambar("es_dinding", tx["bunga_es"], 0.6, alpha=True)
    B.bidang("freezer_bunga_es", w - 0.12, 0.56, (kx, ky + d / 2 - 0.072, 1.53), (0, 0, 0), es_dinding, None, kol_tg)
    B.kotak("freezer_rak", (w - 0.12, d - 0.12, 0.015), (kx, ky + 0.03, 1.5), 0.004, bahan=M.kaca("kaca_rak", "#eaf6ff", 0.1), koleksi=kol_tg)
    # isi freezer: dua cetakan es batu di rak bawah, remot beku di sebelahnya, bungkus nugget di rak atas
    cetakan = M.polos("cetakan_es", "#9fd3e8", 0.2)
    esb = _bahan_es()
    L["es_batu"] = []
    for c, cx in enumerate((kx - 0.2, kx - 0.04)):
        B.kotak(f"cetakan_{c}", (0.14, 0.3, 0.035), (cx, ky + 0.02, 1.278), 0.006, bahan=cetakan, koleksi=kol)
        for i in range(2):
            for j in range(5):
                ob = B.kotak(f"es_{c}_{i}_{j}", (0.05, 0.045, 0.04), (cx - 0.03 + i * 0.06, ky - 0.09 + j * 0.055, 1.31), 0.008, bahan=esb, koleksi=kol_tg)
                L["es_batu"].append(ob)
    B.kotak("bungkus_nugget", (0.26, 0.16, 0.06), (kx - 0.1, ky + 0.05, 1.54), 0.015, bahan=M.polos("bungkus_nugget", "#e2582c", 0.5), koleksi=kol)
    B.kotak("bungkus_sayur", (0.2, 0.14, 0.08), (kx + 0.16, ky + 0.08, 1.55), 0.02, bahan=M.polos("bungkus_sayur", "#5fa06b", 0.5), koleksi=kol)
    # lampu kecil dalam freezer (terlihat saat pintu dibuka)
    B.kotak("freezer_lampu", (0.1, 0.04, 0.02), (kx, ky - 0.05, h - 0.075), 0.008, bahan=M.cahaya("freezer_lampu_c", "#e6f4ff", 12), koleksi=kol_tg)
    L["titik_freezer"] = R.lampu_titik("cahaya_freezer", (kx, ky - 0.1, h - 0.12), "#d8ecff", watt=10, jari=0.05, koleksi=kol_tg)
    # pintu freezer berengsel di sisi kanan
    engsel = B.kosong("freezer_engsel", (kx + w / 2, yf - 0.02, 1.53), None, kol)
    B.kotak("freezer_pintu", (w, 0.05, 0.62), (-w / 2, -0.005, 0), 0.03, bahan=putih, induk=engsel, koleksi=kol)
    B.kotak("freezer_pintu_dalam", (w - 0.1, 0.03, 0.5), (-w / 2, 0.035, 0), 0.01, bahan=dalam, induk=engsel, koleksi=kol)
    B.kotak("freezer_gagang", (0.03, 0.05, 0.22), (-w + 0.06, -0.05, -0.12), 0.012, bahan=M.polos("gagang_kulkas", "#9aa4a8", 0.3), induk=engsel, koleksi=kol)
    L["freezer"] = engsel
    B.kotak("kulkas_garis", (w, 0.01, 0.02), (kx, yf - 0.002, 1.215), 0.002, bahan=M.polos("garis_kulkas", "#9aa4a8", 0.4), koleksi=kol)
    B.kotak("kulkas_gagang_bawah", (0.03, 0.05, 0.34), (kx - w / 2 + 0.06, yf - 0.03, 0.95), 0.012, bahan=M.polos("gagang_kulkas2", "#9aa4a8", 0.3), koleksi=kol)
    # magnet hiasan
    for k, (dx, dz, warna) in enumerate(((-0.15, 0.9, "#f2c230"), (0.12, 0.75, "#d9534f"), (-0.05, 0.6, "#3d7fbf"))):
        B.silinder(f"magnet_{k}", 0.035, 0.015, (kx + dx, yf - 0.008, dz), bahan=M.polos(f"magnet_{k}", warna, 0.4), koleksi=kol).rotation_euler = (math.pi / 2, 0, 0)

    # keranjang cucian di dekat dinding kanan, berisi baju
    gx, gy = KERANJANG
    anyam = M.polos("keranjang", "#c9a46a", 0.8)
    B.silinder("keranjang_badan", 0.3, 0.5, (gx, gy, 0.25), jari_atas=0.33, bahan=anyam, koleksi=kol, tutup=True)
    rim = B.silinder("keranjang_bibir", 0.335, 0.04, (gx, gy, 0.5), bahan=M.polos("keranjang_bibir", "#a8834a", 0.7), koleksi=kol)
    L["cucian"] = []
    for k, (warna, dx, dy) in enumerate((("#f4f1e8", -0.1, 0.05), ("#4f8fc9", 0.1, -0.05), ("#e86a5a", 0.0, 0.08))):
        ob = B.bola(f"cucian_{k}", 0.16, (gx + dx, gy + dy, 0.5), (1.1, 1.0, 0.45), M.polos(f"cucian_{k}", warna, 0.9), None, kol)
        L["cucian"].append(ob)
    # kaos yang diangkat Bunda (lembaran)
    kaos = B.kotak_uv("kaos_diangkat", (0.42, 0.03, 0.46), (gx, gy, 0.5), M.gambar("kaos_diangkat", tx["kaos_cucian"], 0.9), None, kol, tumpul=0.02)
    L["kaos_diangkat"] = kaos


def _dapur(L, kol, kol_tg, tx, kayu):
    """Dapur di balik pintu: terlihat sedikit dari ruang tengah, lampunya terang."""
    y0 = Y_BELAKANG + 0.1
    B.kotak("dapur_lantai", (3.0, 2.4, 0.01), (0.5, y0 + 1.2, -0.004), 0, bahan=M.polos("ubin_dapur", "#d8cfc0", 0.5), koleksi=kol)
    keramik = M.polos("keramik_dapur", "#9ec9b4", 0.35)
    B.kotak("dapur_dinding_b", (3.0, 0.1, TINGGI), (0.5, y0 + 2.4, TINGGI / 2), 0, bahan=keramik, koleksi=kol)
    for s in (-1, 1):
        B.kotak(f"dapur_dinding_{s}", (0.1, 2.4, TINGGI), (0.5 + s * 1.5, y0 + 1.2, TINGGI / 2), 0, bahan=keramik, koleksi=kol)
    B.kotak("dapur_plafon", (3.0, 2.4, 0.05), (0.5, y0 + 1.2, TINGGI), 0, bahan=M.polos("plafon_dapur", "#f3ead6", 0.9), koleksi=kol)
    putih = M.polos("lemari_dapur", "#f0ebe0", 0.5)
    B.kotak("dapur_meja", (2.6, 0.6, 0.86), (0.5, y0 + 2.05, 0.43), 0.02, bahan=putih, koleksi=kol)
    B.kotak("dapur_meja_atas", (2.65, 0.65, 0.05), (0.5, y0 + 2.05, 0.88), 0.01, bahan=M.polos("granit_dapur", "#5d6b6a", 0.3), koleksi=kol)
    B.kotak("kompor", (0.6, 0.4, 0.08), (0.45, y0 + 2.0, 0.94), 0.02, bahan=M.polos("kompor", "#2c2c30", 0.3), koleksi=kol)
    panci = B.silinder("panci", 0.16, 0.2, (0.45, y0 + 2.0, 1.08), bahan=M.polos("panci", "#c8ccd0", 0.2, kilap=0.5), koleksi=kol, tumpul=0.01)
    B.silinder("panci_tutup", 0.165, 0.03, (0.45, y0 + 2.0, 1.2), jari_atas=0.08, bahan=M.polos("panci_tutup", "#b0b4b8", 0.25), koleksi=kol)
    for k, (x, warna) in enumerate(((-0.3, "#e07a3a"), (-0.15, "#5fa06b"), (1.2, "#d9534f"))):
        B.silinder(f"toples_dapur_{k}", 0.06, 0.16, (x, y0 + 2.15, 0.99), bahan=M.polos(f"toples_dapur_{k}", warna, 0.4), koleksi=kol)
    B.kotak("rak_dapur", (1.6, 0.3, 0.6), (0.5, y0 + 2.2, 1.9), 0.02, bahan=putih, koleksi=kol)
    # lampu dapur (bohlam telanjang yang terlihat dari ruang tengah)
    B.silinder("fiting_dapur", 0.03, 0.06, (0.45, y0 + 0.9, TINGGI - 0.06), bahan=M.polos("fiting", "#e8e0d0", 0.4), koleksi=kol)
    B.bola("bohlam_dapur", 0.06, (0.45, y0 + 0.9, TINGGI - 0.14), (1, 1, 1.2), M.cahaya("bohlam_dapur_c", "#fff0d0", 30), None, kol_tg)
    L["titik_dapur"] = R.lampu_titik("cahaya_dapur", (0.45, y0 + 0.9, TINGGI - 0.3), "#ffd8a0", watt=110, jari=0.06, koleksi=kol_tg)


def _luar(L, kol, kol_tg, tx, kayu):
    """Halaman samping, rumah tetangga dan langit, terlihat lewat jendela kiri."""
    x0 = LEBAR_X[0]
    jy0, jy1, jz0, jz1 = JENDELA
    # kusen jendela, kaca dan tirai
    for nama, ukuran, lokasi in (("jendela_bawah", (0.2, jy1 - jy0 + 0.14, 0.06), (x0 - 0.08, (jy0 + jy1) / 2, jz0 - 0.03)),
                                 ("jendela_atas", (0.2, jy1 - jy0 + 0.14, 0.06), (x0 - 0.08, (jy0 + jy1) / 2, jz1 + 0.03)),
                                 ("jendela_kiri", (0.2, 0.07, jz1 - jz0), (x0 - 0.08, jy0 - 0.035, (jz0 + jz1) / 2)),
                                 ("jendela_kanan", (0.2, 0.07, jz1 - jz0), (x0 - 0.08, jy1 + 0.035, (jz0 + jz1) / 2)),
                                 ("jendela_tengah", (0.06, 0.05, jz1 - jz0), (x0 - 0.08, (jy0 + jy1) / 2, (jz0 + jz1) / 2))):
        B.kotak(nama, ukuran, lokasi, 0.01, bahan=kayu, koleksi=kol)
    tirai = M.polos("tirai_ruang", "#e9c46a", 0.85)
    L["tirai"] = []
    for s, y in ((-1, jy0 - 0.12), (1, jy1 + 0.12)):
        ob = B.kotak(f"tirai_{s}", (0.04, 0.32, jz1 - jz0 + 0.5), (x0 + 0.08, y, (jz0 + jz1) / 2 + 0.1), 0.02, bahan=tirai, koleksi=kol)
        L["tirai"].append(ob)
    B.silinder("rel_tirai", 0.015, jy1 - jy0 + 1.0, (x0 + 0.12, (jy0 + jy1) / 2, jz1 + 0.38), bahan=kayu, koleksi=kol).rotation_euler = (math.pi / 2, 0, 0)

    # tanah, pagar, lampu jalan, pohon
    B.kotak("tanah", (12, 14, 0.02), (x0 - 6.2, 0.5, -0.02), 0, bahan=M.polos("rumput", "#3c5a34", 0.9), koleksi=kol)
    B.kotak("jalan_setapak", (1.2, 14, 0.02), (x0 - 2.6, 0.5, -0.005), 0, bahan=M.polos("paving", "#8a8478", 0.8), koleksi=kol)
    pagar = M.polos("pagar", "#e8e2d4", 0.6)
    for k in range(14):
        B.kotak(f"pagar_{k}", (0.06, 0.08, 0.9), (x0 - 4.4, -3.2 + k * 0.5, 0.45), 0.01, bahan=pagar, koleksi=kol)
    B.kotak("pagar_palang", (0.04, 7.0, 0.06), (x0 - 4.4, 0.05, 0.7), 0.01, bahan=pagar, koleksi=kol)
    # lampu jalan (sumber cahaya luar yang terlihat)
    lx, ly = x0 - 3.6, -1.9
    B.silinder("tiang_lampu_jalan", 0.04, 2.6, (lx, ly, 1.3), bahan=M.polos("tiang", "#2c3238", 0.4), koleksi=kol)
    B.kotak("kepala_lampu_jalan", (0.3, 0.16, 0.08), (lx + 0.12, ly, 2.62), 0.02, bahan=M.polos("kepala_lampu", "#2c3238", 0.4), koleksi=kol)
    B.kotak("kaca_lampu_jalan", (0.24, 0.12, 0.02), (lx + 0.12, ly, 2.575), 0.005, bahan=M.cahaya("lampu_jalan_c", "#ffcf8a", 25), koleksi=kol_tg)
    R.lampu_titik("cahaya_lampu_jalan", (lx + 0.12, ly, 2.45), "#ffb866", watt=160, jari=0.1, koleksi=kol_tg)
    daun = M.polos("daun_pohon", "#2f5a32", 0.8)
    B.silinder("batang_pohon", 0.12, 2.0, (x0 - 5.0, 2.2, 1.0), bahan=M.polos("batang", "#5a3a24", 0.8), koleksi=kol)
    L["pohon"] = []
    for k, (dx, dy, dz, r) in enumerate(((0, 0, 2.3, 0.8), (0.4, 0.3, 2.0, 0.55), (-0.4, -0.2, 2.1, 0.6), (0, 0.2, 2.75, 0.5))):
        L["pohon"].append(B.bola(f"daun_{k}", r, (x0 - 5.0 + dx, 2.2 + dy, dz), (1, 1, 0.85), daun, None, kol))
    # rumah tetangga menghadap rumah kita (sisi +x), jendela menyala dan orang di dalamnya
    hx = x0 - 6.6
    muka = M.gambar("rumah_tetangga", tx["rumah_tetangga"], 0.8)
    ob = B.bidang("rumah_tetangga", 6.0, 4.5, (hx, 0.5, 2.25), (0, 0, math.pi / 2), muka, None, kol)
    B.kotak("rumah_tetangga_badan", (3.0, 6.0, 3.2), (hx - 1.52, 0.5, 1.6), 0, bahan=M.polos("rumah_tetangga_b", "#a8987e", 0.8), koleksi=kol)
    jendela = M.gambar("jendela_tetangga", tx["jendela_tetangga"], 0.5, emisi=3.0)
    L["jendela_tetangga"] = []
    for k, (y, z) in enumerate(((-0.6, 1.45), (1.05, 1.45))):
        B.kotak(f"kusen_tetangga_{k}", (0.08, 1.2, 0.95), (hx + 0.02, y, z), 0.01, bahan=M.polos(f"kusen_tetangga_{k}", "#5a3a24", 0.5), koleksi=kol)
        B.bidang(f"kaca_tetangga_{k}", 1.08, 0.83, (hx + 0.07, y, z), (0, 0, math.pi / 2), jendela, None, kol_tg)
    R.lampu_bidang("cahaya_tetangga", (hx + 0.4, 0.2, 1.5), (x0, 0.2, 1.2), "#ffcf96", watt=60, ukuran=1.2, koleksi=kol_tg)
    # penghuni tetangga: tiga siluet balok gelap di jendela (lengan bisa diangkat saat Gol)
    gelap = M.polos("siluet_tetangga", "#2a1c18", 0.8)
    L["tetangga"] = []
    for k, (y, tinggi) in enumerate(((-0.85, 1.05), (-0.42, 1.12), (1.0, 1.08))):
        akar = B.kosong(f"tetangga_{k}", (hx + 0.14, y, 0.0), None, kol)
        B.kotak(f"tetangga_badan_{k}", (0.06, 0.3, 0.32), (0, 0, tinggi), 0.025, bahan=gelap, induk=akar, koleksi=kol_tg)
        B.kotak(f"tetangga_kepala_{k}", (0.06, 0.24, 0.24), (0, 0, tinggi + 0.3), 0.025, bahan=gelap, induk=akar, koleksi=kol_tg)
        lengan = []
        for s in (-1, 1):
            bahu = B.kosong(f"tetangga_bahu_{k}_{s}", (0, s * 0.18, tinggi + 0.12), akar, kol)
            B.kotak(f"tetangga_lengan_{k}_{s}", (0.05, 0.08, 0.28), (0, 0, -0.12), 0.02, bahan=gelap, induk=bahu, koleksi=kol_tg)
            lengan.append(bahu)
        L["tetangga"].append((akar, lengan))
    # langit malam dan bulan sabit
    langit = M.gambar("langit", tx["langit"], 1.0, emisi=1.0)
    B.bidang("langit_kiri", 34, 16, (x0 - 13, 0.5, 5), (0, 0, math.pi / 2), langit, None, kol_tg)
    B.bola("bulan", 0.45, (x0 - 11.5, -2.5, 6.2), (1, 0.3, 1), M.cahaya("bulan_c", "#fff6d0", 3), None, kol_tg)
    # atap rumah kita (terlihat dari luar)
    genteng = M.polos("genteng", "#9a3e2a", 0.7)
    atap = B.kotak("atap_kita", (1.6, 6.4, 0.12), (x0 - 0.5, 0.25, TINGGI + 0.45), 0.02, bahan=genteng, koleksi=kol)
    atap.rotation_euler = (0, _r(-28), 0)
    B.kotak("talang", (0.1, 6.4, 0.1), (x0 - 1.12, 0.25, TINGGI + 0.12), 0.02, bahan=M.polos("talang", "#4a4a4a", 0.5), koleksi=kol)
    _pot_tanaman("pot_luar_1", (x0 - 0.5, -1.4, 0.0), kol, 1.3)
    _pot_tanaman("pot_luar_2", (x0 - 0.5, 1.6, 0.0), kol, 1.1)


def _cahaya(L, kol_tg):
    # cahaya isi lembut dari arah kamera (supaya wajah terbaca) dan cahaya TV kebiruan
    L["isi"] = R.lampu_bidang("cahaya_isi", (0.2, -2.0, 2.3), (-0.6, 1.5, 0.9), "#ffeedd", watt=120, ukuran=3.0, koleksi=kol_tg)
    bx, by = BUFET
    L["cahaya_tv"] = R.lampu_bidang("cahaya_tv", (bx, by + 0.3, 1.16), (bx, 2.5, 1.0), "#b8a8ff", watt=35, ukuran=1.0, koleksi=kol_tg)
    bulan = bpy.data.lights.new("cahaya_bulan", "SUN")
    bulan.energy = 0.25
    bulan.color = (0.6, 0.7, 1.0)
    ob = bpy.data.objects.new("cahaya_bulan", bulan)
    kol_tg.objects.link(ob)
    ob.rotation_euler = (_r(50), 0, _r(-60))


def _kap_menyala(nama, hex_, kuat):
    """Kap lampu kain yang tembus cahaya (bercahaya lembut)."""
    m = M.polos(nama, hex_, 0.8)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = M.warna(hex_)
    p.inputs["Emission Strength"].default_value = kuat
    return m


def _bahan_es():
    m = M.kaca("es_batu_bahan", "#e8f8ff", kasar=0.15)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["IOR"].default_value = 1.2
    return m


def _uv_atas(ob, w, d):
    """UV dari tampak atas (0..1) untuk karpet."""
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uvl = me.uv_layers.active.data
    for p in me.polygons:
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl[li].uv = (co.x / w + 0.5, co.y / d + 0.5)


def _pot_tanaman(nama, lokasi, kol, skala=1.0):
    x, y, z = lokasi
    B.silinder(f"{nama}_pot", 0.12 * skala, 0.2 * skala, (x, y, z + 0.1 * skala), jari_atas=0.15 * skala,
               bahan=M.polos(f"{nama}_tanah_liat", "#b4532f", 0.7), koleksi=kol)
    daun = M.polos(f"{nama}_daun", "#3f7a3a", 0.6)
    for k in range(5):
        a = k * 72
        ob = B.bola(f"{nama}_daun_{k}", 0.09 * skala, (x + 0.07 * skala * math.cos(_r(a)), y + 0.07 * skala * math.sin(_r(a)), z + 0.3 * skala),
                    (0.6, 0.6, 1.6), daun, None, kol)
        ob.rotation_euler = (_r(25) * math.sin(_r(a)), _r(-25) * math.cos(_r(a)), 0)
