"""Cahaya lembut untuk video Arga (file baru, 20 Des 2026), supaya kesan mainan terasa nyata seperti video acuan:
terang dan hangat, bayangan tokoh lembut dengan tepi kabur, sudut ruangan sedikit lebih gelap, dan bayangan
kontak yang pekat tepat di bawah kaki atau kursi.

arga/render.py tidak diubah; fungsi di sini dipanggil sesudah R.atur().

atur(sc)                                  pantulan cahaya lebih banyak, sampel lebih bersih, kontras lembut
pasang_lampu(pusat, arah_jendela, ...)    lampu kunci besar hangat (bayangan lembut), lampu isi besar dan redup
                                          dari sisi lain, lampu pantul lantai yang hangat, lampu tepi tipis
bayang_kontak(tokoh, kol)                 bayangan bulat lembut di lantai bawah tokoh (ikut tokoh berpindah)
bayang_benda(nama, lokasi, ukuran, kol)   bayangan kontak untuk benda diam (kaki kursi, meja, pot)
bayang_sudut(nama, a, b, kol, ...)        gradasi gelap di pertemuan dinding dan lantai, atau dua dinding

Semua lampu dan bayangan buatan ini tidak menimbulkan bayangan sendiri dan tidak terlihat di pantulan.
"""
import math
from pathlib import Path
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter

from . import bahan as M
from . import bentuk as B
from . import render as R

FOLDER = Path("build") / "cahaya_lembut"


def atur(sc, eksposur=-0.3, pantulan=4):
    c = sc.cycles
    c.max_bounces = max(c.max_bounces, pantulan + 2)
    c.diffuse_bounces = pantulan
    c.glossy_bounces = 2
    c.sample_clamp_indirect = 6.0     # bintik terang di pantulan dihilangkan
    c.light_sampling_threshold = 0.01
    c.use_light_tree = True
    c.filter_width = 1.6              # tepi sedikit lebih lembut
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = eksposur
    sc.view_settings.gamma = 1.04     # bayangan terangkat sedikit (tidak hitam pekat)
    return sc


def pasang_lampu(pusat, arah_jendela=(1.0, -0.6), tinggi=2.6, kuat=1.0, hangat="#ffd9a8", isi="#dfe8ff", koleksi=None):
    """Susunan lampu lembut di sekitar titik pusat adegan (x, y, z tokoh). arah_jendela = arah datang cahaya utama
    di bidang lantai (x, y). Mengembalikan dict lampu supaya bisa dikunci atau dianimasikan."""
    px, py, pz = pusat
    ax, ay = arah_jendela
    n = math.hypot(ax, ay) or 1.0
    ax, ay = ax / n, ay / n
    hasil = {}
    # kunci: bidang besar 3,5 m, jauh 3 m, hangat. Bidang besar = tepi bayangan kabur.
    hasil["kunci"] = R.lampu_bidang("lembut_kunci", (px + ax * 3.0, py + ay * 3.0, pz + tinggi), (px, py, pz + 0.7),
                                    hangat, watt=420 * kuat, ukuran=3.5, koleksi=koleksi)
    # isi: dari sisi berlawanan, lebih besar dan redup, sedikit sejuk supaya bayangan tidak kotor
    hasil["isi"] = R.lampu_bidang("lembut_isi", (px - ay * 2.8 - ax * 1.2, py + ax * 2.8 - ay * 1.2, pz + 1.6),
                                  (px, py, pz + 0.8), isi, watt=120 * kuat, ukuran=4.5, koleksi=koleksi)
    # pantul lantai: cahaya hangat dari bawah depan, menerangi dagu dan bawah kepala (ciri foto mainan)
    hasil["pantul"] = R.lampu_bidang("lembut_pantul", (px, py - 1.4, pz + 0.05), (px, py, pz + 0.9),
                                     "#ffc89a", watt=50 * kuat, ukuran=2.5, koleksi=koleksi)
    # tepi: garis cahaya tipis di belakang kepala, memisahkan tokoh dari latar buram
    hasil["tepi"] = R.lampu_bidang("lembut_tepi", (px - ax * 1.5, py + 2.2, pz + 2.2), (px, py, pz + 1.0),
                                   "#fff0dc", watt=150 * kuat, ukuran=1.6, koleksi=koleksi)
    for ob in hasil.values():
        ob.visible_glossy = False
        ob.data.use_shadow = True
    hasil["isi"].data.use_shadow = False
    hasil["pantul"].data.use_shadow = False
    return hasil


# ------------------------------------------------------------------ bayangan kontak
def _gambar_bulat(path, keras=0.55, lonjong=1.0):
    """Gradasi bulat: pekat di tengah, memudar ke tepi (alpha saja, warna hitam kecokelatan)."""
    path = Path(path)
    if path.exists():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    uk = 512
    m = Image.new("L", (uk, uk), 0)
    d = ImageDraw.Draw(m)
    for i in range(60):
        r = uk * 0.5 * (1 - i / 60)
        v = int(255 * (i / 60) ** (1.0 / max(0.2, keras)))
        d.ellipse((uk / 2 - r, uk / 2 - r * lonjong, uk / 2 + r, uk / 2 + r * lonjong), fill=v)
    m = m.filter(ImageFilter.GaussianBlur(uk * 0.04))
    im = Image.new("RGBA", (uk, uk), (34, 20, 12, 0))
    im.putalpha(m)
    im.save(path)
    return path


def _gambar_gradasi(path, lebar=512):
    """Gradasi satu arah: pekat di tepi bawah gambar, memudar ke atas (untuk sudut ruangan)."""
    path = Path(path)
    if path.exists():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    m = Image.new("L", (64, lebar), 0)
    for y in range(lebar):
        v = int(255 * (y / (lebar - 1)) ** 2.2)
        for x in range(64):
            m.putpixel((x, y), v)
    im = Image.new("RGBA", m.size, (40, 24, 16, 0))
    im.putalpha(m)
    im.save(path)
    return path


def _bahan_bayang(nama, path, kuat):
    m = M.gambar(nama, path, kasar=1.0, alpha=True)
    nt = m.node_tree
    for n in nt.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Base Color"].default_value = (0.03, 0.018, 0.01, 1)
            n.inputs["Roughness"].default_value = 1.0
            # kekuatan bayangan = alpha dikali kuat
            alpha_in = n.inputs["Alpha"]
            if alpha_in.links:
                src = alpha_in.links[0].from_socket
                mul = nt.nodes.new("ShaderNodeMath")
                mul.operation = "MULTIPLY"
                mul.inputs[1].default_value = kuat
                nt.links.new(src, mul.inputs[0])
                nt.links.new(mul.outputs[0], alpha_in)
    return m


def _jadikan_hiasan(ob):
    ob.visible_shadow = False
    ob.visible_glossy = False
    ob.visible_diffuse = False
    ob.visible_transmission = False
    return ob


def bayang_kontak(tokoh, koleksi, kuat=0.75, besar=1.15, folder=None):
    """Bayangan lembut di lantai tepat di bawah tokoh. Ikut posisi akar tokoh, tetap di lantai saat melompat."""
    folder = Path(folder or FOLDER)
    p = _gambar_bulat(folder / "bayang_bulat.png", keras=0.6, lonjong=0.8)
    bw, bd, _ = tokoh.ukuran_badan
    ob = B.bidang(f"{tokoh.nama}_bayang_kontak", bw * 1.5 * besar, bw * 1.5 * besar, (0, 0, 0.004), (-math.pi / 2, 0, 0),
                  _bahan_bayang(f"{tokoh.nama}_bayang", p, kuat), tokoh.akar, koleksi)
    return _jadikan_hiasan(ob)


def bayang_benda(nama, lokasi, ukuran, koleksi, kuat=0.6, putar=0.0, folder=None):
    """Bayangan kontak untuk benda (kaki kursi, meja, pot). ukuran = (lebar, dalam) meter."""
    folder = Path(folder or FOLDER)
    p = _gambar_bulat(folder / "bayang_bulat_keras.png", keras=0.8)
    x, y, z = lokasi
    ob = B.bidang(nama, ukuran[0], ukuran[1], (x, y, z + 0.003), (-math.pi / 2, 0, putar), _bahan_bayang(nama, p, kuat), None, koleksi)
    return _jadikan_hiasan(ob)


def bayang_sudut(nama, a, b, koleksi, tinggi=0.35, kuat=0.45, normal=(0, -1, 0), lantai=True, folder=None):
    """Gradasi gelap di sudut ruangan sepanjang garis a-b (dua titik di pertemuan dinding dan lantai).
    normal = arah hadap dinding (ke dalam ruangan). Membuat satu bidang di dinding dan, kalau lantai=True,
    satu bidang di lantai, keduanya memudar menjauhi sudut, seperti bayangan lembut alami."""
    folder = Path(folder or FOLDER)
    p = _gambar_gradasi(folder / "gradasi_sudut.png")
    a, b, nrm = Vector(a), Vector(b), Vector(normal).normalized()
    tengah = (a + b) / 2
    panjang = (b - a).length
    sz = math.atan2(nrm.x, -nrm.y)   # bidang bawaan menghadap -Y; diputar supaya menghadap ke dalam ruangan
    hasil = []
    # dinding: bidang tegak, gradasi pekat di bawah (dekat lantai)
    dinding = B.bidang(nama + "_dinding", panjang, tinggi, tuple(tengah + nrm * 0.003 + Vector((0, 0, tinggi / 2))),
                       (0, 0, sz), _bahan_bayang(nama + "_d", p, kuat), None, koleksi)
    hasil.append(_jadikan_hiasan(dinding))
    if lantai:
        # lantai: bidang datar, gradasi pekat di sisi dinding
        lt = B.bidang(nama + "_lantai", panjang, tinggi * 0.8, tuple(tengah + nrm * (tinggi * 0.4) + Vector((0, 0, 0.003))),
                      (-math.pi / 2, 0, sz + math.pi), _bahan_bayang(nama + "_l", p, kuat * 0.8), None, koleksi)
        hasil.append(_jadikan_hiasan(lt))
    return hasil
