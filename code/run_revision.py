"""Main comparison, ablation, and sensitivity and scalability studies. Per-seed outputs -> results/revision_per_seed.json"""
import json, time, sys, itertools
from multiprocessing import Pool
from prism_sim import *
S30=list(range(1,31)); S10=list(range(1,11))
DAGS={N:make_dag(N) for N in [10,20,50,100]}
def task(spec):
    exp,key,m,kw,seed=spec
    kw=dict(kw); G=kw.pop("_G",None); trace=(exp=="convergence")
    cfg=cfg_with(**kw)
    if G: r=run_multi(ALL[m],cfg,seed,G)
    else:
        r=run(ALL[m],cfg,seed,record_trace=trace)
        if trace:
            tr=np.array(r.pop("succ_trace")); r["running"]={h:100*float(tr[:h].mean()) for h in [100,200,300,500,700,900,1200]}
    return exp,key,m,seed,r
def specs():
    S=[]; A=lambda e,k,m,kw,seeds: S.extend((e,str(k),m,kw,s) for s in seeds)
    for m in ALL: A("main","base",m,{},S30)
    pred=["PRISM-GreedyRepair","No prediction","Lyap-Rep","Lyap-LastOutcome","Oracle","Peng","Cao","Hosseinpour"]
    for sc in [0.5,0.75,1.0,1.25,1.5]:
        for m in pred: A("failsweep",sc,m,dict(pB_scale=sc),S30)
    base=DEFAULT_CFG
    for c in [0.5,1,2,4]:      # mean bad-phase length x c, stationary share unchanged
        kw=dict(g_mec=[x/c for x in base["g_mec"]],h_mec=[x/c for x in base["h_mec"]],g_mcc=base["g_mcc"]/c,h_mcc=base["h_mcc"]/c)
        for m in pred: A("persistence",c,m,kw,S30)
    for sc in [0.5,0.75,1.0,1.25,1.5,2.0]:
        A("misspec_pB",sc,"PRISM-GreedyRepair",dict(filt_pB_scale=sc),S30)
        A("misspec_gh",sc,"PRISM-GreedyRepair",dict(filt_g_scale=sc,filt_h_scale=sc),S30)
        A("misspec_g",sc,"PRISM-GreedyRepair",dict(filt_g_scale=sc),S30)
    cmp4=["Valitabar","Peng","Cao","PRISM-GreedyRepair"]
    for sc in [0.5,0.75,1.0,1.5,2.0]:
        kw=dict(bw_mec=tuple(x*sc for x in base["bw_mec"]),bw_mcc=tuple(x*sc for x in base["bw_mcc"]))
        for m in cmp4: A("bandwidth",sc,m,kw,S30)
    for bf in [0.0,0.1,0.2,0.4]:
        for m in cmp4: A("burst",bf,m,dict(burst_frac=bf),S30)
    for rm in [0.90,0.95,0.97,0.98,0.99]:
        for m in ["PRISM-GreedyRepair","No reliability queue"]: A("rmin",rm,m,dict(Rmin=rm),S30)
    for wr in [0,2,50,200,500]:
        A("wr_correct",wr,"PRISM-GreedyRepair",dict(w_r=float(wr)),S30)
        A("wr_misspec",wr,"PRISM-GreedyRepair",dict(w_r=float(wr),filt_pB_scale=0.5,filt_g_scale=0.5),S30)
    for nv in [4,7,10,13,16,25]:
        for m in ["PRISM-GreedyRepair","No blockchain control","Valitabar","Cao"]: A("validators",nv,m,dict(n_val=nv),S30)
    for b in [10,12,15,20,30,40]: A("bmax",b,"PRISM-GreedyRepair",dict(Bmax=float(b)),S30)
    for V in [1,5,10,20,40,80,160]: A("vsweep",V,"PRISM-GreedyRepair",dict(V=float(V),Rmin=0.98),S30)
    for k in [200,500,800,1200,1800]:
        for m in ["Hosseinpour","Peng","PRISM-GreedyRepair"]: A("sla",k,m,dict(kappa_e=float(k),kappa_t=k*800/1200),S30)
    for m in ["EEDTO","Hosseinpour","Cao","PRISM-GreedyRepair"]: A("convergence",1200,m,{},S30)
    six=["EEDTO","Valitabar","Hosseinpour","Peng","Cao","PRISM-Exact"]
    for le,lt in itertools.product([1,2,4],[0.25,1,2,4,6]):
        for m in six: A("weights",f"{le}|{lt}",m,dict(lam_E=float(le),lam_T=float(lt)),S10)
    allm=list(METHODS)
    for N,dg in DAGS.items():
        kw=dict(dg,f_mec=[2.0,3.0,4.0],cap_mec=220.0*N,slots=480)
        for m in allm: A("dagN",N,m,kw,S10)
    for K in [3,5,10,20]:
        kw=dict(DAGS[20],K=K,f_mec=[2.0,3.0,4.0],cap_mec=220.0*20*3/K,slots=480)
        for m in allm: A("dagK",K,m,kw,S10)
    for G in [1,2,4,8]:
        for m in cmp4+["Hosseinpour"]: A("gateways",G,m,dict(_G=G,slots=480),S10)
    return S
if __name__=="__main__":
    t0=time.time(); sp=specs(); print(len(sp),"runs",flush=True)
    with Pool(2) as p: res=p.map(task,sp,chunksize=8)
    out={}
    for exp,key,m,s,r in res: out.setdefault(exp,{}).setdefault(key,{}).setdefault(m,{})[s]=r
    json.dump(out,open("results/revision_per_seed.json","w"))
    json.dump({str(k):v for k,v in DAGS.items()},open("results/dag_workloads.json","w"))
    print("done",time.time()-t0)
