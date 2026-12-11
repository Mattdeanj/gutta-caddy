import sys; sys.path.insert(0,'/tmp/gc/Gutta-Caddy-handoff/source')
import numpy as np, trimesh
from build_lib import to_mf, from_mf, box
O='/tmp/w/out/'
L=lambda n: to_mf(trimesh.Trimesh(np.load(O+n+'_v.npy'),np.load(O+n+'_f.npy'),process=False))
for v in 'BC':
    R=L('rail'+v); S=L('slider%s_light'%v)
    for xc,lab in [(0.7,'detent'),(0.7+1.75,'between clicks')]:
        Si=S.translate([xc,0,0])
        I=R^Si
        post=box(xc+3.5-0.6,xc+3.5+0.6,-0.7,0.7,0,8)
        print(v,lab,'overlap total %.3f mm3, outside post zone %.4f'%(I.volume(),(I-post).volume()), 'bbox', np.round(from_mf(I).bounds,2).tolist() if I.volume()>0 else '')
