import os
H = os.environ.get('GC_HOME', os.path.expanduser('~'))  # workspace; rebuild.sh sets it
import numpy as np, trimesh, manifold3d as mf
from load import load
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon
from shapely.ops import unary_union
import sys

SRC = H+'/x2/3D/Objects/object_1.model'
ms = load(SRC)
body, white, blocker = ms[1], ms[2], ms[3]
ZF = 8.19999981          # face height (object coords)
DELTA = 1.3              # raise slot floor / rail / stops toward the face
SHIFT = 24.0             # well outer end + labels move toward centre
TEXT_DEPTH = 0.6         # matches side "side lettering" recess
RINSE_TXT = sys.argv[1] if len(sys.argv) > 1 else 'RINSE'

# ---------- 1. raise rail mechanism (vertex move, topology untouched) ----------
v = body.vertices.copy()
moved = 0
for sx in (-1, 1):
    for sy in (-1, 1):
        x0, x1 = sorted([sx * 1.50, sx * 72.50])
        y0, y1 = sorted([sy * 15.3, sy * 26.7])
        inxy = (v[:, 0] > x0) & (v[:, 0] < x1) & (v[:, 1] > y0) & (v[:, 1] < y1)
        top = inxy & (v[:, 2] > 0.3) & (v[:, 2] < 7.3)
        bot = inxy & (v[:, 2] < -0.3) & (v[:, 2] > -7.3)
        v[top, 2] += DELTA; v[bot, 2] -= DELTA
        moved += top.sum() + bot.sum()
print('rail verts moved', moved)
body = trimesh.Trimesh(v, body.faces, process=False)

def to_mf(m):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32),
                               tri_verts=np.asarray(m.faces, np.uint32)))
def from_mf(M):
    mm = M.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)
def box(x0, x1, y0, y1, z0, z1):
    return mf.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

B = to_mf(body)
assert B.status() == mf.Error.NoError

# ---------- 2. shorten wells (keep inner end, move outer cap) ----------
fills, cuts = [], []
for sx in (-1, 1):
    for sy in (-1, 1):
        for sz in (-1, 1):
            x0, x1 = sorted([sx * 49.6, sx * 0.9])
            y0, y1 = sorted([sy * 2.0, sy * 10.8])
            z0, z1 = sorted([sz * 3.0, sz * 8.6])
            W = box(x0, x1, y0, y1, z0, z1)
            Nm = W - B                       # cavity of this well
            ax0, ax1 = sorted([sx * 0.0, sx * 17.05]);  inner = Nm ^ box(ax0, ax1, -20, 20, -9, 9)
            bx0, bx1 = sorted([sx * 40.95, sx * 60.0]); cap = from_mf(Nm ^ box(bx0, bx1, -20, 20, -9, 9))
            # cut the shallow outer 24 mm: move the rounded end cap inward and deepen it so the
            # floor keeps its original slope (floor z = 3.256 + 0.041*|x|, measured)
            cv = cap.vertices.copy()
            a = np.abs(cv[:, 0]); zf = lambda q: 3.256 + 0.041 * q
            k = (ZF - zf(a - SHIFT)) / (ZF - zf(a))           # depth stretch, face stays fixed
            az = np.abs(cv[:, 2]); cv[:, 2] = np.sign(cv[:, 2]) * (ZF - (ZF - az) * k)
            cv[:, 0] = np.sign(cv[:, 0]) * (a - SHIFT)
            cuts.append(inner + to_mf(trimesh.Trimesh(cv, cap.faces, process=False)))
            fz0, fz1 = sorted([sz * 3.0, sz * ZF])
            fills.append(box(x0, x1, y0, y1, fz0, fz1))

# ---------- 3. move canal labels (navy pockets) ----------
lab_boxes = []
for sx in (-1, 1):
    for sy in (-1, 1):
        for sz in (-1, 1):
            x0, x1 = sorted([sx * 54.8, sx * 65.2])
            y0, y1 = sorted([sy * 4.3, sy * 8.5])
            z0, z1 = sorted([sz * 7.2, sz * 8.6])
            L = box(x0, x1, y0, y1, z0, z1)
            P = (L - B).translate([-sx * SHIFT, 0, 0])
            cuts.append(P)
            fz0, fz1 = sorted([sz * 7.2, sz * ZF])
            fills.append(box(x0, x1, y0, y1, fz0, fz1))
            lab_boxes.append((x0, x1, y0, y1, z0, z1, -sx * SHIFT))

for F in fills: B = B + F
for C in cuts: B = B - C

# ---------- 4. rinse wells + recessed RINSE text ----------
def rrect(x0, x1, y0, y1, r):
    return mf.CrossSection.square([x1 - x0 - 2 * r, y1 - y0 - 2 * r]).translate([x0 + r, y0 + r]).offset(r, mf.JoinType.Round, circular_segments=48)

RW = dict(u0=46.0, u1=72.0, y0=-9.0, y1=9.0, r=3.5, depth=2.5, fil=1.0)
def rinse_well(sx, sz):
    # convex rounded rect -> hull of slices gives bottom fillet
    u0, u1 = RW['u0'], RW['u1']
    x0, x1 = sorted([sx * u0, sx * u1])
    slices = []
    n = 10
    for i in range(n + 1):
        t = i / n * np.pi / 2
        inset = RW['fil'] * (1 - np.cos(t))          # 0 at top of fillet .. fil at bottom
        h = RW['depth'] - RW['fil'] * np.sin(t)       # depth below face
        cs = rrect(x0 + inset, x1 - inset, RW['y0'] + inset, RW['y1'] - inset, RW['r'] - inset)
        z = ZF - h
        slices.append(cs.extrude(0.001).translate([0, 0, z]))
    slices.append(rrect(x0, x1, RW['y0'], RW['y1'], RW['r']).extrude(0.5).translate([0, 0, ZF + 0.2]))
    M = mf.Manifold.batch_hull(slices)
    if sz < 0: M = M.mirror([0, 0, 1]).mirror([0, 1, 0])   # bottom face reads flipped about X
    return M

fp = FontProperties(fname='/usr/share/fonts/opentype/inter/Inter-Bold.otf')
def text_cs(s, cap_h):
    tp = TextPath((0, 0), s, size=10, prop=fp)
    polys = [np.array(p) for p in tp.to_polygons() if len(p) > 2]
    # even-odd assembly
    geoms = [Polygon(p).buffer(0) for p in polys]
    geoms.sort(key=lambda g: -g.area)
    res = None
    for g in geoms:
        res = g if res is None else res.symmetric_difference(g)
    capH = TextPath((0, 0), 'H', size=10, prop=fp).get_extents().height
    k = cap_h / capH
    from shapely import affinity
    res = affinity.scale(res, k, k, origin=(0, 0))
    minx, miny, maxx, maxy = res.bounds
    res = affinity.translate(res, -(minx + maxx) / 2, -miny)
    rings = []
    for g in getattr(res, 'geoms', [res]):
        rings.append(np.array(g.exterior.coords)[:-1])
        for h in g.interiors: rings.append(np.array(h.coords)[:-1])
    return mf.CrossSection(rings, mf.FillRule.EvenOdd), res.bounds

CAP = 4.5
import os
for sx in (() if os.environ.get('NORINSE') else (-1, 1)):
    for sz in (1, -1):
        B = B - rinse_well(sx, sz)
        cs, bnds = text_cs(RINSE_TXT, CAP)
        ucen = sx * (RW['u0'] + RW['u1']) / 2
        T = cs.extrude(TEXT_DEPTH + 0.3)          # z 0..0.9
        zfl = ZF - RW['depth']                    # text recessed into the rinse-well floor
        if sz > 0:
            T = T.translate([ucen, -CAP / 2, zfl - TEXT_DEPTH])
        else:
            # bottom face is read flipped about X (y -> -y)
            T = T.translate([ucen, -CAP / 2, 0]).mirror([0, 1, 0]).mirror([0, 0, 1]).translate([0, 0, -zfl + TEXT_DEPTH])
        B = B - T

assert B.status() == mf.Error.NoError
nb = from_mf(B)
print('navy', len(nb.faces), nb.is_watertight, nb.is_volume, nb.bounds.round(3).tolist())

# ---------- white part: move label inserts ----------
comps = white.split(only_watertight=False)
out = []
nmv = 0
for c in comps:
    bb = c.bounds; cen = bb.mean(0)
    for (x0, x1, y0, y1, z0, z1, dx) in lab_boxes:
        if x0 < cen[0] < x1 and y0 < cen[1] < y1 and z0 < cen[2] < z1:
            c = c.copy(); c.apply_translation([dx, 0, 0]); nmv += 1; break
    out.append(c)
nw = trimesh.util.concatenate(out)
print('white comps moved', nmv, len(nw.faces))
nb.export('navy.stl'); nw.export('white.stl')
np.save('navy_v.npy', nb.vertices); np.save('navy_f.npy', nb.faces)
np.save('white_v.npy', nw.vertices); np.save('white_f.npy', nw.faces)
