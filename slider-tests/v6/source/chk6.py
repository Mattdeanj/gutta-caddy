import sys,re,numpy as np,trimesh,itertools
import xml.etree.ElementTree as ET
from shapely.geometry import Polygon as SP
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as P
from matplotlib import font_manager as fm
import glob
for f in glob.glob('/usr/share/fonts/**/Inter*.otf',recursive=True): fm.fontManager.addfont(f)
D=sys.argv[1]; N='{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}'; PN='{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}'
ms={}
for o in ET.parse(D+'/3D/Objects/object_1.model').getroot().iter(N+'object'):
    v=np.array([[float(x.get(a)) for a in 'xyz'] for x in o.iter(N+'vertex')]); f=np.array([[int(x.get(a)) for a in ('v1','v2','v3')] for x in o.iter(N+'triangle')])
    ms[int(o.get('id'))]=trimesh.Trimesh(v,f,process=False)
r=ET.parse(D+'/3D/3dmodel.model').getroot(); wrap={}
for o in r.iter(N+'object'): wrap[int(o.get('id'))]=int(o.find(N+'components').find(N+'component').get('objectid'))
cfg=ET.parse(D+'/Metadata/model_settings.config').getroot(); nm={int(o.get('id')):o.find("metadata[@key='name']").get('value') for o in cfg.iter('object')}
insts=[(int(i.find("metadata[@key='object_id']").get('value'))) for i in cfg.iter('model_instance')]
items=[]
for it in r.iter(N+'item'):
    t=[float(x) for x in it.get('transform').split()]; items.append((int(it.get('objectid')),t[9:]))
print('items',len(items),'instances in config',len(insts),'match',sorted(insts)==sorted(i for i,_ in items))
fig,ax=plt.subplots(figsize=(13,11.5)); fig.patch.set_facecolor('white'); boxes=[]
for wid,(x,y,z) in items:
    m=ms[wrap[wid]]; b=m.bounds
    assert m.is_volume, nm[wid]
    assert abs(b[0,2]+z)<1e-3,(nm[wid],b[0,2]+z)
    boxes.append((nm[wid],b[0,:2]+[x,y],b[1,:2]+[x,y]))
    s=m.section(plane_origin=[0,0,b[0,2]+0.1],plane_normal=[0,0,1]); g=SP()
    for e in s.discrete: g=g.symmetric_difference(SP(e[:,:2]).buffer(0))
    fd='FACE-DOWN' in nm[wid]; short='short' in nm[wid]
    for q in getattr(g,'geoms',[g]):
        ax.add_patch(P(np.array(q.exterior.coords)+[x,y],fc='#e8642c' if (fd or short) else '#222e40',ec='none'))
        for h in q.interiors: ax.add_patch(P(np.array(h.coords)+[x,y],fc='white',ec='none'))
for (n1,a0,a1),(n2,b0,b1) in itertools.combinations(boxes,2):
    g=np.maximum(np.maximum(a0-b1,b0-a1),0)
    assert np.hypot(*g)>3,(n1,n2)
lo=np.min([b[1] for b in boxes],0); hi=np.max([b[2] for b in boxes],0); print('extent',lo,hi,'all solids ok, spacing >3 mm')
for y,t in ((176.5,'A: rail, 2 current sliders, 2 A+ sliders (dot)'),(138.5,'B: rail, 2 standard, 2 firm (dot)'),(103.5,'C: rail, then standard v5 arrow, standard SHORT arrow, firm v5 arrow, firm SHORT arrow'),(70.5,'NEW: C rail printed face-down on supports (only part with supports)')):
    ax.text(69,y,t,fontsize=12.5,weight='bold',color='#1c2636')
ax.text(128,60,'Orange = new in v6. Short-arrow sliders carry a small\nside dot so they can be told apart off the plate.\nShapes are each part\'s first layer on the bed.',fontsize=11.5,color='#444',va='center')
ax.set_xlim(62,196); ax.set_ylim(46,183); ax.set_aspect('equal'); ax.set_xticks([]); ax.set_yticks([])
for s_ in ax.spines.values(): s_.set_color('#ccc')
ax.set_title('Gutta Caddy slider test plate v6  (first-layer view, not yet printed or sliced)',fontsize=16,weight='bold',color='#1c2636',loc='left',pad=12)
fig.savefig(sys.argv[2],dpi=95,bbox_inches='tight'); print('ok')
