"""Tiny plane-stress FE on a pixel grid with per-pixel thickness. Units mm, N, MPa."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl
def solve(th, h, E, fixed, loads=None, presc=None, nu=0.35):
    """th[ny,nx] thickness (0 = void). fixed: list of (node_mask, dofs) ; loads: list of (node_mask, fx, fy) total force spread;
    presc: list of (node_mask, dof, value). returns u[ny+1,nx+1,2], strain max principal per element"""
    ny,nx=th.shape; nn=(ny+1)*(nx+1)
    D=E/(1-nu**2)*np.array([[1,nu,0],[nu,1,0],[0,0,(1-nu)/2]])
    gp=[-1/np.sqrt(3),1/np.sqrt(3)]; Ke=np.zeros((8,8)); Bs=[]
    for xi in gp:
        for et in gp:
            dN=np.array([[-(1-et),(1-et),(1+et),-(1+et)],[-(1-xi),-(1+xi),(1+xi),(1-xi)]])/4*(2/h)
            B=np.zeros((3,8)); B[0,0::2]=dN[0]; B[1,1::2]=dN[1]; B[2,0::2]=dN[1]; B[2,1::2]=dN[0]
            Ke+=B.T@D@B*(h/2)**2; Bs.append(B)
    dN=np.array([[-1,1,1,-1],[-1,-1,1,1]])/4*(2/h); Bc=np.zeros((3,8)); Bc[0,0::2]=dN[0]; Bc[1,1::2]=dN[1]; Bc[2,0::2]=dN[1]; Bc[2,1::2]=dN[0]
    jj,ii=np.nonzero(th>0); t=th[jj,ii]
    n0=jj*(nx+1)+ii; conn=np.stack([n0,n0+1,n0+nx+2,n0+nx+1],1)
    dof=np.stack([2*conn,2*conn+1],2).reshape(-1,8)
    I=np.repeat(dof,8,1).ravel(); J=np.tile(dof,(1,8)).ravel(); V=(t[:,None]*Ke.ravel()[None,:]).ravel()
    K=sp.csr_matrix((V,(I,J)),shape=(2*nn,2*nn))
    f=np.zeros(2*nn); used=np.zeros(nn,bool); used[conn.ravel()]=True
    pd={}
    for m,dofs in fixed:
        for n in np.nonzero(m.ravel()&used)[0]:
            for d in dofs: pd[2*n+d]=0.0
    for m,d,val in (presc or []):
        for n in np.nonzero(m.ravel()&used)[0]: pd[2*n+d]=val
    for m,fx,fy in (loads or []):
        ns=np.nonzero(m.ravel()&used)[0]; f[2*ns]+=fx/len(ns); f[2*ns+1]+=fy/len(ns)
    act=np.zeros(2*nn,bool); act[2*np.nonzero(used)[0]]=True; act[2*np.nonzero(used)[0]+1]=True
    pidx=np.array(sorted(pd)); pval=np.array([pd[k] for k in pidx])
    free=act.copy(); free[pidx]=False; fi=np.nonzero(free)[0]
    u=np.zeros(2*nn); u[pidx]=pval
    rhs=f[fi]-K[fi][:,pidx]@pval
    u[fi]=spl.spsolve(K[fi][:,fi].tocsc(),rhs)
    R=K@u-f
    ue=u[dof]; eps=ue@Bc.T
    e1=(eps[:,0]+eps[:,1])/2; r=np.sqrt(((eps[:,0]-eps[:,1])/2)**2+(eps[:,2]/2)**2)
    pmax=np.maximum(np.abs(e1+r),np.abs(e1-r))
    em=np.zeros(th.shape); em[jj,ii]=pmax
    return u.reshape(ny+1,nx+1,2), em, R.reshape(ny+1,nx+1,2)
def thickness_map(mesh, h, pad=0.0):
    import trimesh
    b=mesh.bounds; xs=np.arange(b[0,0]-pad+h/2,b[1,0]+pad,h); ys=np.arange(b[0,1]-pad+h/2,b[1,1]+pad,h)
    X,Y=np.meshgrid(xs,ys); o=np.c_[X.ravel(),Y.ravel(),np.full(X.size,b[0,2]-1)]
    loc,ir,it=mesh.ray.intersects_location(o,np.tile([0,0,1.0],(len(o),1)),multiple_hits=True)
    th=np.zeros(X.size)
    for r in np.unique(ir):
        z=np.sort(loc[ir==r,2]); z=z[np.r_[True,np.diff(z)>1e-6]]
        if len(z)%2==0: th[r]=np.sum(z[1::2]-z[0::2])
    return th.reshape(X.shape), xs, ys
