import sys, numpy as np, trimesh
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
M=sys.argv[1]
ld=lambda n: trimesh.Trimesh(np.load(f'{M}/{n}_v.npy'),np.load(f'{M}/{n}_f.npy'),process=False)
nb,nw,no=ld('navy'),ld('white'),ld('orange')
# white on top face map
r=0.05; xs=np.arange(-63,63,r); ys=np.arange(-27,27,r); X,Y=np.meshgrid(xs,ys)
o=np.c_[X.ravel(),Y.ravel(),np.full(X.size,20.)]
W=np.zeros(X.size,bool)
loc,ir,it=nw.ray.intersects_location(o,np.tile([0,0,-1.],(X.size,1)),multiple_hits=False); W[ir[loc[:,2]>5.8]]=True
W=W.reshape(X.shape); np.save('/tmp/gc/work/W_max.npy',W)
o[:,2]=-20
W2=np.zeros(X.size,bool)
loc,ir,it=nw.ray.intersects_location(o,np.tile([0,0,1.],(X.size,1)),multiple_hits=False); W2[ir[loc[:,2]<-5.8]]=True
np.save('/tmp/gc/work/W_man.npy',W2.reshape(X.shape))
from scipy import ndimage
lab,n=ndimage.label(W); print('white blobs',n)
sl=ndimage.find_objects(lab)
rows=[]
for i,s in enumerate(sl):
    y0,y1=ys[s[0].start],ys[s[0].stop-1]+r; x0,x1=xs[s[1].start],xs[s[1].stop-1]+r
    rows.append((round(y0,2),round(y1,2),round(x0,2),round(x1,2)))
rows.sort()
import collections
g=collections.defaultdict(list)
for y0,y1,x0,x1 in rows: g[(round(y0),round(y1))].append((x0,x1,round(y1-y0,2),round(x1-x0,2)))
for k,v in sorted(g.items()): print(k,len(v),sorted(v)[:6])
# sections
fig,axs=plt.subplots(2,2,figsize=(22,9))
for ax,(org,nrm,t) in zip(axs.ravel(),[([0,0,0],[1,0,0],'x=0'),([0,5.5,0],[0,1,0],'y=5.5 well'),([0,16.7,0],[0,1,0],'y=16.7 rail'),([1.2,0,0],[1,0,0],'x=1.2')]):
    s=nb.section(plane_origin=org,plane_normal=nrm)
    for e in s.discrete:
        a=e[:,1] if nrm[0] else e[:,0]; ax.plot(a,e[:,2],'navy',lw=.8)
    ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_title(t)
plt.savefig('/tmp/gc/work/sec.png',dpi=60,bbox_inches='tight')
# overhang area facing down below 45deg for max-up print (excluding bottom face)
n=nb.face_normals; a=nb.area_faces; c=nb.triangles_center
for nm,sg in [('max-up',1),('man-up',-1)]:
    down=(n[:,2]*sg<-0.75)&(c[:,2]*sg>-5.8)
    print(nm,'steep overhang area mm2',round(a[down].sum(),1))
