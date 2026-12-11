import sys; sys.path.insert(0,'/tmp/gc/Gutta-Caddy-handoff/source'); sys.path.insert(0,'/tmp/s')
import numpy as np, trimesh
from build_lib import to_mf, from_mf, box
from shapely.geometry import Polygon as SP, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as P
O='/tmp/w/out2/'
T=lambda n: trimesh.Trimesh(np.load(O+n+'_v.npy'),np.load(O+n+'_f.npy'),process=False)
def sec(m,o,n,i,j):
    s=m.section(plane_origin=o,plane_normal=n)
    if s is None: return SP()
    res=None
    for e in s.discrete:
        g=SP(np.c_[e[:,i],e[:,j]]).buffer(0); res=g if res is None else res.symmetric_difference(g)
    return res
a=T('sliderA_plus'); print('A+ pieces',len(a.split(only_watertight=False)), [round(p.volume,3) for p in a.split(only_watertight=False)])
X18=-13.3
out={}
for v,zl in (('B',3.8),('C',4.85)):
    R=T('rail'+v); S=T('slider%s_std'%v)
    rail=sec(R,[0,0.013,0],[0,1,0],0,2); sl=sec(S,[0,0.013,0],[0,1,0],0,2)
    # peg+tongue = the part of the slider section inside the pocket region
    peg=sl.intersection(SP([(-4.3,zl-1),(-2.7,zl-1),(-2.7,9),(-4.3,9)]))
    body=sl.difference(SP([(-4.64,-9),(4.89,-9),(4.89,9),(-4.64,9)]))
    # 3D body clearance at a seated position and at mid travel (everything except the tongue/peg)
    RM=to_mf(R); SM=to_mf(S); pocket=box(-4.64,4.95,-0.96,0.96,0,9)
    for xc,lab in ((X18,'at 18 (gate)'),(0.7,'at a middle tick'),(0.7+1.75,'between ticks'),(11.2,'at last tick')):
        I=(RM^(SM-pocket).translate([xc,0,0])); print(v,lab,'rigid-part overlap mm3: %.4f'%I.volume())
    print(v,'slider end at last tick', 11.2+6.1,'closed end 17.4 ; open-side end at 18:',X18-5.4,'block end -18.88')
    # required peg lift vs slider x (index position)
    xs=np.arange(-22,12,0.02); lift=[]
    for x in xs:
        lo,hi=0,3
        if not rail.intersects(affinity.translate(peg,x,0)): lift.append(0); continue
        for _ in range(14):
            mid=(lo+hi)/2
            if rail.intersection(affinity.translate(peg,x,mid)).area>1e-6: lo=mid
            else: hi=mid
        lift.append(hi)
    lift=np.array(lift); out[v]=(xs,lift,rail,sl)
    seats=[xs[i] for i in range(1,len(xs)-1) if lift[i]<=lift[i-1] and lift[i]<lift[i+1] and lift[i]<0.3 and xs[i]>-15]
    print(v,'seat positions (index x):',np.round(seats,2),' ticks:',[round(0.7+3.5*k,2) for k in range(-4,4)])
    print(v,'lift when seated %.2f, on land %.2f, over gate bump %.2f'%(lift[np.argmin(np.abs(xs-0.7))],lift[np.argmin(np.abs(xs-2.45))],lift[(xs<-13.5)&(xs>-16)].max()))
    # push outward from 18: how far before blocked (lift jumps)
    i18=np.argmin(np.abs(xs-X18)); j=i18
    while j>0 and lift[j-1]-lift[j]<0.2: j-=1
    print(v,'outward travel from 18 before the stop wall: %.2f mm; lift step at wall %.2f'%(xs[i18]-xs[j],lift[j-1]-lift[j]))
fig,axs=plt.subplots(3,2,figsize=(22,13))
for c,v in enumerate('BC'):
    xs,lift,rail,sl=out[v]
    for r,(xc,t) in enumerate(((X18,'seated at 18 (against the gate)'),(0.7+1.75,'between clicks (peg drawn undeflected)'))):
        ax=axs[r,c]
        for g,fc in ((rail,'#222e40'),(affinity.translate(sl,xc,0),'#e9e6dc')):
            for q in getattr(g,'geoms',[g]):
                ax.add_patch(P(np.array(q.exterior.coords),fc=fc,ec='k',lw=.5,alpha=.9 if fc[1]=='2' else .8))
                for hh in q.interiors: ax.add_patch(P(np.array(hh.coords),fc='w',ec='k',lw=.5))
        ax.set_xlim(-19.5,-2 if r==0 else 10); ax.set_ylim(1.5,7.6); ax.set_aspect('equal'); ax.set_title('%s2 lengthwise section, %s'%(v,t)); ax.grid(True,lw=.2)
    axs[2,c].plot(xs,lift); axs[2,c].set_title(v+'2 peg lift needed vs slider index position'); axs[2,c].grid(True)
    for k in range(-4,4): axs[2,c].axvline(0.7+3.5*k,color='g',lw=.5)
plt.savefig('/tmp/an/v2_long.png',dpi=65,bbox_inches='tight')
fig,axs=plt.subplots(1,3,figsize=(20,6))
for ax,(v,x) in zip(axs,(('B',0.7-3.5-0.2),('C',0.7-3.5-0.2),('C',0.7+2.0))):
    R=T('rail'+v); S=T('slider%s_std'%v); S.apply_translation([0.7,0,0])
    for g,fc in ((sec(R,[x,0,0],[1,0,0],1,2),'#222e40'),(sec(S,[x,0,0],[1,0,0],1,2),'#e9e6dc')):
        for q in getattr(g,'geoms',[g]):
            ax.add_patch(P(np.array(q.exterior.coords),fc=fc,ec='k',lw=.5,alpha=.85))
            for hh in q.interiors: ax.add_patch(P(np.array(hh.coords),fc='w',ec='k',lw=.5))
    ax.set_xlim(-5,5); ax.set_ylim(1.5,7.5); ax.set_aspect('equal'); ax.grid(True,lw=.2); ax.set_title('%s2 cross-section at x=%.2f'%(v,x)); ax.set_xticks(np.arange(-5,5.1,0.5))
plt.savefig('/tmp/an/v2_cross.png',dpi=65,bbox_inches='tight')
