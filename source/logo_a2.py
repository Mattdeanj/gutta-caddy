import numpy as np
from shapely.geometry import box as sbox, Polygon, LineString
from shapely.ops import unary_union
from shapely import affinity

def rrect(x, y, w, h, r):
    return sbox(x + r, y + r, x + w - r, y + h - r).buffer(r, resolution=16)

def cone():
    cap = rrect(-3.5, 0, 7, 6, 1.5)
    body = Polygon([(-3, 6), (3, 6), (0.8, 56), (-0.8, 56)])
    return unary_union([cap, body])

def place(g, tx, ty, rot):
    return affinity.translate(affinity.rotate(g, rot, origin=(0, 0)), tx, ty)

def logo_svgspace(strap_w=7.0):
    parts = [place(cone(), 8, -62, 6), place(cone(), 16, -68, 12), place(cone(), 24, -60, 19),
             rrect(-16, -30, 32, 70, 7), rrect(-19, -38, 38, 9, 3)]
    t = np.linspace(0, 1, 40)
    p0, p1, p2 = np.array([16, -22]), np.array([38, 6]), np.array([16, 34])
    pts = ((1 - t)[:, None] ** 2) * p0 + (2 * (1 - t) * t)[:, None] * p1 + (t ** 2)[:, None] * p2
    parts.append(LineString(pts).buffer(strap_w / 2, cap_style=1))
    g = unary_union(parts)
    return affinity.rotate(g, 25, origin=(0, 0))          # SVG rotate(25): clockwise on screen (y down)

def logo_uv(height_mm):
    g = logo_svgspace()
    g = affinity.scale(g, 1, -1, origin=(0, 0))           # SVG y-down -> v-up
    minx, miny, maxx, maxy = g.bounds
    k = height_mm / (maxy - miny)
    g = affinity.scale(g, k, k, origin=(0, 0))
    minx, miny, maxx, maxy = g.bounds
    return affinity.translate(g, -(minx + maxx) / 2, -(miny + maxy) / 2)

def u_bag(cap, slant=16.0, stem=None, cone_rise=1.8, spread=1.0, top_shift=0.6):
    """Letter-U caddy bag (v up, baseline at 0): open U slanted right, sling on the right, slim cones fanning right."""
    from shapely.geometry import Point
    W = 0.86 * cap                      # outer width of the U
    s = stem if stem else 0.215 * cap   # stem thickness ~ Inter Black stems
    r = W / 2
    outer = unary_union([sbox(0, r, W, cap), Point(r, r).buffer(r, resolution=32)])
    inner = unary_union([sbox(s, r, W - s, cap + 5), Point(r, r).buffer(r - s, resolution=32)])
    U = outer.difference(inner)
    lips = unary_union([sbox(-0.22, cap - 0.42, s + 0.08, cap), sbox(W - s - 0.08, cap - 0.42, W + 0.22, cap)])
    U = unary_union([U, lips])
    # slim cones: tips rest together low in the bowl, tops fan out above the rim toward the right
    cl = []
    for i in range(3):
        bot = np.array([r - 0.45 + 0.28 * i, s + 0.45])
        top = np.array([r - 0.55 + spread * i + top_shift, cap + cone_rise + (0.25 if i == 1 else 0.0)])
        d = top - bot; Ln = np.linalg.norm(d); u = d / Ln; nrm = np.array([-u[1], u[0]])
        body = Polygon([bot + nrm * 0.07, bot - nrm * 0.07, top - nrm * 0.23, top + nrm * 0.23])
        cap_c = affinity.rotate(rrect(-0.29, 0, 0.58, 0.42, 0.12), np.degrees(np.arctan2(u[1], u[0])) - 90, origin=(0, 0))
        cl.append(unary_union([body, affinity.translate(cap_c, *top)]))
    # sling: arc outside the right stem
    t = np.linspace(0, 1, 40)
    p0, p1, p2 = np.array([W, cap * 0.78]), np.array([W + 1.25, cap * 0.45]), np.array([W - 0.15, cap * 0.12])
    pts = ((1 - t)[:, None] ** 2) * p0 + (2 * (1 - t) * t)[:, None] * p1 + (t ** 2)[:, None] * p2
    sling = LineString(pts).buffer(0.24, cap_style=1)
    g = unary_union([U] + cl + [sling])
    g = affinity.rotate(g, -slant, origin=(r, 0))   # slant right (top toward +u)
    minx, miny, maxx, maxy = g.bounds
    return affinity.translate(g, -minx, -miny)
