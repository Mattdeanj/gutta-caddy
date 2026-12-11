fp = None
import numpy as np, trimesh, manifold3d as mf
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon
from shapely import affinity

def to_mf(m):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32),
                               tri_verts=np.asarray(m.faces, np.uint32)))

def from_mf(M):
    mm = M.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)

def box(x0, x1, y0, y1, z0, z1):
    return mf.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def rrect(x0, x1, y0, y1, r):
    return mf.CrossSection.square([x1 - x0 - 2 * r, y1 - y0 - 2 * r]).translate([x0 + r, y0 + r]).offset(r, mf.JoinType.Round, circular_segments=48)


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


fp = FontProperties(fname='/usr/share/fonts/opentype/inter/Inter-Bold.otf')
