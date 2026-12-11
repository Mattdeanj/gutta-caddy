import sys, numpy as np, trimesh
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
M=sys.argv[1]
nb=trimesh.Trimesh(np.load(f'{M}/navy_v.npy'),np.load(f'{M}/navy_f.npy'),process=False)
fig,axs=plt.subplots(3,2,figsize=(22,13))
for ax,(org,nrm,t) in zip(axs.ravel(),[([0,0,0],[1,0,0],'x=0'),([0,5.5,0],[0,1,0],'y=5.5 well'),([0,16.7,0],[0,1,0],'y=16.7 rail'),([1.2,0,0],[1,0,0],'x=1.2'),([-45,0,0],[1,0,0],'x=-45'),([0,0,1.5],[0,0,1],'z=1.5 plan')]):
    seg=trimesh.intersections.mesh_plane(nb,nrm,org)
    for e in seg:
        if nrm[0]: ax.plot(e[:,1],e[:,2],'navy',lw=.8)
        elif nrm[1]: ax.plot(e[:,0],e[:,2],'navy',lw=.8)
        else: ax.plot(e[:,0],e[:,1],'navy',lw=.8)
    ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_title(t)
plt.savefig('/tmp/gc/work/sec.png',dpi=60,bbox_inches='tight')
n=nb.face_normals; a=nb.area_faces; c=nb.triangles_center
for nm,sg in [('max-up',1),('man-up',-1)]:
    down=(n[:,2]*sg<-0.75)&(c[:,2]*sg>-5.8)
    print(nm,'steep overhang area mm2',round(a[down].sum(),1))
H=np.load('/tmp/gc/work/H_max.npy'); r=0.1
ins=~np.isnan(H)
# well volume: region |y| 2..9, |x|<30
xs=np.arange(-63,63,r); ys=np.arange(-27,27,r); X,Y=np.meshgrid(xs,ys)
w=(X>1)&(X<31)&(Y>2)&(Y<9.5)&ins
print('one well vol mL',round(((5.87-H[w]).sum()*r*r)/1000,3))
rn=(X>32)&(Y>-4)&(Y<4)&ins
print('one rinse vol mL',round(((5.87-H[rn]).sum()*r*r)/1000,3))
print('thinnest web: min H both faces', np.nanmin(H))
