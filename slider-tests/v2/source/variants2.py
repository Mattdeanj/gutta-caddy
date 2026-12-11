"""Gutta Caddy slider test, revision 2 (engineering pass). Units mm.
Local slot frame: slot centred y=0, face z=F, rail along x, open end at X0 (-x), closed end at XE (+x).
Scale ticks at x = 0.7 + 3.5k; the '18' tick is k=-4 (x=-13.3), 5.58 mm from the open end (as on the V13 body).

A  : rail unchanged. Slider A+ = V7 slider with rounded slit ends (stress relief). V7 itself is still on the plate.
B2 : housed dovetail channel, slide-in from the open end. Tongue now points to the open end; ratchet-shaped peg;
     grooves only in a centre lane; one-way gate (stop wall + bump + entry ramp) at the open end.
C2 : open dovetail rail, slide-on from the open end (the old snap-on walls could not flex). Same tongue/peg/gate.
Slider reference position for B2/C2 = pressed down (on channel floor / on rail top)."""
import sys, os; sys.path.insert(0,'/tmp/gc/Gutta-Caddy-handoff/source')
import numpy as np, trimesh, manifold3d as mf
from load import load
from build_lib import to_mf, from_mf, box, text_cs
OUT=os.environ.get('GC_OUT','/tmp/w/out2/')
F=6.97; X0,X1=-18.88,18.88; XE=17.4
PIT=3.5; TICK=lambda k:0.7+PIT*k
# ---- detent (shared by B2 and C2) ----
D=0.56            # groove depth at the vertex (45 deg flanks)
E_ENG=0.45        # peg engagement below the land when seated
PRE=0.10          # tongue preload when seated and slider pressed down
HB=0.15           # gate bump height above the land
XP=-PIT           # peg x on the slider (one pitch toward the open end from the index line)
GOFF=-0.21        # groove vertex relative to peg reference so the ratchet peg seats with the index on the tick
GK=range(-5,3)    # peg positions for ticks k=-4..3  ->  grooves at TICK(k)+GOFF, k=-5..2 ; k=-5 is the gate
XW=TICK(-5)-0.4-0.03   # gate stop wall x
# ---- slider envelope ----
XO,XC=-5.4,6.1    # open-side / centre-side ends (index at 0); body allows 5.5 and 6.25
TW=0.95; SLIT=0.5 # tongue half-width, slit
XTIP=-4.15; XGAP=-4.65; XR=4.9     # tongue tip, end of tip gap (tool slot), tongue root
LANE=1.3          # half-width of groove lane in B

def cs(pts):
    p=np.asarray(pts,float); a=0.5*np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])
    return mf.CrossSection([p if a>0 else p[::-1]])
def ext_x(c,x0,x1): return c.extrude(x1-x0).rotate([90,0,90]).translate([x0,0,0])
def ext_y(c,y0,y1): return c.extrude(y1-y0).rotate([90,0,0]).translate([0,y1,0])
def mirror_y(m): return m.mirror([0,1,0])
def chamfer_edges(ws):
    return [cs([(ws,F-0.4),(ws+0.25,F+0.01),(ws,F+0.01)]), cs([(-ws,F-0.4),(-ws,F+0.01),(-ws-0.25,F+0.01)])]

# ---------- detent features on a land at height zl ----------
def detent_cut(zl,y0,y1):
    c=None
    for k in GK:
        x0=TICK(k)+GOFF
        if k==GK[0]: p=[(XW,zl+0.03),(XW,zl-D),(x0,zl-D),(x0+D+0.03,zl+0.03)]            # gate: vertical stop wall
        else:        p=[(x0-D-0.03,zl+0.03),(x0,zl-D),(x0+D+0.03,zl+0.03)]
        g=ext_y(cs(p),y0,y1); c=g if c is None else c+g
    return c
def entry_ramp_cut(zl,y0,y1):     # lead-in for the peg at the open end
    return ext_y(cs([(-17.9,zl+0.03),(X0-0.1,zl+0.03),(X0-0.1,zl-0.75)]),y0,y1)
def gate_bump(zl):                # raises the stop wall; ramped on the outside
    return ext_y(cs([(XW,zl-0.6),(XW,zl+HB),(XW-0.35,zl+HB),(X0,zl-0.66),(X0,zl-0.8)]),-0.65,0.65)

# ---------- tongue + peg (slider-down reference; zl = land height, top = slider top) ----------
def tongue(s,t,zl,top):
    s=s-box(XGAP,XR,-(TW+SLIT),TW+SLIT,zl-3,top+1)                       # pocket + slits + tool gap at the tip
    s=s+box(XTIP,XR+0.1,-TW,TW,top-t,top)                                # leaf spring (prints on the bed)
    s=s+ext_y(cs([(XR+0.05,top-t+0.02),(XR-0.5,top-t+0.02),(XR+0.05,top-t-0.5)]),-TW,TW)   # root gusset
    zt=zl-E_ENG-PRE
    peg=[(XP-0.4,zt+0.08),(XP-0.32,zt),(XP-0.1,zt),(XP+0.6,zt+0.7),(XP+0.6,top-t+0.02),(XP-0.4,top-t+0.02)]
    return s+ext_y(cs(peg),-TW,TW)
def index_line(s,top,ya,yb):
    for sg in (1,-1):
        y0,y1=sorted([sg*ya,sg*yb]); s=s-box(-0.2,0.2,y0,y1,top-0.3,top+1)
    return s
def firm_mark(s,top): return s-mf.Manifold.cylinder(1,0.45,circular_segments=24).translate([5.5,0,top-0.3])

# ---------- current test rail (A) and its scale strips ----------
TPL=load('/tmp/w/t/3D/Objects/object_1.model'); railA=TPL[3]; sliderA=TPL[1]
AM=to_mf(railA); YC=-0.65
tick=(AM ^ box(X0-1,X1+1,-8.3,-5.2,-1,8)); nums=(AM ^ box(X0-1,X1+1,3.9,8.3,-1,8)); M=0.25
def letter(m,ch,ymid=0.0):
    c,_=text_cs(ch,3.6)
    L=c.mirror([1,0]).extrude(0.5).rotate([90,0,90]).translate([X1-0.4,ymid,(F-3.6)/2])
    return m-L

# ---------- C2 ----------
WS_C=3.3; ZF=2.27; ZL_C=4.85; TOP_C=F-0.3
railC_cs=cs([(0.9,ZF-0.05),(0.9,3.0),(1.55,3.65),(1.55,4.55),(1.25,4.85),(-1.25,4.85),(-1.55,4.55),(-1.55,3.65),(-0.9,3.0),(-0.9,ZF-0.05)])
def railC():
    hw=WS_C+M
    mid=box(X0,X1,-hw-0.05,hw+0.05,0,F)-box(X0-1,XE,-WS_C,WS_C,ZF,F+1)
    for c in chamfer_edges(WS_C): mid=mid-ext_x(c,X0-1,XE)
    head=ext_x(railC_cs,X0,XE+0.01)
    head=head-detent_cut(ZL_C,-2,2)-entry_ramp_cut(ZL_C,-2,2)
    head=head+gate_bump(ZL_C)
    body=mid+head+tick.translate([0,-hw+5.2,0])+nums.translate([0,hw-3.9,0])
    return letter(body,'C')
def sliderC(t,firm=False):
    s=box(XO,XC,-2.85,2.85,ZL_C,TOP_C)
    wall=cs([(1.75,ZL_C+0.01),(1.75,3.6),(1.12,2.97),(1.12,2.8),(1.42,2.5),(2.55,2.5),(2.85,2.8),(2.85,ZL_C+0.01)])
    w=ext_x(wall,XO,XC); s=s+w+mirror_y(w)
    s=s-box(XO-1,XC+1,-0.9,0.9,ZL_C-1,ZL_C+HB+0.2)                      # tunnel so the end bridges clear the gate bump
    s=tongue(s,t,ZL_C,TOP_C); s=index_line(s,TOP_C,TW+SLIT+0.2,3.0)
    return firm_mark(s,TOP_C) if firm else s

# ---------- B2 ----------
ZFB=3.8; TOP_B=F-0.2
chanB=[(-2.3,F+1),(2.3,F+1),(2.3,5.6),(3.3,4.6),(3.3,ZFB),(-3.3,ZFB),(-3.3,4.6),(-2.3,5.6)]
def railB():
    hw=2.3+M+1.0
    mid=box(X0,X1,-hw-0.05,hw+0.05,0,F)-ext_x(cs(chanB),X0-1,XE)
    for c in chamfer_edges(2.3): mid=mid-ext_x(c,X0-1,XE)
    mid=mid-detent_cut(ZFB,-LANE,LANE)-entry_ramp_cut(ZFB,-LANE,LANE)
    mid=mid+gate_bump(ZFB)
    body=mid+tick.translate([0,-hw+5.2,0])+nums.translate([0,hw-3.9,0])
    return letter(body,'B')
def sliderB(t,firm=False):
    half=[(0,ZFB),(2.85,ZFB),(3.1,ZFB+0.25),(3.1,4.55),(2.1,5.55),(2.1,TOP_B),(0,TOP_B)]
    prof=cs(half+[(-y,z) for y,z in half[::-1][1:-1]])
    s=ext_x(prof,XO,XC)
    s=s-box(XO-1,XC+1,-0.9,0.9,ZFB-1,ZFB+HB+0.2)
    s=tongue(s,t,ZFB,TOP_B); s=index_line(s,TOP_B,TW+SLIT+0.15,2.5)
    return firm_mark(s,TOP_B) if firm else s

# ---------- A+ : V7 slider, slit ends rounded (print frame: plate at the bottom, z -2.11..2.11) ----------
def sliderAplus():
    S=to_mf(sliderA); r=0.45; zt=-0.84       # plate occupies z<-0.84 in the print frame
    for sx,sy in ((-1,1),(1,-1)):            # closed ends of the two slits (found from the mesh: x=-/+3.5875, y +/-(1.25..2.15))
        xe=sx*3.5875; yc=sy*1.70
        fill=box(min(xe+sx*0.05,xe-sx*r),max(xe+sx*0.05,xe-sx*r),yc-0.5,yc+0.5,-2.11,zt)
        hole=mf.Manifold.cylinder(3,r,circular_segments=48).translate([xe-sx*r,yc,-2.5])
        S=S+(fill-hole)
    S=S-mf.Manifold.cylinder(1,0.45,circular_segments=24).translate([1.3,0,-2.11-0.7])   # dot = A+
    return S

def save(name,Mx):
    Mx=Mx.simplify(0.002); m=from_mf(Mx)
    np.save(OUT+name+'_v.npy',m.vertices); np.save(OUT+name+'_f.npy',m.faces)
    print('%-14s volume=%s status=%s genus=%d bounds=%s faces=%d'%(name,m.is_volume,Mx.status(),Mx.genus(),np.round(m.bounds,2).tolist(),len(m.faces)))
    return m
if __name__=='__main__':
    T_STD,T_FIRM=0.84,1.00      # = first layer 0.2 + 4 or 5 layers of 0.16, so the slicer prints the spring at its true thickness
    save('railA',letter(AM,'A',YC)); save('railB',railB()); save('railC',railC())
    save('sliderA_plus',sliderAplus())
    save('sliderB_std',sliderB(T_STD)); save('sliderB_firm',sliderB(T_FIRM,True))
    save('sliderC_std',sliderC(T_STD)); save('sliderC_firm',sliderC(T_FIRM,True))
