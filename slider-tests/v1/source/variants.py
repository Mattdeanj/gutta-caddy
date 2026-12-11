"""Gutta Caddy slider test variants B (housed dovetail, top-tongue click) and C (snap-on, top-of-rail click).
Units mm. Local slot frame: slot centred y=0, face z=F, rail runs along x. Scale ticks at x = 0.7 + 3.5k (copied from
the current V9-V13 test rail), so grooves sit under ticks and the slider index (x=0) lands on a tick at every click."""
import sys; sys.path.insert(0,'/tmp/gc/Gutta-Caddy-handoff/source')
import numpy as np, trimesh, manifold3d as mf
from shapely.geometry import Polygon
from load import load
from build_lib import to_mf, from_mf, box, text_cs
OUT='/tmp/w/out/'
F=6.97; X0,X1=-18.88,18.88; XE=17.4          # block ends, closed slot end
TOP=F-0.5                                    # slider top, 0.5 below face (as current)
GX=[0.7+3.5*k for k in range(-5,5)]          # groove x = tick x
PIT=3.5; GD=0.45                             # groove depth, 90 deg V
SL=10.5                                      # B/C slider length (A = 9.36)  [guess: longer for a longer spring]
TW=0.8; SLIT=0.5; TROOT=-3.6; TEND=4.0       # tongue half-width, slit, root/free end x
BX=3.5                                       # bump x on slider (one pitch from index)

def cs(pts):
    p=np.asarray(pts,float); a=0.5*np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])
    return mf.CrossSection([p if a>0 else p[::-1]])
def ext_x(c, x0, x1):   # (y,z) profile -> solid along x
    return c.extrude(x1-x0).rotate([90,0,90]).translate([x0,0,0])
def ext_y(c, y0, y1):   # (x,z) profile -> solid along y
    return c.extrude(y1-y0).rotate([90,0,0]).translate([0,y1,0])
def vgroove(x, ztop, d, y0, y1):
    return ext_y(cs([(x-d-0.02,ztop+0.02+0.02),(x+d+0.02,ztop+0.04),(x,ztop-d)]), y0, y1)
def chamfer_edges(ws):  # 0.25 x 0.4 top-edge chamfer of a slot of half width ws
    return [cs([(s*ws,F-0.4),(s*(ws+0.25),F+0.01),(s*ws,F+0.01)]) if s>0 else cs([(-ws,F-0.4),(-ws,F+0.01),(-ws-0.25,F+0.01)]) for s in (1,-1)]

# ---------------- current test rail (A) and its scale strips ----------------
A=load('/tmp/w/t/3D/Objects/object_1.model'); railA=A[3]; sliderA=A[1]
AM=to_mf(railA)
YC=-0.65                                     # current slot centre in the test rail
tick=(AM ^ box(X0-1,X1+1,-8.3,-5.2,-1,8))    # tick strip  y[-8.25,-5.2]
nums=(AM ^ box(X0-1,X1+1, 3.9, 8.3,-1,8))    # number strip y[3.9,8.25]
M=0.25                                       # face margin between slot edge and strips

def block(ws, slot_cs, closed_end=True):
    """middle section of half-width ws+M plus re-attached strips; returns manifold and y shift info"""
    hw=ws+M
    mid=box(X0,X1,-hw-0.05,hw+0.05,0,F)
    cut=ext_x(slot_cs, X0-1, XE if closed_end else X1+1)
    for c in chamfer_edges(ws): cut=cut+ext_x(c, X0-1, XE)
    mid=mid-cut
    t=tick.translate([0,-hw-(-5.2),0]); n=nums.translate([0,hw-3.9,0])
    return mid+t+n, hw

def letter(m, ch, ymid=0.0):
    c,_=text_cs(ch,3.6)
    L=c.mirror([1,0]).extrude(0.5).rotate([90,0,90])      # letter in (y,z) plane, depth along x
    L=L.translate([X1-0.4, ymid, (F-3.6)/2])
    return m-L

# ---------------- C: snap-on, plain dovetail head, click on top of the rail ----------------
WS_C=3.3; ZF=2.27
railC_cs=cs([(0.9,ZF-0.05),(0.9,3.0),(1.55,3.65),(1.55,4.55),(1.25,4.85),(-1.25,4.85),(-1.55,4.55),(-1.55,3.65),(-0.9,3.0),(-0.9,ZF-0.05)])
slotC=cs([(-WS_C,ZF),(WS_C,ZF),(WS_C,F+1),(-WS_C,F+1)])
bodyC,hwC=block(WS_C, slotC)
head=ext_x(railC_cs, -18.2, XE+0.01)
for g in GX: head=head-vgroove(g,4.85,GD,-2,2)
bodyC=bodyC+head
bodyC=bodyC+box(X0,-18.2,-WS_C,WS_C,ZF-0.01,5.6)   # end stop, like the current test rail
bodyC=letter(bodyC,'C')

def sliderC(t):
    pl=box(-SL/2,SL/2,-2.85,2.85,5.05,TOP)
    wall=cs([(1.85,5.06),(2.85,5.06),(2.85,2.75),(2.55,2.45),(1.75,2.45),(1.15,3.05),(1.15,3.109),(1.85,3.809)])
    s=pl
    for sgn in (1,-1):
        w=ext_x(wall,-SL/2,SL/2)
        if sgn<0: w=w.mirror([0,1,0])
        s=s+w
    return tongue(s,t,tip=4.85-GD+0.05-0.141,zcut=5.05)

def tongue(s,t,tip,zcut):
    s=s-box(TROOT,TEND+SLIT,-(TW+SLIT),TW+SLIT,zcut-5,TOP+1)          # slit + pocket under the tongue
    s=s+box(TROOT-0.1,TEND,-TW,TW,TOP-t,TOP)                           # tongue
    post=ext_y(cs([(BX-0.45,TOP-t+0.05),(BX-0.45,tip+0.45),(BX,tip),(BX+0.45,tip+0.45),(BX+0.45,TOP-t+0.05)]),-0.6,0.6)
    s=s+post
    # index line on the side strips at x=0 (not across the tongue)
    for sgn in (1,-1):
        y0,y1=sorted([sgn*(TW+0.2),sgn*3.0])
        s=s-box(-0.2,0.2,y0,y1,TOP-0.3,TOP+1)
    return s

# ---------------- B: housed / captive dovetail channel, click on the channel floor ----------------
ZFB=3.8
chan=Polygon([(-2.3,F+1),(2.3,F+1),(2.3,5.6),(3.3,4.6),(3.3,ZFB),(-3.3,ZFB),(-3.3,4.6),(-2.3,5.6)])
bodyB,hwB=block(3.3, cs(list(chan.exterior.coords)[:-1]))
# chamfers are cut at ws=3.3 by block(); redo with real opening (2.3): rebuild mid manually
hw=2.3+M+1.0                                  # wall beside the hidden chamber needs >=1 mm -> half width 3.55
mid=box(X0,X1,-hw-0.05,hw+0.05,0,F)-ext_x(cs(list(chan.exterior.coords)[:-1]),X0-1,XE)
for c in chamfer_edges(2.3): mid=mid-ext_x(c,X0-1,XE)
for g in GX: mid=mid-vgroove(g,ZFB,GD,-3.4,3.4).translate([0,0,0])
# grooves must stay inside the slot length
bodyB=mid+tick.translate([0,-hw+5.2,0])+nums.translate([0,hw-3.9,0]); hwB=hw
bodyB=letter(bodyB,'B')

def sliderB(t):
    p=chan.buffer(-0.2,join_style=2)
    p=Polygon([(x,z+0.283) for x,z in p.exterior.coords]).intersection(Polygon([(-5,0),(5,0),(5,TOP),(-5,TOP)]))
    s=ext_x(cs(list(p.exterior.coords)[:-1]),-SL/2,SL/2)
    return tongue(s,t,tip=ZFB-GD+0.05,zcut=ZFB)

def firm_mark(s):   # one 0.8 mm dimple on top at the root end = firm spring
    return s-mf.Manifold.cylinder(1,0.4,circular_segments=24).translate([-4.6,0,TOP-0.3])

def save(name,M):
    M=M.simplify(0.002)
    m=from_mf(M); print(" mf status",M.status(),"genus",M.genus(),"nverts",M.num_vert()); np.save(OUT+name+'_v.npy',m.vertices); np.save(OUT+name+'_f.npy',m.faces)
    print(name, m.is_volume, np.round(m.bounds,2).tolist(), len(m.faces))
    return m

save('railA',letter(AM,'A',YC)); save('railB',bodyB); save('railC',bodyC)
for nm,fn in [('B',sliderB),('C',sliderC)]:
    save('slider%s_light'%nm, fn(0.8)); save('slider%s_firm'%nm, firm_mark(fn(1.0)))
print('hwB',hwB,'hwC',hwC)
