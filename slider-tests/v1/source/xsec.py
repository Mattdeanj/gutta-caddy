import sys; sys.path.insert(0,'/tmp/s'); sys.argv=['x','none']
exec(open('/tmp/s/render.py').read().split('if __name__')[0])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as P
NAVY='#222e40'; WH='#e9e6dc'; OR='#e8642c'
cases=[('A  current snap-on (click on the rail sides)',T('railA'),slA(0.7),2.5+0.7,-0.65,'slot 8.6 mm'),
       ('B  housed in the body (captive dovetail, click on channel floor)',T('railB'),mv(T('sliderB_light'),[0.7,0,0]),0.7+3.5,0,'opening 4.6 mm, hidden channel 6.6 mm'),
       ('C  snap-on, click on TOP of the rail',T('railC'),mv(T('sliderC_light'),[0.7,0,0.141]),0.7+3.5,0,'slot 6.6 mm')]
fig,axs=plt.subplots(1,3,figsize=(18,4.6))
def fill(ax,m,x,c,ec):
    m=trimesh.Trimesh(m.vertices,m.faces); s=m.section(plane_origin=[x+0.013,0,0],plane_normal=[1,0,0])
    if s is None: return
    from shapely.geometry import Polygon as SP
    res=None
    for e in s.discrete:
        g=SP(e[:,1:3]).buffer(0)
        res=g if res is None else res.symmetric_difference(g)
    for g in getattr(res,'geoms',[res]):
        ax.add_patch(P(np.array(g.exterior.coords),fc=c,ec=ec,lw=.6))
        for h in g.interiors: ax.add_patch(P(np.array(h.coords),fc='white',ec=ec,lw=.6))
for ax,(t,r,s,x,yc,lab) in zip(axs,cases):
    fill(ax,r,x,NAVY,'#0b1220'); fill(ax,s,x,WH,'#777')
    ax.set_xlim(yc-6.5,yc+6.5); ax.set_ylim(0.8,7.8); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(t,fontsize=11,loc='left')
    ax.text(yc,7.35,lab,ha='center',fontsize=10.5,color='#333')
fig.text(0.5,0.12,'Cross-sections through each slider at its click point, sliders seated at a click. Navy = body, cream = slider. Same face height and floor depth window for all three.',ha='center',fontsize=10,color='#444')
plt.savefig('/tmp/w/xsec.png',dpi=110,bbox_inches='tight')
