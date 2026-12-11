import sys, numpy as np, trimesh
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyBboxPatch, Polygon
from scipy import ndimage
M=sys.argv[1]; OUT=sys.argv[2]
H=np.load('/tmp/gc/work/H_max.npy'); W=np.load('/tmp/gc/work/W_max.npy')
H5=ndimage.zoom(np.nan_to_num(H,nan=-99),2,order=0)[:W.shape[0],:W.shape[1]]
navy=np.array([0x22,0x2E,0x40])/255; OR='#E8642C'
def face(ax,white=True,erase=None):
    t=np.clip((H5-1)/4.87,0,1)[...,None]
    img=navy*(0.45+0.55*t)+ (1-t)*np.array([0.0,0.02,0.05])*0.0
    img=np.where(H5[...,None]<-50,1.0,img)
    if white:
        Wm=W.copy()
        img[Wm]=[0.96,0.96,0.94]
    ax.imshow(img,origin='lower',extent=[-63,63,-27,27],interpolation='bilinear')
    ax.set_xlim(-64,64); ax.set_ylim(-28,28); ax.set_aspect('equal'); ax.axis('off')
def tag(ax,n,x,y,tx=None,ty=None):
    if tx is not None: ax.plot([x,tx],[y,ty],color=OR,lw=1.6,zorder=5)
    X,Y=(tx,ty) if tx is not None else (x,y)
    ax.add_patch(Circle((X,Y),2.3,fc=OR,ec='white',lw=1.5,zorder=6)); ax.text(X,Y-0.1,str(n),color='white',ha='center',va='center',fontsize=13,fontweight='bold',zorder=7)
    if tx is not None: ax.add_patch(Circle((x,y),0.6,fc=OR,ec='none',zorder=6))

# ---------- Fig 1: where each finding sits
fig,ax=plt.subplots(figsize=(15,8.2)); fig.patch.set_facecolor('#F5F3EE')
face(ax)
ax.set_ylim(-37,36)
tag(ax,1,0,4.2,0,31.5)
tag(ax,2,-47,-17,-47,-32.5)
tag(ax,4,47,0,70,0) ; ax.set_xlim(-84,84)
tag(ax,5,23,0,23,31.5)
tag(ax,6,-70,0)
tag(ax,7,25,-26.2,25,-32.5)
ax.text(0,34.6,'hidden passages under the centre island',ha='center',fontsize=10,color='#333')
ax.text(23,34.6,'room for a true-size cone gauge',ha='left',fontsize=10,color='#333')
ax.text(-47,-36,'every pocket on the plate-side face prints over supports',ha='center',fontsize=10,color='#333')
ax.text(25,-36,'side lettering: the 3-colour cost',ha='center',fontsize=10,color='#333')
ax.text(-84,31,'Gutta Caddy V13, maxillary face.  Numbers match the list.',fontsize=13,fontweight='bold',color='#222E40',ha='left')
ax.text(70,-4.5,'raised RINSE\nin the floor',ha='center',va='top',fontsize=10,color='#333')
ax.text(-70,-4.5,'no grip on\nthe tray',ha='center',va='top',fontsize=10,color='#333')
plt.savefig(f'{OUT}/1-where-the-findings-are.png',dpi=110,bbox_inches='tight',facecolor=fig.get_facecolor()); plt.close()

# ---------- Fig 2: sections
nb=trimesh.Trimesh(np.load(f'{M}/navy_v.npy'),np.load(f'{M}/navy_f.npy'),process=False)
def sect(x):
    s=nb.section(plane_origin=[x,0,0],plane_normal=[1,0,0])
    p,T=s.to_2D() if hasattr(s,'to_2D') else s.to_planar()
    return p,T,s
fig,axs=plt.subplots(2,1,figsize=(15,8.6),gridspec_kw={'height_ratios':[1,1]}); fig.patch.set_facecolor('#F5F3EE')
for ax,x,ttl in [(axs[0],0.0,'Finding 1. Slice across the middle of the tool: four roofed passages (two per face) that cannot be seen or wiped'),
                 (axs[1],-45.0,'Finding 2. Slice through a rinse channel and two rails, as printed: everything open to the plate is built on supports')]:
    r=0.04; yy=np.arange(-27,27,r); zz=np.arange(-6.2,6.2,r); Yg,Zg=np.meshgrid(yy,zz)
    ins=nb.contains(np.c_[np.full(Yg.size,x),Yg.ravel(),Zg.ravel()]).reshape(Yg.shape)
    img=np.ones(ins.shape+(3,))*np.array([0xF5,0xF3,0xEE])/255
    img[ins]=navy
    inbox=(np.abs(Yg)<26.0)
    if x==-45.0:
        sup=(~ins)&inbox&(Zg<0)&(Zg>-5.87)
        # only where material exists above (build-plate supports under a ceiling)
        ceil=np.flipud(np.maximum.accumulate(np.flipud(ins&(Zg<0.5)),axis=0))
        sup&=ceil
        img[sup]=np.array([0xF2,0xB8,0x9C])/255
        ax.imshow(img,origin='lower',extent=[-27,27,-6.2,6.2])
        ax.plot([-30,30],[-5.95,-5.95],color='#555',lw=3); ax.text(30.5,-5.95,'build plate',va='center',fontsize=10,color='#555')
        ax.text(0,-4.2,'support',ha='center',va='center',fontsize=10,color='#8a3a17',fontweight='bold')
        ax.text(-16.7,-7.4,'support under the rail',ha='center',va='center',fontsize=10,color='#8a3a17')
        ax.text(16.7,-7.4,'support under the rail',ha='center',va='center',fontsize=10,color='#8a3a17')
        ax.text(0,7.2,'rinse channel on the top face prints clean',ha='center',va='center',fontsize=10,color='#333')
    else:
        lab,n=ndimage.label(~ins)
        for i in range(1,n+1):
            m=lab==i
            if not (m[0].any() or m[-1].any() or m[:,0].any() or m[:,-1].any()): img[m]=np.array([0xE8,0x64,0x2C])/255
        ax.imshow(img,origin='lower',extent=[-27,27,-6.2,6.2])
        ax.annotate('roofed passage, about 2.5 mm wide and 3 mm tall',xy=(4.3,2.6),xytext=(9,8.2),fontsize=10,color='#333',arrowprops=dict(arrowstyle='-',color=OR,lw=1.4),va='center')
        ax.text(-27.5,3,'maxillary face',fontsize=10,color='#333',ha='right'); ax.text(-27.5,-3,'mandibular face',fontsize=10,color='#333',ha='right')
    ax.set_xlim(-42,42); ax.set_ylim(-8.5,9.5); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(ttl,fontsize=12.5,fontweight='bold',color='#222E40',loc='left')
plt.tight_layout(); plt.savefig(f'{OUT}/2-hidden-passages-and-supports.png',dpi=110,bbox_inches='tight',facecolor=fig.get_facecolor()); plt.close()

# ---------- Fig 3
fig,axs=plt.subplots(2,1,figsize=(13,11.5)); fig.patch.set_facecolor('#F5F3EE')
for ax,after in zip(axs,[False,True]):
    face(ax)
    ax.set_xlim(-8,63.5); ax.set_ylim(-19,19)
    ax.add_patch(Rectangle((-9,13.2),80,7,fc='#F5F3EE',ec='none',zorder=2)); ax.add_patch(Rectangle((-9,-20),80,6.8,fc='#F5F3EE',ec='none',zorder=2))
    ax.set_title('Now (V13), right half of the maxillary face' if not after else 'Proposed (sketch only, nothing changed in the files)',fontsize=13,fontweight='bold',color='#222E40',loc='left')
    if after:
        nv=navy*(0.45+0.55*(3.4-1)/4.87)
        ax.add_patch(FancyBboxPatch((36.6,-2.6),21.5,5.2,boxstyle='round,pad=0,rounding_size=2.4',fc=nv,ec='none',zorder=3))
        ax.text(52.5,6.6,'RINSE',color='#F5F5F0',fontsize=21,fontweight='bold',ha='center',va='center',zorder=4)
        x0=2.0
        for mm in np.arange(18,25.01,1): ax.add_patch(Rectangle((x0+mm-0.2,-1.5),0.4,3.0,fc='#F5F5F0',ec='none',zorder=4))
        for mm in np.arange(18.5,25,1): ax.add_patch(Rectangle((x0+mm-0.15,-0.75),0.3,1.5,fc='#F5F5F0',ec='none',zorder=4))
        dv=navy*0.45
        ax.add_patch(Rectangle((-1.6,2.6),3.7,5.8,fc=dv,ec='none',zorder=3)); ax.add_patch(Rectangle((-1.6,-8.4),3.7,5.8,fc=dv,ec='none',zorder=3))
        tag(ax,1,0.2,5.5,0.2,16.2); tag(ax,4,58.5,6.6,58.5,16.2); tag(ax,5,23.5,-1.6,23.5,-16.2)
        ax.text(3.5,16.2,'passages opened to the top, wells still level each other',fontsize=11,va='center',color='#222E40',zorder=8)
        ax.text(55.3,16.2,'label moved onto the face, floor left smooth',fontsize=11,va='center',ha='right',color='#222E40',zorder=8)
        ax.text(26.8,-16.2,'true-size marks at 18 to 25 mm from the inner wall of the wells',fontsize=11,va='center',color='#222E40',zorder=8)
plt.tight_layout(); plt.savefig(f'{OUT}/3-proposed-face-changes-sketch.png',dpi=110,bbox_inches='tight',facecolor=fig.get_facecolor()); plt.close()
