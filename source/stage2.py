"""Compact version: x-scale of the scale/rail bands, thinner body, narrower body, new shell,
re-cut side logos, rinse wells re-placed. Input: stage-1 meshes (rails raised, wells shortened,
labels moved, no rinse wells)."""
import os
H = os.environ.get('GC_HOME', os.path.expanduser('~'))  # workspace; rebuild.sh sets it
import numpy as np, trimesh, manifold3d as mf
from load import load
from build_lib import to_mf, from_mf, box, rrect, text_cs

ZF = 8.19999981
S = 0.875          # scale band: 8 mm -> 7 mm per mm, clicks every 3.5 mm
TZ = 2.33          # removed from each half of the thickness
YS = 2.0           # removed between canal wells and tick row (per face)
YB = 11.0          # band boundary
HX, HY = 62.45, 30.0 - 1.8 - 2.0
SD, SA, SWALL0, SWALL1, SSH = 0.6, 1.0, 4.3, 4.7, 0.9   # rail/slider slimming map
WEXT, LSH = 2.0, 1.5   # canal wells 2 mm longer; labels 1.5 mm further out
WS = 0.75    # canal-well width factor (8 -> 6 mm) (8 -> 7 mm, inner edge fixed)
ZF2 = ZF - TZ
CORNER_R, EDGE_R = 3.1, 0.4
BIG = 200

B = to_mf(trimesh.Trimesh(np.load('s1_navy_v.npy'), np.load('s1_navy_f.npy'), process=False))
W = trimesh.Trimesh(np.load('s1_white_v.npy'), np.load('s1_white_f.npy'), process=False)
orig = to_mf(load(H+'/x2/3D/Objects/object_1.model')[1])

# side-logo cavities from the original: keep only the tooth graphic, the words get replaced
SIDE_WORDS = ('GUTTA', 'CADDY')
logos, word_boxes = [], []
for sy in (1, -1):
    y0, y1 = sorted([sy * 31.0, sy * 31.99])
    parts = (box(-72, 72, y0, y1, -6.5, 6.5) - orig).decompose()
    graphic = [p for p in parts if abs(from_mf(p).bounds.mean(0)[0]) < 12]
    letters = [from_mf(p).bounds for p in parts if abs(from_mf(p).bounds.mean(0)[0]) >= 12]
    G = graphic[0]
    for p in graphic[1:]: G = G + p
    # extend the graphic cavity a little outward so it opens cleanly through the face
    logos.append((sy, G + (box(-12, 12, sy * 31.9 if sy > 0 else -32.6, 32.6 if sy > 0 else -31.9, -6.5, 6.5) ^ (G.translate([0, sy * 0.5, 0]) + G))))
    lb = np.array(letters)
    for side in (-1, 1):
        sel = lb[np.sign(lb.mean(1)[:, 0]) == side]
        word_boxes.append((sy, side, sel[:, 0, 0].min(), sel[:, 1, 0].max(), sel[:, 0, 2].min(), sel[:, 1, 2].max()))
print('old word boxes', [tuple(round(float(q), 2) for q in w) for w in word_boxes])

# 0. fill the perimeter ring (removes edge rounds, corners and side logos; shell is rebuilt)
inner = box(-77.5, 77.5, -30.65, 30.65, -BIG, BIG)
ring = box(-BIG, BIG, -BIG, BIG, -ZF, ZF) - inner
B = B + ring

# 1. scale bands (|y| > YB) in x
def xform(M, fn):
    t = from_mf(M); v = fn(t.vertices.copy()); return to_mf(trimesh.Trimesh(v, t.faces, process=False))
def sx_(v): v[:, 0] *= S; return v
C = B ^ box(-BIG, BIG, -YB, YB, -BIG, BIG)
U = xform(B ^ box(-BIG, BIG, YB, BIG, -BIG, BIG), sx_)
D = xform(B ^ box(-BIG, BIG, -BIG, -YB, -BIG, BIG), sx_)
B = C + U + D

# 2. thickness: drop the middle 2*TZ
a1 = B.slice(TZ).area(); a2 = B.slice(-TZ).area(); ax = (B.slice(TZ) ^ B.slice(-TZ)).area() if hasattr(mf.CrossSection,'__xor__') else None
print('slice areas at +/-TZ', round(a1, 3), round(a2, 3))
top = (B ^ box(-BIG, BIG, -BIG, BIG, TZ - 0.05, BIG)).translate([0, 0, -TZ])
bot = (B ^ box(-BIG, BIG, -BIG, BIG, -BIG, -TZ + 0.05)).translate([0, 0, TZ])

# 3. width: per face, close the gap between canal wells and the tick row
#    maxillary (top): tick row is on +y;  mandibular (bottom): tick row is on -y (object coords)
top = (top ^ box(-BIG, BIG, -BIG, YB, -BIG, BIG)) + (top ^ box(-BIG, BIG, YB + YS, BIG, -BIG, BIG)).translate([0, -YS, 0])
bot = (bot ^ box(-BIG, BIG, -YB, BIG, -BIG, BIG)) + (bot ^ box(-BIG, BIG, -BIG, -YB - YS, -BIG, BIG)).translate([0, YS, 0])

# 3b. slim each slot: rail head, hooks and slider move in by SD; slot wall moves in by SSH
def g(u):
    a = np.abs(u)
    r = np.where(a <= SA, a * (SA - SD) / SA,
        np.where(a <= SWALL0, a - SD,
        np.where(a <= SWALL1, (SWALL0 - SD) + (a - SWALL0) * ((SWALL1 - SSH) - (SWALL0 - SD)) / (SWALL1 - SWALL0), a - SSH)))
    return np.sign(u) * r
def Fmap(y, centres):
    out = y.copy()
    for c in centres: out = out - ((y - c) - g(y - c))
    return out
CEN = {1: (19.4, -20.6), -1: (20.6, -19.4)}       # rail centres per face after step 3
def ymap(M, fn):
    t = from_mf(M); v = t.vertices.copy(); v[:, 1] = fn(v[:, 1]); return to_mf(trimesh.Trimesh(v, t.faces, process=False))
top = ymap(top, lambda y: Fmap(y, CEN[1])); bot = ymap(bot, lambda y: Fmap(y, CEN[-1]))
B = top + bot
print('pieces after slot slim', len(B.decompose()))

# 3c. canal wells 1 mm narrower (outer edge moves in), then close a 1 mm band each side
for sy in (1, -1):
    for sz in (1, -1):
        y0, y1 = sorted([sy * 2.0, sy * 10.8]); z0, z1 = sorted([sz * 0.5, sz * (ZF2 + 0.3)])
        Wb = box(-26, 26, y0, y1, z0, z1)
        N = from_mf(Wb - B); nv = N.vertices.copy()
        a = np.abs(nv[:, 1]); nv[:, 1] = np.sign(nv[:, 1]) * np.where(a > 2.4, 2.4 + (a - 2.4) * WS, a)
        # lengthen: outer end moves out WEXT mm, floor keeps the original slope (zf = 0.926 + 0.041|x|)
        ax_ = np.abs(nv[:, 0])
        axn = np.where(ax_ <= 19, ax_, np.where(ax_ < 20, 19 + (ax_ - 19) * (1 + WEXT), ax_ + WEXT))
        zf = lambda q: 0.926 + 0.041 * q
        k = np.where(ax_ > 19, (ZF2 - zf(axn)) / (ZF2 - zf(ax_)), 1.0)
        az = np.abs(nv[:, 2]); nv[:, 2] = np.sign(nv[:, 2]) * (ZF2 - (ZF2 - az) * k)
        nv[:, 0] = np.sign(nv[:, 0]) * axn
        fz0, fz1 = sorted([sz * 0.5, sz * ZF2])
        B = (B + box(-26, 26, y0, y1, fz0, fz1)) - to_mf(trimesh.Trimesh(nv, N.faces, process=False))
BAND = 2.0
B = (B ^ box(-BIG, BIG, -9, 9, -BIG, BIG)) + (B ^ box(-BIG, BIG, 9 + BAND - 0.05, BIG, -BIG, BIG)).translate([0, -BAND, 0]) \
    + (B ^ box(-BIG, BIG, -BIG, -(9 + BAND - 0.05), -BIG, BIG)).translate([0, BAND, 0])
print('pieces after band', len(B.decompose()))

# 3d. canal labels move out LSH (navy pockets; white inserts follow below)
for sx in (-1, 1):
    for sy in (-1, 1):
        for sz in (1, -1):
            x0, x1 = sorted([sx * 30.9, sx * 41.1]); y0, y1 = sorted([sy * 4.3, sy * 8.5])
            z0, z1 = sorted([sz * (ZF2 - 1.0), sz * (ZF2 + 0.3)]); fz0, fz1 = sorted([sz * (ZF2 - 1.0), sz * ZF2])
            P = (box(x0, x1, y0, y1, z0, z1) - B).translate([sx * LSH, 0, 0])
            B = (B + box(x0, x1, y0, y1, fz0, fz1)) - P
def post_y(y, face):            # where an old (post step-3) y ends up
    y2 = Fmap(np.atleast_1d(np.asarray(y, float)), CEN[face])
    return np.where(y2 > 10.5, y2 - BAND, np.where(y2 < -10.5, y2 + BAND, y2))

# 4. new outer shell: rounded rectangle, 0.4 mm edge round top and bottom
sl = []
for i in range(9):
    t = i / 8 * np.pi / 2
    ins = EDGE_R * (1 - np.cos(t)); dz = EDGE_R * (1 - np.sin(t))
    cs = rrect(-HX + ins, HX - ins, -HY + ins, HY - ins, CORNER_R - ins)
    sl.append(cs.extrude(1e-3).translate([0, 0, ZF2 - dz - 1e-3]))
    sl.append(cs.extrude(1e-3).translate([0, 0, -ZF2 + dz]))
shell = mf.Manifold.batch_hull(sl)
B = B ^ shell

# 5. side branding: "G[caddy bag]TTA  CADDY" recessed in both long sides (old tooth graphic removed)
LS = (2 * ZF2) / (2 * ZF)
from logo_a2 import logo_uv, u_bag
from shapely import affinity as _aff
from matplotlib.font_manager import FontProperties
import build_lib
fp_side = FontProperties(fname='/usr/share/fonts/opentype/inter/Inter-Black.otf')
SIDE_DEPTH = 0.6
CAP = (word_boxes[0][5] - word_boxes[0][4]) * LS
BAG_H, LGAP, WGAP, GAPMIN = 1.33 * CAP, 0.45, 3.5, 0.5
def _soft(cs): return cs.offset(-0.15, mf.JoinType.Round, circular_segments=16).offset(0.15, mf.JoinType.Round, circular_segments=16)
def _word(w):
    old = build_lib.fp; build_lib.fp = fp_side
    cs, bb = text_cs(w, CAP); build_lib.fp = old
    return _soft(cs), bb                      # centred on x, baseline at v = 0
def _shp_cs(g):
    rings = []
    for p in getattr(g, 'geoms', [g]):
        rings.append(np.array(p.exterior.coords)[:-1])
        for h in p.interiors: rings.append(np.array(h.coords)[:-1])
    return mf.CrossSection(rings, mf.FillRule.EvenOdd)
def _shp(cs):
    from shapely.geometry import Polygon as _Poly
    from shapely.ops import unary_union as _uu
    return _uu([_Poly(r).buffer(0) for r in cs.to_polygons()])
def _fit_after(left_shape, right_shape, gap):
    lo, hi = -20.0, 40.0                       # bisection on x shift until the true gap equals `gap`
    for _ in range(60):
        mid = (lo + hi) / 2
        if left_shape.distance(_aff.translate(right_shape, mid, 0)) < gap: lo = mid
        else: hi = mid
    return hi
def _gutta():
    g, gb = _word('G'); t, tb = _word('TTA')
    gS = _shp(g)
    bag = u_bag(CAP, spread=0.85, top_shift=0.7, cone_rise=2.0)
    bx0, by0, bx1, by1 = bag.bounds; bag = _aff.translate(bag, -bx0, -by0)
    xb = _fit_after(gS, bag, GAPMIN); bag = _aff.translate(bag, xb, 0)
    tS = _shp(t); xt = _fit_after(bag, tS, GAPMIN)
    letters = g + t.translate([xt, 0]); bagcs = _shp_cs(bag)
    cs = letters + bagcs
    allS = _shp(cs); x0, _, x1, _ = allS.bounds
    global GUTTA_PARTS
    GUTTA_PARTS = (letters.translate([-(x0 + x1) / 2, 0]), bagcs.translate([-(x0 + x1) / 2, 0]))
    print('gaps: G-bag %.2f, bag-T %.2f' % (gS.distance(bag), bag.distance(_aff.translate(tS, xt, 0))))
    return cs.translate([-(x0 + x1) / 2, 0]), x1 - x0
WORDS = {}
WORDS['GUTTA'] = _gutta()
_c, _cb = _word('CADDY'); WORDS['CADDY'] = (_c, _cb[2] - _cb[0])
_tot = WORDS['GUTTA'][1] + WGAP + WORDS['CADDY'][1]
LAYOUT = {'GUTTA': -_tot / 2 + WORDS['GUTTA'][1] / 2, 'CADDY': _tot / 2 - WORDS['CADDY'][1] / 2}
print('branding width %.1f, centres' % _tot, {k: round(v, 2) for k, v in LAYOUT.items()}, 'bag height %.2f' % BAG_H)
SIDE_WHITE, SIDE_ORANGE = [], []
for (sy, side, x0, x1, z0, z1) in word_boxes:
    word = 'GUTTA' if side < 0 else 'CADDY'
    cs = WORDS[word][0]
    zc = (z0 + z1) / 2 * LS; xc = LAYOUT[word]
    def _place(c):
        T = c.translate([0, -CAP / 2]).extrude(SIDE_DEPTH + 0.5).rotate([90, 0, 0])
        if sy < 0: return T.translate([xc, -HY + SIDE_DEPTH, zc])
        return T.mirror([0, 0, 1]).mirror([0, 1, 0]).translate([xc, HY - SIDE_DEPTH, -zc])
    B = B - _place(cs)
    if word == 'GUTTA':
        SIDE_WHITE.append(_place(GUTTA_PARTS[0])); SIDE_ORANGE.append(_place(GUTTA_PARTS[1]))
    else:
        SIDE_WHITE.append(_place(cs))

# 6. rinse wells (flat, centred between label and end) + RINSE recessed in the floor
RW = dict(u0=32.45, u1=59.45, y0=-3.6, y1=3.6, r=3.0, depth=2.5, fil=1.0)
CAP = 3.0; RAISE = 0.4
def rinse_well(sx, sz):
    x0, x1 = sorted([sx * RW['u0'], sx * RW['u1']]); sls = []
    for i in range(11):
        t = i / 10 * np.pi / 2
        ins = RW['fil'] * (1 - np.cos(t)); h = RW['depth'] - RW['fil'] * np.sin(t)
        cs = rrect(x0 + ins, x1 - ins, RW['y0'] + ins, RW['y1'] - ins, RW['r'] - ins)
        sls.append(cs.extrude(1e-3).translate([0, 0, ZF2 - h]))
    sls.append(rrect(x0, x1, RW['y0'], RW['y1'], RW['r']).extrude(0.5).translate([0, 0, ZF2 + 0.2]))
    M = mf.Manifold.batch_hull(sls)
    return M if sz > 0 else M.mirror([0, 0, 1]).mirror([0, 1, 0])
for sx in (-1, 1):
    for sz in (1, -1):
        B = B - rinse_well(sx, sz)
        cs, _ = text_cs('RINSE', CAP)
        T = cs.extrude(RAISE + 0.05)                      # raised letters on the rinse-well floor
        ucen = sx * (RW['u0'] + RW['u1']) / 2; zfl = ZF2 - RW['depth']
        if sz > 0: T = T.translate([ucen, -CAP / 2, zfl - 0.05])
        else: T = T.translate([ucen, -CAP / 2, 0]).mirror([0, 1, 0]).mirror([0, 0, 1]).translate([0, 0, -zfl + 0.05])
        B = B + T

# 7. slots: 0.4 mm chamfer on the top edge, 0.5 mm fillet where floor meets wall
SLOT_X0, SLOT_X1, SLOT_R = 1.356, 63.394, 0.55
FLOOR = 1.17; CH = 0.4; CHW = 0.25; FR = 0.5   # chamfer 0.25 wide x 0.4 deep (inserts are 0.41 from the edge)
slots = {f: [tuple(sorted([float(post_y(c, f)[0]) - (5.2 - SSH), float(post_y(c, f)[0]) + (5.2 - SSH)])) for c in CEN[f]] for f in (1, -1)}
print('new slots', slots)
def flipz(M, sz): return M if sz > 0 else M.mirror([0, 0, 1])
for sz, ys in slots.items():
    for (ya, yb) in ys:
        for sx in (-1, 1):
            x0, x1 = sorted([sx * SLOT_X0, sx * SLOT_X1])
            out_cs = rrect(x0, x1, ya, yb, SLOT_R)
            # chamfer: hull of outline just below face and outline grown by CH at/above face
            cham = mf.Manifold.batch_hull([out_cs.extrude(1e-3).translate([0, 0, ZF2 - CH]),
                                           out_cs.offset(CHW * (CH + 0.2) / CH, mf.JoinType.Round, circular_segments=32).extrude(1e-3).translate([0, 0, ZF2 + 0.2])])
            B = B - flipz(cham, sz)
            # fillet: prism band near floor minus convex air hull (air shrinks toward the floor)
            sl = []
            for i in range(9):
                t = i / 8 * np.pi / 2
                ins = FR - FR * np.sin(t); h = FR - FR * np.cos(t)
                sl.append(out_cs.offset(-ins, mf.JoinType.Round, circular_segments=32).extrude(1e-3).translate([0, 0, FLOOR + h]))
            sl.append(out_cs.extrude(1e-3).translate([0, 0, FLOOR + FR + 0.05]))
            air = mf.Manifold.batch_hull(sl)
            band = out_cs.offset(0.1, mf.JoinType.Round, circular_segments=32).extrude(FR + 0.04).translate([0, 0, FLOOR - 0.01]) - air
            B = B + flipz(band, sz)

# 8. canal wells: ramp at the outer end so a cone can lie half in / half out
WR, WYC, WXC = 4.0, 2.4 + 4.0 * WS, 21.0 + WEXT          # end radius, well centre y, end-arc centre x
RD, RRUN = 2.0, 3.0                    # ramp depth and run (~34 deg)
for sz in (1, -1):
    for sx in (-1, 1):
        for sy in (-1, 1):
            c0 = mf.CrossSection.circle(WR, 64).scale([1, WS]).translate([sx * WXC, sy * WYC])
            ext = RRUN * (RD + 0.3) / RD
            c1 = mf.CrossSection.circle(WR, 64).scale([1, WS]).translate([sx * (WXC + ext), sy * WYC])
            ramp = mf.Manifold.batch_hull([c0.extrude(1e-3).translate([0, 0, ZF2 - RD]),
                                           c1.extrude(1e-3).translate([0, 0, ZF2 + 0.3])])
            B = B - flipz(ramp, sz)

B = B ^ shell                      # trim anything added past the outer shell (open slot ends)
assert B.status() == mf.Error.NoError
nb = from_mf(B)
print('navy', len(nb.faces), nb.is_volume, nb.bounds.round(3).tolist(), 'pieces', B.decompose().__len__())

# white inserts follow the same moves
out = []
for c in W.split(only_watertight=False):
    cen = c.bounds.mean(0); v = c.vertices.copy()
    if abs(cen[1]) > YB: v[:, 0] *= S
    if cen[2] > 0:
        v[:, 2] -= TZ
        if cen[1] > YB: v[:, 1] -= YS
    else:
        v[:, 2] += TZ
        if cen[1] < -YB: v[:, 1] += YS
    f = 1 if cen[2] > 0 else -1
    cy = cen[1] - (YS if (f == 1 and cen[1] > YB) else (-YS if (f == -1 and cen[1] < -YB) else 0))
    v[:, 1] += float(post_y(cy, f)[0]) - cy
    if 30.9 < abs(cen[0]) < 41.1 and 4.3 < abs(cen[1]) < 8.5: v[:, 0] += np.sign(cen[0]) * LSH
    out.append(trimesh.Trimesh(v, c.faces, process=False))
nw = trimesh.util.concatenate(out)
print('white', len(nw.faces), nw.bounds.round(3).tolist())
print('overlap navy/white', (B ^ to_mf(nw)).volume())
np.save('navy_v.npy', nb.vertices); np.save('navy_f.npy', nb.faces)
SW = SIDE_WHITE[0]
for m_ in SIDE_WHITE[1:]: SW = SW + m_
SO = SIDE_ORANGE[0]
for m_ in SIDE_ORANGE[1:]: SO = SO + m_
SW = SW ^ shell; SO = SO ^ shell
print('side inserts: white %.1f mm3, orange %.1f mm3; overlap with navy %.4f / %.4f' % (SW.volume(), SO.volume(), (SW ^ B).volume(), (SO ^ B).volume()))
nw = trimesh.util.concatenate([nw, from_mf(SW)])
no = from_mf(SO)
np.save('orange_v.npy', no.vertices); np.save('orange_f.npy', no.faces)
np.save('white_v.npy', nw.vertices); np.save('white_f.npy', nw.faces)
