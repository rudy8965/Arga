"""Dapur rumah keluarga Arga untuk versi 1 menit (salinan baru dari latar kerupuk_terakhir).

Tambahan: jam dinding dengan jarum 3D yang berdetak, tutup toples yang bisa dibuka,
buku cerita dan HP di meja, dan lampu yang bisa berkedip lalu padam.
"""
import math
from arga import bentuk as B
from arga import bahan as M
from arga import render as R


def buat(kol, kol_tg, tekstur):
    t = tekstur
    lebar, dalam, tinggi = 5.0, 4.4, 2.7
    yb = 2.0  # dinding belakang
    # lantai & langit-langit
    B.lantai("lantai", lebar, dalam, (0, 0, 0), (lebar / 0.6, dalam / 0.6), M.gambar("ubin", t["ubin_lantai"], 0.45), kol)
    lg = B.lantai("plafon", lebar, dalam, (0, 0, tinggi), (1, 1), M.polos("plafon", "#efe4cc", 0.9), kol)
    lg.rotation_euler = (math.pi, 0, 0)
    cat = M.polos("cat_dinding", "#efe3c4", 0.9)
    keramik = M.gambar("keramik", t["keramik_dinding"], 0.35)
    # dinding belakang: keramik bawah, cat atas
    B.kotak_uv("dinding_belakang_bawah", (lebar, 0.05, 1.1), (0, yb + 0.03, 0.55), None, None, kol)
    db = bpy_obj("dinding_belakang_bawah")
    db.data.materials.append(M.gambar("keramik_ulang", t["keramik_dinding"], 0.35, ulang=(1, 1)))
    B.kotak("dinding_belakang_atas", (lebar, 0.05, tinggi - 1.1), (0, yb + 0.03, 1.1 + (tinggi - 1.1) / 2), 0, bahan=cat, koleksi=kol)
    B.kotak("list_keramik", (lebar, 0.07, 0.04), (0, yb, 1.1), 0.01, bahan=M.polos("list", "#7a5a3a", 0.5), koleksi=kol)
    for sisi in (-1, 1):
        B.kotak(f"dinding_samping_{sisi}", (0.05, dalam, tinggi), (sisi * lebar / 2, 0, tinggi / 2), 0, bahan=cat, koleksi=kol)

    # jendela kiri belakang dengan teralis dan tirai
    kayu = M.polos("kayu_jendela", "#7b4a2a", 0.55)
    jx, jz = -1.35, 1.55
    B.kotak("kusen", (1.0, 0.1, 0.95), (jx, yb - 0.01, jz), 0.02, bahan=kayu, koleksi=kol)
    langit = B.bidang("langit", 0.86, 0.82, (jx, yb - 0.065, jz), (0, 0, 0), M.gambar("langit", t["langit_malam"], 1.0, emisi=1.2), None, kol_tg)
    besi = M.polos("teralis", "#2c2c2c", 0.4)
    for i in range(5):
        B.silinder(f"teralis_{i}", 0.012, 0.82, (jx - 0.34 + i * 0.17, yb - 0.09, jz), bahan=besi, koleksi=kol)
    tirai = M.gambar("tirai", t["tirai"], 0.85)
    for sisi, geser in ((-1, 0.0), (1, 0.0)):
        ob = B.bidang(f"tirai_{sisi}", 0.36, 1.05, (jx + sisi * 0.42, yb - 0.14, jz + 0.02), (0, 0, 0), tirai, None, kol)
        ob.modifiers.new("tebal", "SOLIDIFY").thickness = 0.02
    B.silinder("rel_tirai", 0.015, 1.3, (jx, yb - 0.15, jz + 0.56), bahan=kayu, koleksi=kol).rotation_euler = (0, math.pi / 2, 0)

    # jam dinding kanan, jarumnya benda 3D yang berputar di poros tengah
    jx_jam, jz_jam = 0.95, 1.9
    jam = B.silinder("jam_bingkai", 0.17, 0.05, (jx_jam, yb - 0.03, jz_jam), bahan=M.polos("jam_merah", "#b8332c", 0.4), koleksi=kol, tumpul=0.01)
    jam.rotation_euler = (math.pi / 2, 0, 0)
    B.bidang("jam_muka", 0.3, 0.3, (jx_jam, yb - 0.059, jz_jam), (0, 0, 0), M.gambar("jam_muka_polos", t["muka_jam_polos"], 0.4, alpha=True), None, kol_tg)
    jarum = {}
    hitam = M.polos("jarum_hitam", "#222222", 0.4)
    for nama, panjang, lebar_j, dy, bahan_j in (("jam", 0.075, 0.012, 0.064, hitam), ("menit", 0.11, 0.008, 0.068, hitam),
                                                  ("detik", 0.12, 0.003, 0.072, M.polos("jarum_merah", "#c8281e", 0.4))):
        poros = B.kosong(f"poros_{nama}", (jx_jam, yb - dy, jz_jam), None, kol_tg)
        B.kotak(f"jarum_{nama}", (lebar_j, 0.004, panjang), (0, 0, panjang / 2 - 0.012), 0.001, bahan=bahan_j, induk=poros, koleksi=kol_tg)
        jarum[nama] = poros
    B.silinder("jam_pusat", 0.01, 0.012, (jx_jam, yb - 0.075, jz_jam), bahan=M.polos("jam_pusat", "#c8281e", 0.4), koleksi=kol_tg).rotation_euler = (math.pi / 2, 0, 0)

    # meja dapur belakang, rak dan isinya
    putih = M.polos("lemari_putih", "#f0ebe0", 0.5)
    B.kotak("meja_dapur", (2.4, 0.55, 0.85), (0.35, yb - 0.3, 0.425), 0.02, bahan=putih, koleksi=kol)
    B.kotak("meja_dapur_atas", (2.45, 0.6, 0.05), (0.35, yb - 0.3, 0.87), 0.01, bahan=M.polos("granit", "#5d6b6a", 0.3), koleksi=kol)
    for i in range(4):
        B.kotak(f"pintu_lemari_{i}", (0.56, 0.02, 0.7), (-0.5 + i * 0.58, yb - 0.585, 0.42), 0.01, bahan=M.polos(f"pintu_{i}", "#e6dccb", 0.5), koleksi=kol)
        B.kotak(f"gagang_{i}", (0.12, 0.03, 0.025), (-0.5 + i * 0.58, yb - 0.6, 0.66), 0.008, bahan=besi, koleksi=kol)
    rice = B.silinder("penanak_nasi", 0.16, 0.26, (0.0, yb - 0.3, 1.03), bahan=M.polos("penanak", "#f7f4ee", 0.3, kilap=0.4), koleksi=kol, tumpul=0.03)
    B.silinder("penanak_tutup", 0.15, 0.06, (0.0, yb - 0.3, 1.18), jari_atas=0.11, bahan=M.polos("penanak_tutup", "#d9534f", 0.3), koleksi=kol, tumpul=0.02)
    B.silinder("ketel", 0.12, 0.2, (0.75, yb - 0.32, 0.99), jari_atas=0.07, bahan=M.polos("ketel", "#3d7fbf", 0.25, kilap=0.5), koleksi=kol, tumpul=0.02)
    B.kotak("rak", (1.5, 0.25, 0.04), (0.45, yb - 0.12, 1.45), 0.01, bahan=kayu, koleksi=kol)
    warna_stoples = ["#e5b04a", "#c94f3d", "#5fa06b", "#e5b04a", "#8c5a9c", "#e07a3a"]
    for i, w in enumerate(warna_stoples):
        B.silinder(f"stoples_rak_{i}", 0.06, 0.16, (-0.15 + i * 0.24, yb - 0.12, 1.55), bahan=M.polos(f"isi_rak_{i}", w, 0.4), koleksi=kol, tumpul=0.01)
        B.silinder(f"tutup_rak_{i}", 0.062, 0.03, (-0.15 + i * 0.24, yb - 0.12, 1.645), bahan=M.polos(f"tutup_rak_{i}", "#f2efe6", 0.4), koleksi=kol, tumpul=0.008)
    # kulkas kanan
    B.kotak("kulkas", (0.7, 0.65, 1.7), (1.95, yb - 0.4, 0.85), 0.05, bahan=M.polos("kulkas", "#e9eef0", 0.3, kilap=0.3), koleksi=kol)
    B.kotak("kulkas_gagang", (0.04, 0.05, 0.5), (1.68, yb - 0.74, 1.15), 0.015, bahan=besi, koleksi=kol)

    # meja makan tengah dengan taplak
    B.kotak_uv("taplak", (1.6, 0.9, 0.06), (0, 0.05, 0.6), M.gambar("taplak", t["taplak"], 0.8, ulang=(2, 2)), None, kol, tumpul=0.015)
    kaki_meja = M.polos("kaki_meja", "#6a4227", 0.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.kotak(f"kaki_meja_{sx}_{sy}", (0.06, 0.06, 0.57), (sx * 0.7, 0.05 + sy * 0.36, 0.285), 0.01, bahan=kaki_meja, koleksi=kol)
    B.kotak("taplak_juntai", (1.62, 0.92, 0.16), (0, 0.05, 0.52), 0.01, bahan=M.gambar("taplak_juntai", t["taplak"], 0.8, ulang=(2, 1)), koleksi=kol)

    # toples kerupuk dengan satu kerupuk
    toples = {}
    toples["kaca"] = B.silinder("toples_kaca", 0.13, 0.32, (0, -0.05, 0.79), bahan=_kaca_toples(), koleksi=kol_tg, tumpul=0.02)
    toples["kaca"].visible_shadow = False
    # dinding kaca tipis supaya toples berongga dan kerupuk tidak terbenam di dalam kaca padat
    tebal = toples["kaca"].modifiers.new("dinding", "SOLIDIFY")
    tebal.thickness = 0.008
    tebal.offset = -1
    toples["tutup"] = B.silinder("toples_tutup", 0.14, 0.05, (0, -0.05, 0.97), bahan=M.polos("toples_tutup", "#cf2f2f", 0.3, kilap=0.5), koleksi=kol, tumpul=0.015)
    # tutup tidak membuat bayangan supaya kerupuk di dalam tetap terang
    toples["tutup"].visible_shadow = False
    # pegangan menempel di tutup supaya ikut terangkat saat tutup dibuka
    peg = B.silinder("toples_pegangan", 0.05, 0.03, (0, 0, 0.04), bahan=M.polos("toples_pegangan", "#cf2f2f", 0.3), induk=toples["tutup"], koleksi=kol, tumpul=0.01)
    peg.visible_shadow = False
    # satu kerupuk besar berdiri miring bersandar di dinding toples, menghadap kamera
    krp = B.bola("kerupuk", 0.105, (0.0, -0.03, 0.75), (1.0, 0.22, 1.0), M.polos("kerupuk", "#ffe09a", kasar=0.75, sss=0.05), None, kol)
    krp.rotation_euler = (math.radians(-12), math.radians(18), 0)
    d = krp.modifiers.new("gelombang", "DISPLACE")
    tex = __import__("bpy").data.textures.new("kerupuk_tex", "CLOUDS")
    tex.noise_scale = 0.05
    d.texture = tex
    d.strength = 0.03
    toples["kerupuk"] = krp
    # remah di dasar toples
    for i, (x, y) in enumerate(((-0.05, -0.02), (0.06, -0.07), (0.02, 0.03))):
        B.bola(f"remah_{i}", 0.018, (x, -0.05 + y, 0.645), (1, 1, 0.4), M.polos(f"remah_{i}", "#efd6a0", 0.7), None, kol)

    # gelas teh, piring tempe, cobek sambal
    for i, x in enumerate((-0.55, 0.55)):
        B.silinder(f"gelas_{i}", 0.05, 0.13, (x, -0.2, 0.7), bahan=M.kaca(f"gelas_kaca_{i}", "#fff8ee"), koleksi=kol_tg)
        bpy_obj(f"gelas_{i}").visible_shadow = False
        B.silinder(f"teh_{i}", 0.044, 0.09, (x, -0.2, 0.68), bahan=M.polos(f"teh_{i}", "#7a3d12", 0.1), koleksi=kol_tg)
    B.silinder("piring", 0.16, 0.02, (-0.33, 0.12, 0.64), bahan=M.polos("piring", "#fbfbf6", 0.3, kilap=0.3), koleksi=kol, tumpul=0.008)
    tempe = M.polos("tempe", "#c98a3a", 0.6)
    for i, (x, y, rz) in enumerate(((-0.38, 0.1, 10), (-0.3, 0.16, -15), (-0.28, 0.07, 30))):
        ob = B.kotak(f"tempe_{i}", (0.1, 0.06, 0.025), (x, y, 0.665 + i * 0.012), 0.008, bahan=tempe, koleksi=kol)
        ob.rotation_euler = (0, 0, math.radians(rz))
    B.silinder("cobek", 0.08, 0.04, (0.35, 0.15, 0.65), jari_atas=0.1, bahan=M.polos("cobek", "#4a4038", 0.7), koleksi=kol, tumpul=0.01)
    B.silinder("sambal", 0.075, 0.01, (0.35, 0.15, 0.672), bahan=M.polos("sambal", "#b8281c", 0.2), koleksi=kol_tg)

    # buku cerita tertutup di depan Arga dan HP di depan Kak Nayla
    buku = {}
    buku["meja"] = B.kotak("buku_meja", (0.2, 0.27, 0.028), (-0.3, -0.25, 0.645), 0.004, bahan=M.polos("kertas_buku", "#f6f0dc", 0.8), koleksi=kol)
    B.bidang("buku_meja_sampul", 0.206, 0.276, (0, 0, 0.0145), (-math.pi / 2, 0, 0), M.gambar("sampul_buku", t["sampul_buku"], 0.6), buku["meja"], kol)
    buku["meja"].rotation_euler = (0, 0, math.radians(14))
    hp = {}
    hp["meja"] = B.kotak("hp_meja", (0.075, 0.15, 0.012), (0.28, -0.3, 0.637), 0.006, bahan=_layar_hp(), koleksi=kol)
    hp["meja"].rotation_euler = (0, 0, math.radians(-20))

    # lampu gantung hijau di atas meja (sumber cahaya utama, terlihat di gambar)
    hijau = M.polos("kap_lampu", "#3f6b45", 0.45)
    kap = B.silinder("kap_lampu", 0.3, 0.2, (0, 0.1, 1.95), jari_atas=0.05, bahan=hijau, koleksi=kol, tutup=False)
    kap.modifiers.new("tebal", "SOLIDIFY").thickness = 0.012
    B.silinder("tali_lampu", 0.008, tinggi - 2.05, (0, 0.1, 2.05 + (tinggi - 2.05) / 2), bahan=besi, koleksi=kol)
    bohlam_bahan = M.cahaya("bohlam", "#ffe1a8", 25)
    B.bola("bohlam", 0.06, (0, 0.1, 1.86), (1, 1, 1.15), bohlam_bahan, None, kol_tg)
    titik = R.lampu_titik("cahaya_lampu", (0, 0.1, 1.8), "#ffbe73", watt=130, jari=0.06, koleksi=kol_tg)
    # cahaya bulan biru lembut dari jendela dan pantulan hangat dari depan
    R.lampu_bidang("cahaya_jendela", (jx, yb - 0.3, jz), (0, 0.4, 0.8), "#9fb8e6", watt=25, ukuran=0.8, koleksi=kol_tg)
    isi = R.lampu_bidang("cahaya_isi", (0.3, -2.6, 1.8), (0, 0.5, 1.0), "#fff0e0", watt=110, ukuran=2.5, koleksi=kol_tg)
    lampu = {"bohlam": bohlam_bahan, "titik": titik, "isi": isi}
    return {"toples": toples, "jarum": jarum, "buku": buku, "hp": hp, "lampu": lampu, "bahan_buku": (t["sampul_buku"], t["halaman_buku"])}


def bpy_obj(nama):
    import bpy
    return bpy.data.objects[nama]


def _layar_hp():
    """HP hitam mengilap dengan layar mati."""
    return M.polos("hp_hitam", "#141418", 0.15, kilap=0.6)


def _kaca_toples():
    """Kaca toples bening tanpa warna, pembiasan rendah supaya isinya tetap jelas."""
    m = M.kaca("kaca_toples", "#ffffff", kasar=0.02)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["IOR"].default_value = 1.12
    return m
