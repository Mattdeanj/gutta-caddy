import sys; sys.path.insert(0,'/tmp/gc/Gutta-Caddy-handoff/source'); sys.path.insert(0,'/tmp/s')
import numpy as np, trimesh
from load import load
from render2 import render
M='/tmp/gc/Gutta-Caddy-handoff/source/meshes/'; MO='/tmp/w/mock/'; O2='/tmp/w/out2/'
L=lambda p: trimesh.Trimesh(np.load(p+'_v.npy'),np.load(p+'_f.npy'),process=False)
NAVY=(34/255,46/255,64/255); WH=(0.97,0.97,0.955); OR=(232/255,100/255,44/255); SLC=(0.86,0.88,0.90)
A7=load('/tmp/w/t/3D/Objects/object_1.model')[1]
def sliderA(x,yc,sx):
    v=A7.vertices.copy(); v[:,2]*=-1; v[:,2]+=1.17-v[:,2].min(); f=A7.faces[:,::-1]
    if sx<0: v[:,0]*=-1; f=f[:,::-1]
    v[:,0]+=x; v[:,1]+=yc; return trimesh.Trimesh(v,f,process=False)
def sliderBC(kind,x,yc,sx):
    m=L(O2+'slider%s_std'%kind); v=m.vertices.copy(); f=m.faces
    if sx<0: v[:,0]*=-1; f=f[:,::-1]
    v[:,0]+=x; v[:,1]+=yc; v[:,2]+=-1.10; return trimesh.Trimesh(v,f,process=False)
def scene(kind):
    if kind=='A': parts=[(L(M+'navy'),NAVY),(L(M+'white'),WH),(L(M+'orange'),OR)]; rows=[16.5,-17.7]
    else: parts=[(L(MO+kind+'_navy'),NAVY),(L(MO+kind+'_white'),WH),(L(MO+kind+'_orange'),OR)]; rows=list(np.load(MO+kind+'_rows.npy'))
    pos=[(-56.93+3.5*6,rows[0],1),(7.93+3.5*3,rows[0],-1),(-56.93+3.5*10,rows[1],1),(7.93+3.5*8,rows[1],-1)]
    for x,yc,sx in pos:
        parts.append((sliderA(x,yc,sx) if kind=='A' else sliderBC(kind,x,yc,sx),SLC))
    return parts
if __name__=='__main__':
    for k in 'ABC':
        sc=scene(k)
        if 'hero' in sys.argv: render(sc,[-0.45,-0.85,0.95],0.07,'/tmp/w/mock/hero_%s.png'%k,pad=1)
        if 'top' in sys.argv: render(sc,[0,-0.0005,1],0.06,'/tmp/w/mock/top_%s.png'%k,pad=0)
        if 'end' in sys.argv: render(sc,[-1,-0.25,0.5],0.04,'/tmp/w/mock/end_%s.png'%k,pad=1)
