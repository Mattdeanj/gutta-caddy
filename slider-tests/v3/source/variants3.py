"""Revision 3: C2 slider with a bold pointer ('noon marker'). Everything else is identical to revision 2."""
import sys, os; sys.path.insert(0,'/tmp/s')
import numpy as np, manifold3d as mf
import variants2 as V
from build_lib import from_mf
OUT='/tmp/w/out3/'
MD=0.36      # marker depth = first layer 0.2 + one 0.16 layer (slider prints top-down)
def marker(top, y_in=1.6, y_out=2.85, base=2.0, tip=0.5, depth=MD):
    """two arrowheads on the side strips, tips at the slider's long edges, centred on the index (x=0)"""
    m=None
    for sg in (1,-1):
        pts=[(-base/2,sg*y_in),(base/2,sg*y_in),(tip/2,sg*(y_out+0.01)),(-tip/2,sg*(y_out+0.01))]
        a=V.cs(pts).extrude(depth+0.01).translate([0,0,top-depth])
        m=a if m is None else m+a
    return m
def sliderC3(t,firm=False):
    s=V.mf.Manifold.cube([V.XC-V.XO,5.7,V.TOP_C-V.ZL_C]).translate([V.XO,-2.85,V.ZL_C])
    wall=V.cs([(1.75,V.ZL_C+0.01),(1.75,3.6),(1.12,2.97),(1.12,2.8),(1.42,2.5),(2.55,2.5),(2.85,2.8),(2.85,V.ZL_C+0.01)])
    w=V.ext_x(wall,V.XO,V.XC); s=s+w+V.mirror_y(w)
    s=s-V.box(V.XO-1,V.XC+1,-0.9,0.9,V.ZL_C-1,V.ZL_C+V.HB+0.2)
    s=V.tongue(s,t,V.ZL_C,V.TOP_C)
    s=s-marker(V.TOP_C)
    return V.firm_mark(s,V.TOP_C) if firm else s
def save(name,Mx):
    Mx=Mx.simplify(0.002); m=from_mf(Mx); np.save(OUT+name+'_v.npy',m.vertices); np.save(OUT+name+'_f.npy',m.faces)
    print(name,m.is_volume,Mx.status(),np.round(m.bounds,2).tolist(),len(m.faces)); return m
if __name__=='__main__':
    save('sliderC_std',sliderC3(0.84)); save('sliderC_firm',sliderC3(1.0,True))
    save('markerC',marker(V.TOP_C,depth=MD-0.0))
