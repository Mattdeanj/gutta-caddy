import sys; sys.path.insert(0,'/tmp/gc/Gutta-Caddy-handoff/source'); sys.path.insert(0,'/tmp/s')
import numpy as np, trimesh
from load import load
from fe2d import *
from build_lib import to_mf, from_mf, box
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def prep(sl,yw,zc):
    """keep walls (|y|>yw) full height and plate (z_print<zc) -> drops teeth/hooks that would fuse to the plate in plan view"""
    M=to_mf(sl); keep=(M^box(-9,9,yw,9,-9,9))+(M^box(-9,9,-9,-yw,-9,9))+(M^box(-9,9,-yw,yw,-9,zc))
    return from_mf(keep)
def run(sl,name,tooth_x,yw,zc,E=2600,flex=0.45,snap=0.55,hookx=(1.5,4.7)):
    h=0.1
    m=prep(sl,yw,zc); th,xs,ys=thickness_map(m,h)
    XN,YN=np.meshgrid(np.r_[xs-h/2,xs[-1]+h/2],np.r_[ys-h/2,ys[-1]+h/2])
    yin=ys[np.argmin(np.abs(ys-yw))]-h/2
    tip=(np.abs(XN-tooth_x)<0.3)&(np.abs(YN-yin)<0.06)
    px=[tooth_x-3.5-1.75,tooth_x-3.5+1.75,tooth_x-3.5+5.25]
    sup=(np.abs(YN+yin)<0.06)&np.any([np.abs(XN-p)<0.25 for p in px],0)
    xf=(np.abs(YN+yin)<0.06)&(np.abs(XN-px[0])<0.06)
    u,em,R=solve(th,h,E,[(sup,[1]),(xf,[0])],presc=[(tip,1,1.0)])
    k=R[...,1][tip].sum(); s=np.percentile(em[th>0],99.5)*100
    print('%s click: k=%.1f N/mm -> at %.2f mm flex: normal force %.1f N, peak strain %.2f%%'%(name,k,flex,k*flex,s*flex))
    # snap-on: both hooks pushed apart (antisymmetric diagonal): +y hook region moved +1, -y hook region held
    h1=(XN>hookx[0])&(XN<hookx[1])&(np.abs(YN-yin)<0.06); h2=(XN<-hookx[0])&(XN>-hookx[1])&(np.abs(YN+yin)<0.06)
    c1=(np.abs(XN-(hookx[0]+hookx[1])/2)<0.15)&(np.abs(YN-yin)<0.06); c2=(np.abs(XN+(hookx[0]+hookx[1])/2)<0.15)&(np.abs(YN+yin)<0.06)
    u2,em2,R2=solve(th,h,E,[(c2,[0,1])],presc=[(c1,1,1.0)])
    k2=R2[...,1][c1].sum(); s2=np.percentile(em2[th>0],99.5)*100
    print('   snap: opening stiffness %.1f N/mm -> %.2f mm total opening: %.1f N per hook, strain %.2f%%'%(k2,2*snap,k2*2*snap,s2*2*snap))
    fig,ax=plt.subplots(1,2,figsize=(14,5)); ax[0].imshow(th,origin='lower',extent=[xs[0],xs[-1],ys[0],ys[-1]]); ax[0].set_title(name+' thickness')
    im=ax[1].imshow(em*100,origin='lower',extent=[xs[0],xs[-1],ys[0],ys[-1]],vmax=s); plt.colorbar(im); ax[1].set_title('strain % per mm tooth deflection')
    plt.savefig('/tmp/an/fe_%s.png'%name,dpi=70,bbox_inches='tight')
    return k,s
if __name__=='__main__':
    A=load('/tmp/w/t/3D/Objects/object_1.model')[1]
    run(A,'V7',3.5,2.15,-0.72)
    O=load('/tmp/w/orig/3D/Objects/object_1.model')
    for k,m in O.items(): print(k,np.round(m.bounds,3).tolist(),len(m.faces))
    o=O[1]; print('orig unique y',np.unique(np.round(np.abs(o.vertices[:,1]),2)))
    run(o,'orig',4.0,2.75,-0.72,flex=0.45/0.88,snap=0.55,hookx=(1.7,5.3))
