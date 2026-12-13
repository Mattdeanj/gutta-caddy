import sys; sys.path.insert(0,'/tmp/s'); sys.path.insert(0,'/home/user/gutta-caddy/source')
import numpy as np, trimesh
import variants2 as V, variants5 as V5
from build_lib import from_mf
from shapely.geometry import Polygon as SP
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as P
from matplotlib import font_manager as fm
import glob
for f in glob.glob('/usr/share/fonts/**/Inter*.otf',recursive=True)+glob.glob('/usr/share/fonts/**/Inter*.ttf',recursive=True): fm.fontManager.addfont(f)
NAVY='#222e40'; WH='#f3f2ec'; OR='#e8642c'
def build(yb):
    V5.YB=yb; return from_mf(V5.sliderC4(0.84).simplify(0.002))
def sec(m,o,n,i,j):
    s=m.section(plane_origin=o,plane_normal=n); res=SP()
    for e in s.discrete: res=res.symmetric_difference(SP(np.c_[e[:,i],e[:,j]]).buffer(0))
    return res
R=trimesh.Trimesh(np.load('/tmp/w/out2/railC_v.npy'),np.load('/tmp/w/out2/railC_f.npy'),process=False)
fig,axs=plt.subplots(2,2,figsize=(13,10),gridspec_kw={'height_ratios':[1,1.15]}); fig.patch.set_facecolor('white')
fig.text(0.04,0.955,'C slider arrowhead: current (v5) and a 0.2 mm shorter option',fontsize=19,weight='bold',color='#1c2636')
fig.text(0.04,0.92,'Proposal preview only. Nothing has been changed in the print file.',fontsize=12,color='#444')
for c,(yb,t) in enumerate(((2.0,'Current v5: arrow 0.85 mm long'),(2.2,'Option: arrow 0.65 mm long'))):
    S=build(yb); print(yb,S.is_volume,len(S.split(only_watertight=False)))
    ax=axs[0,c]; ax.set_facecolor(NAVY); g=sec(S,[0,0,6.0],[0,0,1],0,1)
    for q in getattr(g,'geoms',[g]):
        ax.add_patch(P(np.array(q.exterior.coords),fc=WH,ec='#777',lw=.6))
        for h in q.interiors: ax.add_patch(P(np.array(h.coords),fc=NAVY,ec='#777',lw=.6))
    ax.add_patch(P([(-4.15,-0.95),(4.95,-0.95),(4.95,0.95),(-4.15,0.95)],fc=WH,ec='#777',lw=.6))
    ax.set_xlim(-6.6,7.3); ax.set_ylim(-3.6,3.6); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(t+'  (seen from above)',fontsize=13,loc='left',weight='bold',color=OR)
    ax=axs[1,c]; g=sec(S,[0.01,0,0],[1,0,0],1,2); r=sec(R,[0.71,0,0],[1,0,0],1,2)
    for gg,fc in ((r,NAVY),(g,WH)):
        for q in getattr(gg,'geoms',[gg]): ax.add_patch(P(np.array(q.exterior.coords),fc=fc,ec='#555',lw=.7))
    side=[q for q in g.geoms if q.bounds[0]>1][0]
    neck=yb-1.45; web=yb-1.75
    ax.annotate('',xy=((1.45+yb)/2,5.9),xytext=(3.3,6.6),arrowprops=dict(arrowstyle='-',color=OR,lw=2))
    ax.set_title('Cut through the slider at the arrow',fontsize=13,loc='left',weight='bold',color=OR)
    ax.set_xlabel('Strip left beside the arrow (orange pointer):\n%.2f mm wide on top, %.2f mm web below.\nPlastic left each side: %.1f mm². Uncut slider: 5.4 mm².'%(neck,web,side.area),fontsize=11.5,color='#1c2636',loc='left',labelpad=8)
    ax.set_xlim(-5.2,5.2); ax.set_ylim(1.9,7.2); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_color('#bbb')
plt.subplots_adjust(left=0.04,right=0.97,top=0.87,bottom=0.08,hspace=0.16,wspace=0.06)
fig.savefig('/mnt/project-files/pre-print-check/Gutta-Caddy-C-arrow-length-options.png',dpi=110); print('ok')
