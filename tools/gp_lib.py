"""Helper kecil untuk menggambar Grease Pencil v3 (Blender 5.3) lewat Python.
Bidang gambar = XZ (x kanan, z atas), kamera ortho menghadap +Y."""
import bpy, math

INK = "#111014"
R_OUT, R_PART, R_DET, R_HAIR = 0.0110, 0.0070, 0.0040, 0.0035


def hex2rgba(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    # sRGB -> linear (material GP memakai warna linear)
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, a)


_mats = {}


def mat(name, stroke=None, fill=None, alpha=1.0):
    key = (name, stroke, fill, alpha)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name)
    bpy.data.materials.create_gpencil_data(m)
    g = m.grease_pencil
    g.show_stroke = stroke is not None
    g.show_fill = fill is not None
    if stroke:
        g.color = hex2rgba(stroke, alpha)
    if fill:
        g.fill_color = hex2rgba(fill, alpha)
    _mats[key] = m
    return m


class Canvas:
    def __init__(self, name="GP", layers=("fill", "shade", "hilite", "line", "glow")):
        self.gp = bpy.data.grease_pencils.new(name)
        self.obj = bpy.data.objects.new(name, self.gp)
        bpy.context.scene.collection.objects.link(self.obj)
        self.layers = {}
        self.draw = {}
        for ln in layers:
            L = self.gp.layers.new(ln)
            L.use_lights = False  # cel murni: warna tidak terpengaruh lampu
            self.layers[ln] = L
            self.draw[ln] = L.frames.new(1).drawing
        self.mi = {}

    def _mat_index(self, m):
        if m.name not in self.mi:
            self.gp.materials.append(m)
            self.mi[m.name] = len(self.gp.materials) - 1
        return self.mi[m.name]

    def stroke(self, pts, layer="line", color=INK, radius=R_OUT, cyclic=False,
               taper=None, alpha=1.0):
        """Garis. taper=(awal,akhir) faktor radius di ujung."""
        m = mat(f"ln_{color}_{alpha}", stroke=color, alpha=alpha)
        self._add(pts, layer, m, radius, cyclic, taper)

    def fill(self, pts, color, layer="fill", alpha=1.0):
        # Blender 5.x: fill aktif lewat atribut stroke fill_id (!=0) + hide_stroke
        m = mat(f"fl_{color}_{alpha}", fill=color, alpha=alpha)
        s = self._add(pts, layer, m, 0.0005, True, None)
        self.fid = getattr(self, 'fid', 0) + 1
        s.fill_id = self.fid
        s.hide_stroke = True

    def shape(self, pts, color, layer="fill", radius=R_OUT, line=True):
        self.fill(pts, color, layer)
        if line:
            self.stroke(pts, "line", INK, radius, cyclic=True)

    def _add(self, pts, layer, m, radius, cyclic, taper):
        d = self.draw[layer]
        n = len(pts)
        d.add_strokes([n])
        s = d.strokes[len(d.strokes) - 1]
        s.material_index = self._mat_index(m)
        s.cyclic = cyclic
        for i, (x, z) in enumerate(pts):
            p = s.points[i]
            p.position = (x, 0.0, z)
            f = 1.0
            if taper:
                t = i / max(n - 1, 1)
                if taper[0] and t < 0.3:
                    f = min(f, t / 0.3)
                if taper[1] and t > 0.7:
                    f = min(f, (1 - t) / 0.3)
                f = max(0.12, f)
            p.radius = radius * f
        d.tag_positions_changed()
        return s


# ---------- geometri ----------
def bez(p0, p1, p2, p3, n=16):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def path(*segs):
    """gabung beberapa list titik tanpa duplikat sambungan"""
    out = []
    for s in segs:
        out += s if not out else s[1:]
    return out


def ellipse(cx, cz, rx, rz, n=40, a0=0, a1=2 * math.pi):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cz + rz * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def xf(pts, dx=0, dz=0, s=1.0, sx=None, rot=0.0):
    sx = s if sx is None else sx
    c, si = math.cos(rot), math.sin(rot)
    return [(dx + sx * (x * c - z * si), dz + s * (x * si + z * c)) for x, z in pts]


def setup_scene(w=1920, h=1080, ortho=16.0, bg=None):
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.film_transparent = bg is None
    sc.render.engine = 'BLENDER_EEVEE'
    sc.view_settings.view_transform = 'Standard'
    cam_d = bpy.data.cameras.new("cam")
    cam_d.type = 'ORTHO'
    cam_d.ortho_scale = ortho
    cam = bpy.data.objects.new("cam", cam_d)
    cam.location = (0, -10, 0)
    cam.rotation_euler = (math.pi / 2, 0, 0)
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.film_transparent = True
    sc.render.filter_size = 1.2
    return sc
