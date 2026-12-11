import numpy as np, trimesh, sys, time
from PIL import Image
nb=trimesh.Trimesh(np.load('navy_v.npy'),np.load('navy_f.npy'),process=False)
nw=trimesh.Trimesh(np.load('white_v.npy'),np.load('white_f.npy'),process=False)
sv=np.load('slider7_v.npy'); sf=np.load('slider7_f.npy')
sl=[]
for x,yc in [(-36.0,16.5),(-47.0,-17.7),(22.0,16.5),(33.0,-17.7)]:
    v=sv.copy(); v[:,2]*=-1; v[:,2]+=1.17-v[:,2].min(); v[:,0]+=x; v[:,1]+=yc
    sl.append(trimesh.Trimesh(v,sf[:,::-1],process=False))
sm=trimesh.util.concatenate(sl)
no=trimesh.Trimesh(np.load('orange_v.npy'),np.load('orange_f.npy'),process=False)
meshes=[(nb,np.array([34,46,64])/255),(nw,np.array([245,245,240])/255),(no,np.array([232,100,44])/255),(sm,np.array([250,250,246])/255)]
c=np.array(eval(sys.argv[1])); c=c/np.linalg.norm(c); f=-c
right=np.cross(f,[0,0,1]) if abs(f[2])<0.99 else np.array([1.0,0,0]); right=right/np.linalg.norm(right); up=np.cross(right,f)
R=np.vstack([right,up,-f])                     # rotate the scene so the view looks straight down -z
meshes=[(trimesh.Trimesh(m.vertices@R.T,m.faces,process=False),b) for m,b in meshes]
f0=f.copy(); f=np.array([0,0,-1.0]); right=np.array([1.0,0,0]); up=np.array([0,1.0,0])
px=float(sys.argv[2]); out=sys.argv[3]
corners=np.array([[x,y,z] for x in(-63,63) for y in(-28,28) for z in(-6,6)])@R.T
u=corners@right; w=corners@up
ulim=eval(sys.argv[4]) if len(sys.argv)>4 else None
us=np.arange(u.min()-2,u.max()+2,px) if ulim is None else np.arange(ulim[0],ulim[1],px); ws=np.arange(w.min()-2,w.max()+2,px) if len(sys.argv)<6 else np.arange(*eval(sys.argv[5]),px)
U,Wg=np.meshgrid(us,ws[::-1]); N=U.size
origins=(U.ravel()[:,None]*right+Wg.ravel()[:,None]*up)-f*200
best=np.full(N,np.inf); col=np.zeros((N,3)); alpha=np.zeros(N)
L1=R@np.array([-0.4,-0.6,0.9]); L1/=np.linalg.norm(L1); L2=R@np.array([0.6,0.2,0.4]); L2/=np.linalg.norm(L2)
t0=time.time()
for mesh,base in meshes:
    for s in range(0,N,40000):
        o=origins[s:s+40000]; d=np.tile(f,(len(o),1))
        loc,ir,it=mesh.ray.intersects_location(o,d,multiple_hits=False)
        if len(ir)==0: continue
        dist=(loc-o[ir])@f; idx=s+ir; m=dist<best[idx]; idx=idx[m]; it=it[m]
        best[idx]=dist[m]
        n=mesh.face_normals[it]; n=np.where((n@f)[:,None]>0,-n,n)
        sh=0.38+0.55*np.clip(n@L1,0,1)+0.18*np.clip(n@L2,0,1)
        orig=loc[m]@R; hz=orig[:,2]; up_ = (n@R)[:,2]
        depth=np.where(hz>0, 5.87-hz, hz+5.87)              # distance below the nearest face
        ao=1-0.42*np.clip(depth/2.2,0,1)*(np.abs(up_)>0.3)
        col[idx]=np.clip(base[None,:]*(sh*ao)[:,None],0,1); alpha[idx]=1
    print('mesh done', round(time.time()-t0,1), flush=True)
img=np.dstack([col.reshape(U.shape+(3,)),alpha.reshape(U.shape)])
Image.fromarray((img*255).astype(np.uint8),'RGBA').save(out)
print('saved',out,img.shape)
