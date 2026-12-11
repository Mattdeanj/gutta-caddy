"""V7 slider: original snap-on slider, scaled 7/8 along the rail (x) and slimmed in y with the same map as the rail.
Writes slider7_v.npy / slider7_f.npy (used by pack7.py and render3d.py)."""
import os
H = os.environ.get('GC_HOME', os.path.expanduser('~'))  # workspace; rebuild.sh sets it
import numpy as np, trimesh
from load import load
SD,SA,SW0,SW1,SSH=0.6,1.0,4.3,4.7,0.9
def g(u):
    a=np.abs(u)
    r=np.where(a<=SA,a*(SA-SD)/SA,np.where(a<=SW0,a-SD,np.where(a<=SW1,(SW0-SD)+(a-SW0)*((SW1-SSH)-(SW0-SD))/(SW1-SW0),a-SSH)))
    return np.sign(u)*r
s=load(H+'/x1/3D/Objects/object_1.model')[1]
v=s.vertices.copy(); v[:,0]*=0.875; v[:,1]=g(v[:,1])
np.save('slider7_v.npy',v); np.save('slider7_f.npy',s.faces); print('slider', trimesh.Trimesh(v,s.faces).bounds)
