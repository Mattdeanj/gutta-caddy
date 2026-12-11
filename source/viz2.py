import numpy as np, trimesh
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
nb=trimesh.Trimesh(np.load('navy_v.npy'),np.load('navy_f.npy'),process=False)
nw=trimesh.Trimesh(np.load('white_v.npy'),np.load('white_f.npy'),process=False)
r=0.15; xs=np.arange(-64,64,r); ys=np.arange(-27,27,r); X,Y=np.meshgrid(xs,ys)
fig,axs=plt.subplots(2,1,figsize=(16,15))
for ax,(z0,d,nm) in zip(axs,[(20,-1,'MAXILLARY face (top)'),(-20,1,'MANDIBULAR face (bottom, viewed in reading orientation)')]):
    o=np.c_[X.ravel(),Y.ravel(),np.full(X.size,z0)]
    H=np.full(X.size,np.nan); Wm=np.zeros(X.size,bool)
    loc,ir,it=nb.ray.intersects_location(o,np.tile([0,0,d],(X.size,1)),multiple_hits=False); H[ir]=abs(loc[:,2])
    loc,ir,it=nw.ray.intersects_location(o,np.tile([0,0,d],(X.size,1)),multiple_hits=False); Wm[ir[abs(loc[:,2])>5.8]]=True
    H=H.reshape(X.shape); Wm=Wm.reshape(X.shape)
    if d>0: H=H[::-1,:]; Wm=Wm[::-1,:]
    img=plt.cm.Blues_r(np.clip((H-0)/5.9,0,1)); img[Wm]=[1,1,1,1]
    ax.imshow(img,origin='lower',extent=[-64,64,-27,27]); ax.set_title(nm); ax.grid(alpha=.2)
plt.tight_layout(); plt.savefig('new_faces.png',dpi=65)
fig,axs=plt.subplots(1,2,figsize=(20,5))
for ax,x in zip(axs,[-40,-3.5]):
    for e in nb.section(plane_origin=[x,0,0],plane_normal=[1,0,0]).discrete: ax.plot(e[:,1],e[:,2],'navy',lw=.8)
    ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_title(f'section x={x}')
plt.savefig('new_sec.png',dpi=60,bbox_inches='tight')
fig,ax=plt.subplots(figsize=(20,4))
for e in nb.section(plane_origin=[0,6,0],plane_normal=[0,1,0]).discrete: ax.plot(e[:,0],e[:,2],'navy',lw=.8)
ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_title('section y=6 (well profile)'); plt.savefig('new_secy.png',dpi=60,bbox_inches='tight')
