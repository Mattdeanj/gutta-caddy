import sys; sys.path.insert(0,'/tmp/gc/Gutta-Caddy-handoff/source')
import numpy as np, trimesh
from PIL import Image
from load import load
O='/tmp/w/out/'
def T(n): return trimesh.Trimesh(np.load(O+n+'_v.npy'),np.load(O+n+'_f.npy'),process=False)
A=load('/tmp/w/t/3D/Objects/object_1.model')[1]
def slA(x):
    v=A.vertices.copy(); v[:,2]*=-1; v[:,2]+=2.27-v[:,2].min(); v[:,0]+=x; v[:,1]+=-0.65
    return trimesh.Trimesh(v,A.faces[:,::-1],process=False)
def mv(m,d): m=m.copy(); m.apply_translation(d); return m
GAP=20
rails=[(mv(T('railA'),[0,GAP,0]),'n'),(T('railB'),'n'),(mv(T('railC'),[0,-GAP,0]),'n')]
sl=[(mv(slA(-6.3),[0,GAP,0]),'w'),(mv(slA(7.7),[0,GAP,0]),'w'),
    (mv(T('sliderB_light'),[-6.3,0,0]),'w'),(mv(T('sliderB_firm'),[7.7,0,0]),'w'),
    (mv(T('sliderC_light'),[-6.3,-GAP,0.141]),'w'),(mv(T('sliderC_firm'),[7.7,-GAP,0.141]),'w')]
COL={'n':np.array([34,46,64])/255,'w':np.array([248,248,244])/255,'o':np.array([232,100,44])/255}
def render(items,cdir,px,out,pad=2):
    c=np.array(cdir,float); c/=np.linalg.norm(c); f=-c
    right=np.cross(f,[0,0,1]); right/=np.linalg.norm(right); up=np.cross(right,f)
    R=np.vstack([right,up,-f])
    ms=[(trimesh.Trimesh(m.vertices@R.T,m.faces,process=False),COL[k]) for m,k in items]
    allv=np.vstack([m.vertices for m,_ in ms])
    us=np.arange(allv[:,0].min()-pad,allv[:,0].max()+pad,px); ws=np.arange(allv[:,1].min()-pad,allv[:,1].max()+pad,px)
    U,W=np.meshgrid(us,ws[::-1]); N=U.size
    o=np.c_[U.ravel(),W.ravel(),np.full(N,allv[:,2].max()+50)]; d=np.array([0,0,-1.0])
    best=np.full(N,np.inf); col=np.ones((N,3)); 
    L1=R@np.array([-0.4,-0.6,0.9]); L1/=np.linalg.norm(L1); L2=R@np.array([0.6,0.2,0.4]); L2/=np.linalg.norm(L2)
    for m,base in ms:
        for s in range(0,N,60000):
            oo=o[s:s+60000]
            loc,ir,it=m.ray.intersects_location(oo,np.tile(d,(len(oo),1)),multiple_hits=False)
            if len(ir)==0: continue
            dist=oo[ir,2]-loc[:,2]; idx=s+ir; k=dist<best[idx]; idx=idx[k]; it=it[k]; best[idx]=dist[k]
            n=m.face_normals[it]; n=np.where((n@d)[:,None]>0,-n,n)
            sh=0.35+0.55*np.clip(n@L1,0,1)+0.2*np.clip(n@L2,0,1)
            col[idx]=np.clip(base[None,:]*sh[:,None]+0.03,0,1)
    Image.fromarray((col.reshape(U.shape+(3,))*255).astype(np.uint8)).save(out); print(out,U.shape)
if __name__=='__main__':
    which=sys.argv[1]
    if which=='hero': render(rails+sl,[-0.55,-0.9,1.1],0.06,'/tmp/w/hero.png')
    if which=='hero2': render(rails+sl,[0.75,-0.8,1.0],0.055,'/tmp/w/hero2.png')
    if which=='top': render(rails+sl,[0,0,1],0.05,'/tmp/w/topview.png')
    if which=='loose':
        it=[]
        for i,n in enumerate(['sliderB_light','sliderC_light']):
            m=T(n); it.append((mv(m,[i*14,0,0]),'w'))
            m2=m.copy(); m2.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0])); m2.apply_translation([i*14,-10,0]); it.append((m2,'w'))
        a=slA(28); it.append((a,'w')); a2=a.copy(); a2.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0],[28,0,4])); a2.apply_translation([0,-10,0]); it.append((a2,'w'))
        render(it,[-0.5,-0.8,1.0],0.025,'/tmp/w/loose.png')
