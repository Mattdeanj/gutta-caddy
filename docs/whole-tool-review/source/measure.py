import sys, numpy as np, trimesh
M=sys.argv[1]
ld=lambda n: trimesh.Trimesh(np.load(f'{M}/{n}_v.npy'),np.load(f'{M}/{n}_f.npy'),process=False)
nb,nw,no=ld('navy'),ld('white'),ld('orange')
for n,m in [('navy',nb),('white',nw),('orange',no)]:
    print(n,'bounds',m.bounds.round(2).tolist(),'vol cm3',round(m.volume/1000,2),'watertight',m.is_watertight)
tot=(nb.volume+nw.volume+no.volume)/1000
print('solid vol',round(tot,2),'cm3; bbox vol',round(124.9*52.4*11.7/1000,1))
# heightmap
r=0.1; xs=np.arange(-63,63,r); ys=np.arange(-27,27,r); X,Y=np.meshgrid(xs,ys)
both=trimesh.util.concatenate([nb,nw,no])
for z0,d,nm in [(20,-1,'max'),(-20,1,'man')]:
    o=np.c_[X.ravel(),Y.ravel(),np.full(X.size,z0)]
    H=np.full(X.size,np.nan)
    loc,ir,it=both.ray.intersects_location(o,np.tile([0,0,d],(X.size,1)),multiple_hits=False); H[ir]=loc[:,2]*(-d)
    H=H.reshape(X.shape); np.save(f'/tmp/gc/work/H_{nm}.npy',H)
    inside=~np.isnan(H)
    print(nm,'top z',np.nanmax(H).round(2),'fraction of footprint at top face (>5.8):',round((H[inside]>5.8).mean(),3),
          'depth percentiles',np.nanpercentile(H,[0,1,5,25,50]).round(2))
