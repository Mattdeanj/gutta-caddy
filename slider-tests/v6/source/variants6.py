"""Revision 6: adds short-arrow C2 sliders (arrow base at y=2.2 instead of 2.0, plus a small side dot to tell them apart)
and a face-down copy of the C2 rail. Everything else identical to revision 5."""
import sys, shutil, glob; sys.path.insert(0,'/tmp/s')
import numpy as np
import variants2 as V, variants5 as V5
from build_lib import from_mf
OUT='/tmp/w/out6/'
def short_mark(s): return s-V.mf.Manifold.cylinder(1,0.4,circular_segments=24).translate([3.9,2.15,V.TOP_C-0.3])
if __name__=='__main__':
    for d in ('/tmp/w/out2/','/tmp/w/out5/'):          # v2 rails, B sliders, A+ ; v5 C sliders (overwrite the v2 ones)
        for f in glob.glob(d+'*.npy'): shutil.copy(f,OUT)
    V5.YB=2.2
    for n,a in (('sliderC_std_short',(0.84,)),('sliderC_firm_short',(1.0,True))):
        Mx=short_mark(V5.sliderC4(*a)).simplify(0.002); m=from_mf(Mx); np.save(OUT+n+'_v.npy',m.vertices); np.save(OUT+n+'_f.npy',m.faces)
        print(n,m.is_volume,Mx.status(),Mx.genus(),len(m.split(only_watertight=False)),np.round(m.bounds,2).tolist())
    # face-down copy of the C2 rail: identical rail, but the recessed numbers and ticks are filled flush,
    # so the slicer does not put supports inside them (this copy tests the click on supports, not the labels)
    import trimesh
    from build_lib import to_mf
    R=trimesh.Trimesh(np.load(OUT+'railC_v.npy'),np.load(OUT+'railC_f.npy'),process=False); RM=to_mf(R)
    plan=RM.slice(1.0)                                    # full outline below the slot floor
    fill=plan.extrude(1.0).translate([0,0,V.F-1.0])-V.box(V.X0-1,V.X1+1,-V.WS_C-0.26,V.WS_C+0.26,0,V.F+1)
    Mx=(RM+fill).simplify(0.002); m=from_mf(Mx); np.save(OUT+'railC_fd_v.npy',m.vertices); np.save(OUT+'railC_fd_f.npy',m.faces)
    print('railC_fd',m.is_volume,Mx.status(),len(m.split(only_watertight=False)),np.round(m.bounds,2).tolist(),'added volume %.2f mm3'%(Mx.volume()-RM.volume()))
    # the slot, rail head, grooves and gate must be untouched
    core=V.box(V.X0-1,V.X1+1,-V.WS_C-0.25,V.WS_C+0.25,0,V.F+1)
    print('slot region changed volume: %.5f'%((Mx^core).volume()-(RM^core).volume()))
