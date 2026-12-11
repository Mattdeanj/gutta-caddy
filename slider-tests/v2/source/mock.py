"""Visual mock-up only (NOT print files): V13 body with slider type B2 or C2 built in, tool narrowed by the slot saving."""
import sys, os; sys.path.insert(0,'/tmp/gc/Gutta-Caddy-handoff/source'); sys.path.insert(0,'/tmp/s')
import numpy as np, trimesh, manifold3d as mf
from build_lib import to_mf, from_mf, box
import variants2 as V
M='/tmp/gc/Gutta-Caddy-handoff/source/meshes/'; OUT='/tmp/w/mock/'
T=lambda n: trimesh.Trimesh(np.load(M+n+'_v.npy'),np.load(M+n+'_f.npy'),process=False)
BIG=200; ZS=-1.10; XS=-56.93+13.3          # test frame -> body frame (left rail, tick 18 at x=-56.93)
V.XE=-13.3+49+6.25; V.GK=range(-5,10)      # full-length rail: ticks 18..25
YU0,YU1=12.2,20.8; YL0,YL1=-22.0,-13.4     # top-face slot bands (bottom face = same after a 180 deg turn about x)
def rotx(m): return m.rotate([180,0,0])
def half_ops(Hm, r, filler=None):
    """Hm: manifold of one half (z>=0 frame). close each slot band by r."""
    c=Hm^box(-BIG,BIG,YL1-0.0,YU0+0.0,-BIG,BIG)
    up=(Hm^box(-BIG,BIG,YU1,BIG,-BIG,BIG)).translate([0,-r,0]); lo=(Hm^box(-BIG,BIG,-BIG,YL0,-BIG,BIG)).translate([0,r,0])
    out=c+up+lo
    if filler is not None:
        out=out+(filler^box(-BIG,BIG,YU0-0.02,YU1-r+0.02,-BIG,BIG))+(filler^box(-BIG,BIG,YL0+r-0.02,YL1+0.02,-BIG,BIG))
    return out
def rails(kind, r):
    """returns (cut, add) manifolds for the four rails of the top half, body frame"""
    w=8.6-r; cut=None; add=None
    for yc in ((YU0+YU1-r)/2, (YL0+r+YL1)/2):
        for sx in (1,-1):
            if kind=='C':
                c=box(V.X0-1,V.XE,-V.WS_C,V.WS_C,V.ZF,V.F+1)
                for ch in V.chamfer_edges(V.WS_C): c=c+V.ext_x(ch,V.X0-1,V.XE)
                a=V.ext_x(V.railC_cs,V.X0,V.XE+0.01)-V.detent_cut(V.ZL_C,-2,2)-V.entry_ramp_cut(V.ZL_C,-2,2)+V.gate_bump(V.ZL_C)
            else:
                c=V.ext_x(V.cs(V.chanB),V.X0-1,V.XE)
                for ch in V.chamfer_edges(2.3): c=c+V.ext_x(ch,V.X0-1,V.XE)
                c=c+V.detent_cut(V.ZFB,-V.LANE,V.LANE)+V.entry_ramp_cut(V.ZFB,-V.LANE,V.LANE)
                a=V.gate_bump(V.ZFB)
            tr=lambda m: (m.translate([XS,yc,ZS]) if sx==1 else m.translate([XS,0,ZS]).mirror([1,0,0]).translate([0,yc,0]))
            cut=tr(c) if cut is None else cut+tr(c); add=tr(a) if add is None else add+tr(a)
    return cut,add
def build(kind):
    r={'B':4.0,'C':2.0}[kind]
    N=to_mf(T('navy')); W=to_mf(T('white')); Og=to_mf(T('orange'))
    hull=to_mf(T('navy').convex_hull)
    top=box(-BIG,BIG,-BIG,BIG,0,BIG)
    cut,add=rails(kind,r)
    res={}
    halves=[]
    for flip in (False,True):
        n=rotx(N) if flip else N; h=rotx(hull) if flip else hull
        b=half_ops(n^top, r, h^top)
        shell_new=half_ops(h^top, r, h^top)
        b=(b-cut)+(add^shell_new)
        halves.append(rotx(b) if flip else b)
    res['navy']=halves[0]+halves[1]
    wh=[]
    for flip in (False,True):
        w=rotx(W) if flip else W
        x=half_ops(w^top, r)-cut
        wh.append(rotx(x) if flip else x)
    res['white']=wh[0]+wh[1]
    res['orange']=(Og^box(-BIG,BIG,0,BIG,-BIG,BIG)).translate([0,-r,0])+(Og^box(-BIG,BIG,-BIG,0,-BIG,BIG)).translate([0,r,0])
    for k,m in res.items():
        t=from_mf(m); np.save(OUT+'%s_%s_v.npy'%(kind,k),t.vertices); np.save(OUT+'%s_%s_f.npy'%(kind,k),t.faces); print(kind,k,np.round(t.bounds,2).tolist(),len(t.faces))
    np.save(OUT+kind+'_rows.npy',np.array([(YU0+YU1-r)/2,(YL0+r+YL1)/2]))
if __name__=='__main__':
    for k in sys.argv[1:]: build(k)
