"""Solver checks: (a) Algorithm 1 vs brute force without capacity (Proposition 1);
(b) Exact+capacity-fit and GreedyRepair vs capacity-constrained brute force;
(c) solver time and GreedyRepair gap vs N."""
import json, time, itertools, platform, sys
from prism_sim import *
def advance(ctl,env,cfg,t,x,d):
    outc={};fails=[]
    for v,l in enumerate(x):
        if l:
            f=env.ufail[t,v,l]<env.pfail[t,l];a,b=outc.get(l,(0,0));outc[l]=(a+int(f),b+int(not f));fails.append(f)
    n=sum(1 for l in x if l)
    ctl.feedback(t,x,d,outc,1-np.mean(fails) if fails else 1.0,0.0,tbc(cfg,n,d))
def brute(ctl,env,phi,cap=True):
    N,M=env.N,env.M
    A=np.array(list(itertools.product(range(M),repeat=N)))
    c=phi[np.arange(N)[None,:],A].sum(1)
    n=(A>0).sum(1)
    if cap:
        ok=np.ones(len(A),bool)
        for l in range(1,M): ok&=((A==l)*env.omega[None,:]).sum(1)<=env.cap[l]
        c=np.where(ok,c,np.inf)
    psi=np.array([min(ctl.psi(k,d) for d in ctl.deltas()) for k in range(N+1)])
    return float((c+psi[n]).min())
def cost(ctl,phi,x): 
    n=sum(1 for l in x if l); return sum(phi[v,l] for v,l in enumerate(x))+min(ctl.psi(n,d) for d in ctl.deltas())
out={}
# (a)+(b) base 5-task workload
res={"exact_nocap":[], "exactfit":[], "greedy":[], "capbind":[]}
for seed in range(1,11):
    cfg=cfg_with(warmup=0,slots=300); env=Environment(cfg,seed); ctl=PRISM(env,cfg,"greedy")
    for t in range(env.T):
        phi=ctl.phi(t)
        xe,de=ctl.solve_exact(phi); b0=brute(ctl,env,phi,False); b1=brute(ctl,env,phi,True)
        res["exact_nocap"].append((cost(ctl,phi,xe)-b0)/b0)
        xf=ctl.fit_capacity(env,xe,phi); res["exactfit"].append((cost(ctl,phi,xf)-b1)/b1)
        xg,dg=ctl.solve_greedy(phi); res["greedy"].append((cost(ctl,phi,xg)-b1)/b1)
        res["capbind"].append(b1>b0+1e-9)
        advance(ctl,env,cfg,t,xg,dg)
out["base"]={k:dict(mean=100*float(np.mean(v)),p95=100*float(np.percentile(v,95)),max=100*float(np.max(v)),share_zero=100*float(np.mean(np.abs(v)<1e-9))) for k,v in res.items() if k!="capbind"}
out["base"]["capacity_binding_share"]=100*float(np.mean(res["capbind"]))
print(json.dumps(out["base"],indent=1))
# (c) scaling, capacity slack (cap scaled with N) so that Algorithm 1 is the optimum
base_w=DEFAULT_CFG["omega"]; base_d=DEFAULT_CFG["data_kb"]; out["scale"]={}
for N in [5,10,20,40,80,160]:
    om=[base_w[i%5] for i in range(N)]; da=[base_d[i%5] for i in range(N)]
    te=[];tg=[];gaps=[]
    for seed in range(1,6):
        cfg=cfg_with(omega=om,data_kb=da,cap_mec=1e9,warmup=0,slots=100)
        env=Environment(cfg,seed); ctl=PRISM(env,cfg,"greedy")
        for t in range(env.T):
            phi=ctl.phi(t)
            a=time.perf_counter(); xe,de=ctl.solve_exact(phi); b=time.perf_counter()
            xg,dg=ctl.solve_greedy(phi); c=time.perf_counter()
            te.append(b-a); tg.append(c-b)
            ce=cost(ctl,phi,xe); gaps.append((cost(ctl,phi,xg)-ce)/ce)
            advance(ctl,env,cfg,t,xg,dg)
    out["scale"][N]=dict(exact_ms=1e3*float(np.mean(te)),greedy_ms=1e3*float(np.mean(tg)),gap_mean=100*float(np.mean(gaps)),gap_p95=100*float(np.percentile(gaps,95)),gap_max=100*float(np.max(gaps)))
    print(N,{k:round(v,4) for k,v in out["scale"][N].items()})
out["platform"]=platform.platform()+" | python "+platform.python_version()+" | numpy "+np.__version__
json.dump(out,open("results/solver_checks.json","w"),indent=1)
