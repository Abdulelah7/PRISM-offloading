"""Filter parameters from commissioning data: one probe per node and slot, outcomes only,
fitted per node with the Baum-Welch algorithm for a two-state Bernoulli hidden Markov model."""
import numpy as np
from prism_sim import make_nodes
def baum_welch(y,iters=200,tol=1e-7):
    y=np.asarray(y,int); T=len(y); g,h,pB,pG=0.1,0.3,0.5,0.05; old=-np.inf
    for _ in range(iters):
        A=np.array([[1-g,g],[h,1-h]]); p=np.array([pG,pB]); B=np.where(y[:,None]==1,p,1-p)
        a=np.empty((T,2)); c=np.empty(T); q=np.array([h,g])/(g+h); q=q*B[0]; c[0]=q.sum(); a[0]=q/c[0]
        for t in range(1,T): q=(a[t-1]@A)*B[t]; c[t]=q.sum(); a[t]=q/c[t]
        b=np.ones((T,2))
        for t in range(T-2,-1,-1): b[t]=A@(B[t+1]*b[t+1])/c[t+1]
        gm=a*b; gm/=gm.sum(1,keepdims=True)
        xi=(a[:-1,:,None]*A[None]*(B[1:]*b[1:])[:,None,:])/c[1:,None,None]; X=xi.sum(0)
        g=X[0,1]/X[0].sum(); h=X[1,0]/X[1].sum(); pG,pB=(gm*y[:,None]).sum(0)/gm.sum(0)
        g,h,pG,pB=(float(np.clip(v,1e-3,1-1e-3)) for v in (g,h,pG,pB)); ll=np.log(c).sum()
        if ll-old<tol*abs(ll): break
        old=ll
    if pB<pG: pB,pG,g,h=pG,pB,h,g
    return g,h,pB,pG
def commission(cfg,L,seed):
    n=make_nodes(cfg); M=n["M"]; r=np.random.default_rng(70000+seed); out={k:np.zeros(M) for k in ("g","h","pB","pG")}; out["h"][0]=1.0
    for l in range(1,M):
        s=r.random()<n["g"][l]/(n["g"][l]+n["h"][l]); y=np.empty(L,int)
        for t in range(L):
            s=(r.random()>=n["h"][l]) if s else (r.random()<n["g"][l]); y[t]=r.random()<(n["pB"][l] if s else n["pG"][l])
        out["g"][l],out["h"][l],out["pB"][l],out["pG"][l]=baum_welch(y)
    return {k:v.tolist() for k,v in out.items()}
