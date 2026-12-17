"""Pengaturan render Cycles, garis tepi Freestyle, kamera dan lampu."""
import math
import bpy
from mathutils import Vector
from .bahan import warna

MUTU = {
    # lebar, tinggi, sampel
    "cepat": (432, 768, 16),
    "video": (576, 1024, 16),
    "pratinjau": (720, 1280, 32),
    "akhir": (1080, 1920, 96),
}


def kosongkan():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    return sc


def atur(sc, mutu="pratinjau", fps=24, garis=True):
    w, h, sampel = MUTU[mutu]
    r = sc.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y = w, h
    r.resolution_percentage = 100
    r.fps = fps
    r.film_transparent = False
    sc.cycles.samples = sampel
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 16
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.cycles.device = "CPU"
    r.use_persistent_data = True
    # Standard menjaga warna kulit oranye dan baju tetap jenuh seperti kartun 3D
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = -0.35
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    if garis:
        r.use_freestyle = True
        r.line_thickness_mode = "RELATIVE"
        r.line_thickness = 1.0
    return sc


def garis_tepi(sc, koleksi_garis, hex_="#3a2418", tebal=1.6):
    """Garis tepi tipis gelap di sekeliling tokoh dan benda (gaya kartun 3D)."""
    vl = sc.view_layers[0]
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(120)
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("garis")
    ls.select_by_visibility = True
    ls.select_by_edge_types = True
    ls.select_silhouette = True
    ls.select_border = False
    ls.select_crease = False
    ls.select_contour = True
    ls.select_external_contour = True
    ls.select_by_collection = True
    ls.collection = koleksi_garis
    st = ls.linestyle or bpy.data.linestyles.new("garis_mainan")
    ls.linestyle = st
    st.color = warna(hex_)[:3]
    st.thickness = tebal
    st.alpha = 0.85
    st.chaining = "PLAIN"
    return ls


def dunia(sc, hex_="#2a2420", kuat=0.4):
    w = bpy.data.worlds.new("dunia")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = warna(hex_)
    bg.inputs[1].default_value = kuat
    sc.world = w


def lampu_titik(nama, lokasi, hex_="#ffc07a", watt=60, jari=0.08, koleksi=None):
    d = bpy.data.lights.new(nama, "POINT")
    d.energy = watt
    d.color = warna(hex_)[:3]
    d.shadow_soft_size = jari
    ob = bpy.data.objects.new(nama, d)
    (koleksi or bpy.context.scene.collection).objects.link(ob)
    ob.location = lokasi
    return ob


def lampu_bidang(nama, lokasi, arah_ke, hex_="#ffe2c0", watt=200, ukuran=2.0, koleksi=None):
    d = bpy.data.lights.new(nama, "AREA")
    d.energy = watt
    d.color = warna(hex_)[:3]
    d.size = ukuran
    ob = bpy.data.objects.new(nama, d)
    (koleksi or bpy.context.scene.collection).objects.link(ob)
    ob.location = lokasi
    arah = Vector(arah_ke) - Vector(lokasi)
    ob.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
    return ob


class Kamera:
    """Kamera dengan sasaran (empty) dan fokus buram latar. Gerakkan lokasi atau sasarannya per frame."""

    def __init__(self, nama, lokasi, sasaran, lensa=50, fstop=2.0, fokus=None):
        cam = bpy.data.cameras.new(nama)
        cam.lens = lensa
        cam.sensor_width = 36
        cam.sensor_fit = "AUTO"
        cam.clip_start = 0.05
        cam.dof.use_dof = True
        cam.dof.aperture_fstop = fstop
        self.ob = bpy.data.objects.new(nama, cam)
        bpy.context.scene.collection.objects.link(self.ob)
        self.ob.location = lokasi
        self.sasaran = bpy.data.objects.new(nama + "_sasaran", None)
        bpy.context.scene.collection.objects.link(self.sasaran)
        self.sasaran.location = sasaran
        c = self.ob.constraints.new("TRACK_TO")
        c.target = self.sasaran
        c.track_axis = "TRACK_NEGATIVE_Z"
        c.up_axis = "UP_Y"
        cam.dof.focus_object = fokus or self.sasaran

    def ke(self, frame, lokasi=None, sasaran=None, lensa=None):
        if lokasi is not None:
            self.ob.location = lokasi
            self.ob.keyframe_insert("location", frame=frame)
        if sasaran is not None:
            self.sasaran.location = sasaran
            self.sasaran.keyframe_insert("location", frame=frame)
        if lensa is not None:
            self.ob.data.lens = lensa
            self.ob.data.keyframe_insert("lens", frame=frame)


def potong(sc, frame, kamera):
    """Ganti kamera mulai frame ini (penanda timeline)."""
    m = sc.timeline_markers.new(kamera.ob.name + f"_{frame}", frame=frame)
    m.camera = kamera.ob
    if frame <= sc.frame_start:
        sc.camera = kamera.ob
