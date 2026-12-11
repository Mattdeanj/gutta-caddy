"""Revision 5: C2 slider with see-through arrowheads at the index: base toward the centre, point at the slider edge. Else identical to revision 2."""
import sys; sys.path.insert(0,'/tmp/s')
import numpy as np
import variants2 as V
from build_lib import from_mf
OUT='/tmp/w/out5/'
BASE=1.3; YB=2.0; TIP=0.3   # base width, base y (wall inner face is 1.75, edge 2.85), opening at the edge
def notches():
    m=None
    for sg in (1,-1):
        pts=[(-BASE/2,sg*YB),(BASE/2,sg*YB),(TIP/2,sg*2.9),(-TIP/2,sg*2.9)]
        a=V.cs(pts).extrude(8).translate([0,0,1])
        m=a if m is None else m+a
    return m
def sliderC4(t,firm=False):
    s=V.mf.Manifold.cube([V.XC-V.XO,5.7,V.TOP_C-V.ZL_C]).translate([V.XO,-2.85,V.ZL_C])
    wall=V.cs([(1.75,V.ZL_C+0.01),(1.75,3.6),(1.12,2.97),(1.12,2.8),(1.42,2.5),(2.55,2.5),(2.85,2.8),(2.85,V.ZL_C+0.01)])
    w=V.ext_x(wall,V.XO,V.XC); s=s+w+V.mirror_y(w)
    s=s-V.box(V.XO-1,V.XC+1,-0.9,0.9,V.ZL_C-1,V.ZL_C+V.HB+0.2)
    s=V.tongue(s,t,V.ZL_C,V.TOP_C)
    s=s-notches()
    return V.firm_mark(s,V.TOP_C) if firm else s
if __name__=='__main__':
    for n,a in (('sliderC_std',(0.84,)),('sliderC_firm',(1.0,True))):
        Mx=sliderC4(*a).simplify(0.002); m=from_mf(Mx); np.save(OUT+n+'_v.npy',m.vertices); np.save(OUT+n+'_f.npy',m.faces)
        print(n,m.is_volume,Mx.status(),Mx.genus(),len(m.split(only_watertight=False)),np.round(m.bounds,2).tolist())
