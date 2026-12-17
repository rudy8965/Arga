"""Gerak tokoh dengan keyframe: toleh, angguk, napas, tangan, kedip, bicara, ganti ekspresi."""
import math
import random


def kunci(ob, jalur, frame, nilai, indeks=None):
    if indeks is None:
        setattr(ob, jalur, nilai)
        ob.keyframe_insert(jalur, frame=frame)
    else:
        getattr(ob, jalur)[indeks] = nilai
        ob.keyframe_insert(jalur, index=indeks, frame=frame)


def putar(ob, frame, derajat):
    """derajat = (x, y, z). Pakai nilai None untuk sumbu yang tidak diubah."""
    for i, d in enumerate(derajat):
        if d is not None:
            kunci(ob, "rotation_euler", frame, math.radians(d), i)


def geser(ob, frame, lokasi):
    for i, v in enumerate(lokasi):
        if v is not None:
            kunci(ob, "location", frame, v, i)


def toleh(t, f0, f1, dari, ke, angguk=None):
    """Kepala menoleh dari sudut 'dari' ke 'ke' (derajat, sumbu Z) antara frame f0 dan f1."""
    putar(t.kepala, f0, (angguk[0] if angguk else None, None, dari))
    putar(t.kepala, f1, (angguk[1] if angguk else None, None, ke))


def miring(t, f, derajat):
    """Kepala dimiringkan ke samping (sumbu Y)."""
    putar(t.kepala, f, (None, derajat, None))


def napas(t, f0, f1, tempo=40, kuat=0.012, acak=0):
    rnd = random.Random(acak)
    f = f0 - rnd.randint(0, tempo)
    while f <= f1 + tempo:
        kunci(t.badan, "scale", f, 1.0, 2)
        kunci(t.badan, "scale", f + tempo // 2, 1.0 + kuat, 2)
        f += tempo


def goyang_kepala(t, f0, f1, besar=2.0, tempo=36, acak=0):
    """Gerak kepala kecil terus-menerus supaya tokoh tidak kaku."""
    rnd = random.Random(acak + 7)
    f = f0
    while f <= f1:
        putar(t.leher, f, (rnd.uniform(-besar, besar) * 0.6, rnd.uniform(-besar, besar), rnd.uniform(-besar, besar)))
        f += tempo + rnd.randint(-6, 6)


def lengan(t, sisi, f, derajat):
    """sisi 'L' atau 'R'. derajat x negatif = tangan maju ke depan."""
    putar(t.bahu[sisi], f, derajat)


def ekspresi(t, f, mata=None, mulut=None):
    if mata:
        t.jadwal_mata[f] = mata
    if mulut:
        t.jadwal_mulut[f] = mulut


def kedip(t, f, mata_setelah=None):
    """Kedip 3 frame. mata_setelah: keadaan mata sesudah kedip (bawaan: keadaan sebelumnya)."""
    sebelum = _keadaan_pada(t.jadwal_mata, f, "buka")
    t.jadwal_mata[f] = "tutup"
    t.jadwal_mata[f + 3] = mata_setelah or sebelum


def kedip_rutin(t, f0, f1, acak=0, jarak=(50, 90)):
    rnd = random.Random(acak)
    f = f0 + rnd.randint(10, 40)
    while f < f1 - 4:
        if _keadaan_pada(t.jadwal_mata, f, "buka") in ("buka", "curiga", "lirik_kiri", "lirik_kanan", "sedih"):
            kedip(t, f)
        f += rnd.randint(*jarak)


def bicara(t, f0, f1, acak=0, tutup="diam"):
    rnd = random.Random(acak)
    f = f0
    while f < f1:
        t.jadwal_mulut[f] = rnd.choice(["a", "o", "buka", "a", "diam"])
        f += rnd.randint(3, 5)
    t.jadwal_mulut[f1] = tutup


def _keadaan_pada(jadwal, f, bawaan):
    k = bawaan
    for fr in sorted(jadwal):
        if fr <= f:
            k = jadwal[fr]
    return k


def terapkan(t, f_awal=1):
    """Tulis jadwal ekspresi jadi keyframe hide_render pada lapisan wajah."""
    for lapis, jadwal, bawaan in ((t.lapis_mata, t.jadwal_mata, "buka"), (t.lapis_mulut, t.jadwal_mulut, "diam")):
        frame = sorted(set([f_awal] + list(jadwal)))
        for f in frame:
            k = _keadaan_pada(jadwal, f, bawaan)
            for nama, ob in lapis.items():
                ob.hide_render = nama != k
                ob.keyframe_insert("hide_render", frame=f)
            for fc in _fcurves(ob):
                for k in fc.keyframe_points:
                    k.interpolation = "CONSTANT"


def _fcurves(ob):
    """Semua F-curve objek (Blender 4.4+ memakai action berlapis)."""
    act = ob.animation_data.action if ob.animation_data else None
    if act is None:
        return []
    if hasattr(act, "fcurves"):
        return list(act.fcurves)
    return [fc for ly in act.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]
