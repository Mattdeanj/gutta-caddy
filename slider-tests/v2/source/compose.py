import sys; sys.path.insert(0,'/tmp/gc/Gutta-Caddy-handoff/source'); sys.path.insert(0,'/tmp/s')
import numpy as np, trimesh
from PIL import Image
from shapely.geometry import Polygon as SP
from shapely import affinity
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as P
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/opentype/inter/Inter-Bold.otf'); 
NAVY='#222e40'; CR='#e9e6dc'; OR='#e8642c'; INK='#1c2636'
O='/tmp/w/out2/'
T=lambda n: trimesh.Trimesh(np.load(O+n+'_v.npy'),np.load(O+n+'_f.npy'),process=False)
def sec(m,o,n,i,j):
    s=m.section(plane_origin=o,plane_normal=n); res=None
    if s is None: return SP()
    for e in s.discrete:
        g=SP(np.c_[e[:,i],e[:,j]]).buffer(0); res=g if res is None else res.symmetric_difference(g)
    return res
def draw(ax,g,fc,ec):
    for q in getattr(g,'geoms',[g]):
        if q.is_empty: continue
        ax.add_patch(P(np.array(q.exterior.coords),fc=fc,ec=ec,lw=.6))
        for h in q.interiors: ax.add_patch(P(np.array(h.coords),fc='white',ec=ec,lw=.6))
def test_preview(out):
    fig=plt.figure(figsize=(17,15.5)); fig.patch.set_facecolor('white')
    fig.text(0.03,0.965,'Gutta Caddy slider test A-B-C, revision 2  (preview, not yet printed)',fontsize=22,weight='bold',color=INK)
    ax=fig.add_axes([0.02,0.47,0.6,0.48]); ax.imshow(Image.open('/tmp/w/end2.png')); ax.axis('off')
    for x,y,t in ((0.05,0.90,'A  snap-on (rail unchanged)'),(0.27,0.50,'B2  housed, slides in from the open end'),(0.34,0.925,'C2  open rail, slides on from the end')):
        fig.text(x,y,t,fontsize=14,weight='bold',color=OR)
    ax=fig.add_axes([0.63,0.68,0.35,0.235]); ax.imshow(Image.open('/tmp/w/loose2.png')); ax.axis('off')
    fig.text(0.64,0.925,'Undersides: B2 slider (left), C2 slider (right)',fontsize=12.5,weight='bold',color='#333')
    fig.text(0.64,0.475,'Plate contents\n'
        'A rail + 2 current V7 sliders + 2 "A+" sliders (dot)\n'
        'B2 rail + 2 standard + 2 firm sliders (dot = firm)\n'
        'C2 rail + 2 standard + 2 firm sliders (dot = firm)\n\n'
        'B2 and C2: the long tab in the top is the spring.\n'
        'Its tooth drops into a groove at every half millimetre.\n'
        'A stop wall at the open end keeps the slider on.\n'
        'To remove one, lift the tab end with an explorer\nand slide it out.',fontsize=12,color='#333',va='bottom',linespacing=1.45)
    # lengthwise sections
    for i,(v,zl) in enumerate((('B',3.8),('C',4.85))):
        R=T('rail'+v); S=T('slider%s_std'%v)
        ax=fig.add_axes([0.03+0.49*i,0.245,0.46,0.2])
        draw(ax,sec(R,[0,0.013,0],[0,1,0],0,2),NAVY,'#0b1220'); draw(ax,affinity.translate(sec(S,[0,0.013,0],[0,1,0],0,2),-13.3,0),CR,'#777')
        ax.set_xlim(-19.6,-3); ax.set_ylim(1.9,7.6); ax.set_aspect('equal'); ax.axis('off')
        ax.set_title('%s2 cut lengthwise, slider parked at 18 against the end stop'%v,fontsize=12,loc='left',color=INK)
        ax.annotate('stop wall',xy=(-17.25,zl-0.2),xytext=(-16.9,2.1),fontsize=10,arrowprops=dict(arrowstyle='-',color=OR),color=OR)
        ax.annotate('entry ramp',xy=(-18.4,zl-0.35),xytext=(-19.5,2.1),fontsize=10,arrowprops=dict(arrowstyle='-',color=OR),color=OR)
        ax.annotate('spring tab',xy=(-10,6.5 if v=='B' else 6.45),xytext=(-9.5,7.3),fontsize=10,arrowprops=dict(arrowstyle='-',color=OR),color=OR)
        ax.annotate('click grooves, one per 1/2 mm',xy=(-10.0,zl-0.3),xytext=(-11.5,2.1),fontsize=10,arrowprops=dict(arrowstyle='-',color=OR),color=OR)
    # cross sections
    from load import load
    A=load('/tmp/w/t/3D/Objects/object_1.model')[1]
    va=A.vertices.copy(); va[:,2]*=-1; va[:,2]+=2.27-va[:,2].min(); va[:,0]+=0.7; va[:,1]+=-0.65
    SA=trimesh.Trimesh(va,A.faces[:,::-1],process=False)
    def at(m,x): m=m.copy(); m.apply_translation([x,0,0]); return m
    cases=[('A  snap-on, click on the rail sides',T('railA'),SA,0.7+3.5,-0.65,'slot 8.6 mm'),
           ('B2  housed, click on the channel floor',T('railB'),at(T('sliderB_std'),0.7),0.7-3.5-0.2,0,'opening 4.6 mm, hidden channel 6.6 mm'),
           ('C2  open rail, click on top of the rail',T('railC'),at(T('sliderC_std'),0.7),0.7-3.5-0.2,0,'slot 6.6 mm')]
    for i,(t,r,s,x,yc,lab) in enumerate(cases):
        ax=fig.add_axes([0.03+0.325*i,0.035,0.30,0.17])
        draw(ax,sec(r,[x+0.013,0,0],[1,0,0],1,2),NAVY,'#0b1220'); draw(ax,sec(s,[x+0.013,0,0],[1,0,0],1,2),CR,'#777')
        ax.set_xlim(yc-6.5,yc+6.5); ax.set_ylim(0.8,7.9); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(t,fontsize=12,loc='left',color=INK)
        ax.text(yc,7.4,lab,ha='center',fontsize=10.5,color='#333')
    fig.text(0.03,0.012,'Cross-sections through each slider at its click tooth. Navy = body, cream = slider.',fontsize=10.5,color='#444')
    fig.savefig(out,dpi=100); print(out)
def tool_compare(out):
    rows=[('A','A  current snap-on (V13 as it is today)','124.9 × 52.4 mm',52.4,'baseline'),
          ('C','C2  open rail, slide-on','124.9 × 48.4 mm',48.4,'4.0 mm narrower (about 8% less width)'),
          ('B','B2  housed, slide-in','124.9 × 44.4 mm',44.4,'8.0 mm narrower (about 15% less width)')]
    fig=plt.figure(figsize=(20,18)); fig.patch.set_facecolor('white')
    fig.text(0.03,0.968,'Gutta Caddy with each slider type built in  (visual mock-up, not print files)',fontsize=24,weight='bold',color=INK)
    fig.text(0.03,0.945,'All three drawn at the same scale. Length 124.9 mm and thickness 11.7 mm stay the same. The slot saving comes off the width of the tool itself.',fontsize=13.5,color='#444')
    for i,(k,title,dim,w,note) in enumerate(rows):
        y0=0.64-0.31*i
        ax=fig.add_axes([0.02,y0,0.43,0.28]); ax.imshow(Image.open('/tmp/w/mock/hero_%s.png'%k)); ax.axis('off')
        ax=fig.add_axes([0.47,y0,0.51,0.28]); im=Image.open('/tmp/w/mock/top_%s.png'%k)
        ax.imshow(im,extent=[-62.45,62.45,-w/2,w/2]); ax.set_xlim(-66,78); ax.set_ylim(-33,33); ax.set_aspect('equal'); ax.axis('off')
        ax.plot([-62.45,62.45,62.45,-62.45,-62.45],[-26.2,-26.2,26.2,26.2,-26.2],ls=(0,(4,3)),color='#9aa3ad',lw=1)
        ax.annotate('',xy=(66,-w/2),xytext=(66,w/2),arrowprops=dict(arrowstyle='<->',color=OR,lw=1.6)); ax.text(68,0,'%.1f mm'%w,fontsize=15,weight='bold',color=OR,va='center')
        ax.annotate('',xy=(-62.45,-30.5),xytext=(62.45,-30.5),arrowprops=dict(arrowstyle='<->',color='#555',lw=1.2)); ax.text(0,-32.8,'124.9 mm',fontsize=11.5,color='#555',ha='center',va='center')
        fig.text(0.47,y0+0.285,title,fontsize=17,weight='bold',color=INK); fig.text(0.47,y0+0.268,dim+('' if k=='A' else '   '+note),fontsize=14,color=OR if k!='A' else '#444',weight='bold')
    fig.text(0.47,0.012,'Dashed outline = the current 52.4 mm wide tool.',fontsize=12,color='#555')
    fig.savefig(out,dpi=90); print(out)
if __name__=='__main__':
    if 'test' in sys.argv: test_preview('/tmp/w/Gutta-Caddy-Slider-Test-ABC-v2-preview.png')
    if 'tool' in sys.argv: tool_compare('/tmp/w/Gutta-Caddy-tool-with-each-slider.png')
