"""One-colour slider test piece: a 42 mm section of the maxillary +y rail (outer open end with stop, numbers 18-21.5),
closed at the inner cut. Built from the CURRENT body meshes (navy_v/f.npy). The y window below matches the V9-V12
layout; for V13 (2 mm narrower) shift the y window by -1 (the +y slot centre moved from 17.5 to 16.5).
The rail itself has not changed since V7, so the existing V9 test file is still valid for V13."""
import numpy as np, trimesh
from build_lib import to_mf, from_mf, box
ZF2=5.87; DY=-1.0   # V13
B=to_mf(trimesh.Trimesh(np.load('navy_v.npy'),np.load('navy_f.npy'),process=False))
D=(B ^ box(-63,-24.7, 9.9+DY,26.4+DY, -1.1, 6.5)) + box(-26.2,-24.7, 12.6+DY,22.0+DY, -1.1, ZF2)
D=D.translate([0,0,1.1]); d=from_mf(D); np.save('demo_v.npy',d.vertices); np.save('demo_f.npy',d.faces); print(d.bounds)
