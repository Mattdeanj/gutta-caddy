import sys; sys.path.insert(0,'/tmp/gc/Gutta-Caddy-handoff/source'); sys.path.insert(0,'/tmp/s')
import numpy as np, trimesh
from PIL import Image
from build_lib import to_mf, from_mf, box
MO='/tmp/w/mock/'; O5='/tmp/w/out5/'; OUT='/tmp/w/fly/'
L=lambda p: trimesh.Trimesh(np.load(p+'_v.npy'),np.load(p+'_f.npy'),process=False)
NAVY=np.array([34,46,64])/255; WH=np.array([0.97,0.97,0.955]); OR=np.array([232,100,44])/255; SL=np.array([0.93,0.94,0.95])
def render(items,cdir,px,out,pad=1,ss=2):
    c=np.array(cdir,float); c/=np.linalg.norm(c); f=-c
    right=np.cross(f,[0,0,1]); right/=np.linalg.norm(right); up=np.cross(right,f)
    R=np.vstack([right,up,-f]); p=px/ss
    ms=[(trimesh.Trimesh(m.vertices@R.T,m.faces,process=False),k) for m,k in items]
    allv=np.vstack([m.vertices for m,_ in ms])
    us=np.arange(allv[:,0].min()-pad,allv[:,0].max()+pad,p); ws=np.arange(allv[:,1].min()-pad,allv[:,1].max()+pad,p)
    us=us[:len(us)//ss*ss]; ws=ws[:len(ws)//ss*ss]
    U,W=np.meshgrid(us,ws[::-1]); N=U.size
    o=np.c_[U.ravel(),W.ravel(),np.full(N,allv[:,2].max()+50)]; d=np.array([0,0,-1.0])
    best=np.full(N,np.inf); col=np.zeros((N,4))
    L1=R@np.array([-0.4,-0.6,0.9]); L1/=np.linalg.norm(L1); L2=R@np.array([0.6,0.2,0.4]); L2/=np.linalg.norm(L2)
    for m,base in ms:
        for s in range(0,N,400000):
            oo=o[s:s+400000]
            loc,ir,it=m.ray.intersects_location(oo,np.tile(d,(len(oo),1)),multiple_hits=False)
            if len(ir)==0: continue
            dist=oo[ir,2]-loc[:,2]; idx=s+ir; k=dist<best[idx]; idx=idx[k]; it=it[k]; best[idx]=dist[k]
            n=m.face_normals[it]; n=np.where((n@d)[:,None]>0,-n,n)
            sh=0.35+0.55*np.clip(n@L1,0,1)+0.2*np.clip(n@L2,0,1)
            col[idx,:3]=np.clip(base[None,:]*sh[:,None]+0.03,0,1); col[idx,3]=1
    a=col.reshape(U.shape+(4,)); H,Wd=a.shape[:2]
    a[...,:3]*=a[...,3:]; a=a.reshape(H//ss,ss,Wd//ss,ss,4).mean((1,3))
    a[...,:3]=np.where(a[...,3:]>0,a[...,:3]/np.maximum(a[...,3:],1e-6),0)
    Image.fromarray((a*255).round().astype(np.uint8),'RGBA').save(out); print(out,a.shape)
def slider(x,yc,sx):
    m=L(O5+'sliderC_std'); v=m.vertices.copy(); f=m.faces
    if sx<0: v[:,0]*=-1; f=f[:,::-1]
    v[:,0]+=x; v[:,1]+=yc; v[:,2]+=-1.10; return trimesh.Trimesh(v,f,process=False)
rows=list(np.load(MO+'C_rows.npy'))
body=[(L(MO+'C_navy'),NAVY),(L(MO+'C_white'),WH),(L(MO+'C_orange'),OR)]
pos=[(-56.93+3.5*6,rows[0],1),(7.93+3.5*3,rows[0],-1),(-56.93+3.5*10,rows[1],1),(7.93+3.5*8,rows[1],-1)]
sl=[(slider(*p),SL) for p in pos]
w=sys.argv[1]
if w=='hero': render(body+sl,[-0.45,-0.85,0.95],0.05,OUT+'hero_C.png')
if w=='top': render(body+sl,[0,-0.0005,1],0.05,OUT+'top_C.png',pad=0.5)
if w=='top2': render(body+sl,[0,-0.0005,1],0.02,OUT+'top2_C.png',pad=0.5)
if w=='close':
    x,yc,_=pos[2]; B=box(x-17,x+17,yc-9.5,-24.5+0.0,-7,7) if False else box(x-17,x+17,-25,yc+11,-7,7)
    parts=[(from_mf(to_mf(m)^B),c) for m,c in body]+[sl[2]]
    render(parts,[-0.35,-0.8,1],0.016,OUT+'close_C.png',pad=0.5)
