"""Solver checks. (a) Algorithm 1 (sort) and Algorithm 2 on the base workload against brute force;
(b) tight capacity on every offloading node, optimum from a mixed-integer program;
(c) solution time and gap for 5 to 640 tasks with slack capacity (dynamic program for reference)."""
import json, time, itertools, platform, sys
from multiprocessing import Pool
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
from prism_sim import *
def advance(ctl,env,cfg,t,x,d):
    o={}
    for v,l in enumerate(x):
        if l:
            f=env.ufail[t,v,l]<env.pfail[t,l]; a,b=o.get(l,(0,0)); o[l]=(a+int(f),b+int(not f))
    nf=sum(a for a,_ in o.values()); ctl.feedback(t,x,d,o,1-nf/env.N,0.0,tbc(cfg,sum(1 for l in x if l),d))
def cost(ctl,phi,x):
    n=sum(1 for l in x if l); return sum(phi[v,l] for v,l in enumerate(x))+min(ctl.psi(n,d) for d in ctl.deltas())
def psis(ctl,N): return np.array([min(ctl.psi(k,d) for d in ctl.deltas()) for k in range(N+1)])
def optimum(ctl,env,phi):
    """min sum phi x + sum psi_c z_c, one location per task, one count, capacities."""
    N,M=env.N,env.M; ps=psis(ctl,N); nv=N*M+N+1; fin=np.where(np.isfinite(phi),phi,0.0)
    A=lil_matrix((N+2+M-1,nv)); lo=np.zeros(N+2+M-1); hi=np.zeros(N+2+M-1)
    for v in range(N): A[v,v*M:(v+1)*M]=1; lo[v]=hi[v]=1
    A[N,N*M:]=1; lo[N]=hi[N]=1
    for v in range(N):
        for l in range(1,M): A[N+1,v*M+l]=1; A[N+1+l,v*M+l]=env.omega[v]
    for c in range(N+1): A[N+1,N*M+c]=-c
    lo[N+2:]=-np.inf; hi[N+2:]=env.cap[1:]
    ub=np.ones(nv); ub[:N*M][~np.isfinite(phi).ravel()]=0
    r=milp(np.concatenate([fin.ravel(),ps]),constraints=LinearConstraint(A.tocsr(),lo,hi),integrality=np.ones(nv),bounds=Bounds(0,ub),options=dict(mip_rel_gap=1e-4,time_limit=30))
    assert r.x is not None,r.message
    return float(r.mip_dual_bound)   # lower bound within 0.01 % of the optimum, so gaps are never understated
def tight(a):
    N,ratio,bwf,seed=a; r=np.random.default_rng(500+seed)
    om=np.exp(r.uniform(np.log(20),np.log(1000),N)).round(1).tolist(); da=np.exp(r.uniform(np.log(4),np.log(200),N)).round(1).tolist()
    cap=ratio*sum(om)/4; b=DEFAULT_CFG
    cfg=cfg_with(omega=om,data_kb=da,cap_mec=cap,cap_mcc=cap,warmup=0,slots=10,Bmax=4.0*N,bw_mec=tuple(x*bwf for x in b["bw_mec"]),bw_mcc=tuple(x*bwf for x in b["bw_mcc"]))
    env=Environment(cfg,seed); ctl=PRISM(env,cfg,"greedy"); G=[];F=[];C=0
    for t in range(env.T):
        phi=ctl.phi(t); b1=optimum(ctl,env,phi); xg,dg=ctl.solve_greedy(phi); xs,_=ctl.solve_sort(phi); free=cost(ctl,np.where(np.isfinite(phi),phi,1e18),xs)
        xf=ctl.fit_capacity(env,xs,phi); C+=b1>free*(1+1e-4); G.append(100*(cost(ctl,phi,xg)-b1)/b1); F.append(100*(cost(ctl,phi,xf)-b1)/b1)
        load=np.bincount(xg,weights=env.omega,minlength=env.M); assert (load[1:]<=env.cap[1:]+1e-6).all()
        advance(ctl,env,cfg,t,xg,dg)
    return a,G,F,C
def summ(v): v=np.maximum(np.array(v),0); return dict(opt=100*float(np.mean(v<=0.0101)),mean=float(v.mean()),p95=float(np.percentile(v,95)),max=float(v.max()))
def base_scale():
    out={}; res=dict(sort_nocap=[],sortfit=[],greedy=[]); bind=0
    for seed in range(1,11):
        cfg=cfg_with(warmup=0,slots=300); env=Environment(cfg,seed); ctl=PRISM(env,cfg,"greedy"); X=np.array(list(itertools.product(range(env.M),repeat=env.N)))
        ok=np.ones(len(X),bool)
        for l in range(1,env.M): ok&=((X==l)*env.omega).sum(1)<=env.cap[l]
        for t in range(env.T):
            phi=ctl.phi(t); tot=phi[np.arange(env.N),X].sum(1)+psis(ctl,env.N)[(X>0).sum(1)]; b0=tot.min(); b1=tot[ok].min(); bind+=b1>b0+1e-9
            xs,_=ctl.solve_sort(phi); res["sort_nocap"].append(100*(cost(ctl,phi,xs)-b0)/b0); res["sortfit"].append(100*(cost(ctl,phi,ctl.fit_capacity(env,xs,phi))-b1)/b1)
            xg,dg=ctl.solve_greedy(phi); res["greedy"].append(100*(cost(ctl,phi,xg)-b1)/b1); advance(ctl,env,cfg,t,xg,dg)
    out["base"]={k:summ(v) for k,v in res.items()}; out["base"]["binding"]=100*bind/3000; print(out["base"],flush=True)
    out["scale"]={}
    for N in (5,10,20,40,80,160,320,640):
        om=[DEFAULT_CFG["omega"][i%5] for i in range(N)]; da=[DEFAULT_CFG["data_kb"][i%5] for i in range(N)]; T=dict(sort=[],greedy=[],dp=[]); gap=[]
        for seed in range(1,6):
            cfg=cfg_with(omega=om,data_kb=da,cap_mec=1e9,warmup=0,slots=100 if N<=160 else 10); env=Environment(cfg,seed); ctl=PRISM(env,cfg,"greedy")
            for t in range(env.T):
                phi=ctl.phi(t); a=time.perf_counter(); xs,_=ctl.solve_sort(phi); b=time.perf_counter(); xg,dg=ctl.solve_greedy(phi); c=time.perf_counter(); xd,_=ctl.solve_exact(phi); d=time.perf_counter()
                T["sort"].append(b-a); T["greedy"].append(c-b); T["dp"].append(d-c); J=cost(ctl,phi,xd); gap+= [abs(cost(ctl,phi,xs)-J)/J,abs(cost(ctl,phi,xg)-J)/J]; advance(ctl,env,cfg,t,xg,dg)
        out["scale"][N]=dict({k:1e3*float(np.mean(v)) for k,v in T.items()},maxgap=max(gap)); print(N,out["scale"][N],flush=True)
    out["platform"]=platform.platform()+" | python "+platform.python_version()+" | numpy "+np.__version__
    json.dump(out,open("results/solver.json","w"),indent=1,default=float)
def tight_study():
    out={}
    sp=[(N,r,b,s) for b in (1.0,5.0) for N in (10,20,40) for r in (0.5,1.0,2.0) for s in range(1,31)]
    with Pool() as p: R=p.map(tight,sp,chunksize=2)
    out["tight"]={}
    for b in (1.0,5.0):
        for N in (10,20,40):
            for r in (0.5,1.0,2.0):
                q=[x for x in R if x[0][:3]==(N,r,b)]; k=f"{b}|{N}|{r}"
                out["tight"][k]=dict(greedy=summ(sum((x[1] for x in q),[])),sortfit=summ(sum((x[2] for x in q),[])),binding=100*sum(x[3] for x in q)/(10*len(q))); print(k,out["tight"][k],flush=True)
    json.dump(out["tight"],open("results/solver_tight.json","w"),indent=1,default=float)
if __name__=="__main__": {"base":base_scale,"tight":tight_study}[sys.argv[1]]()
