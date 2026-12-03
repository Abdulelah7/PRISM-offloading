"""Supplementary runs: DAG scale with B_max proportional to N, and long-horizon runs with a binding confirmation bound."""
import json, time
from multiprocessing import Pool
from prism_sim import *
from run_revision import task, DAGS
S10=list(range(1,11))
def specs():
    S=[]; A=lambda e,k,m,kw,seeds: S.extend((e,str(k),m,kw,s) for s in seeds)
    for N,dg in DAGS.items():
        kw=dict(dg,f_mec=[2.0,3.0,4.0],cap_mec=220.0*N,slots=480,Bmax=4.0*N)
        for m in METHODS: A("dagN_scaledB",N,m,kw,S10)
    for V in [1,5,20,80]:
        A("v_binding",V,"PRISM-GreedyRepair",dict(V=float(V),Bmax=12.0,slots=6000),S10)
    for b in [10,12]:
        A("bmax_long",b,"PRISM-GreedyRepair",dict(Bmax=float(b),slots=6000),S10)
    return S
if __name__=="__main__":
    t0=time.time()
    with Pool(2) as p: res=p.map(task,specs(),chunksize=2)
    out={}
    for exp,key,m,s,r in res: out.setdefault(exp,{}).setdefault(key,{}).setdefault(m,{})[s]=r
    json.dump(out,open("results/revision2_per_seed.json","w"))
    for e in out:
        for k in out[e]:
            for m,d in out[e][k].items():
                print(e,k,m,{q:round(float(np.nanmean([r[q] for r in d.values()])),2) for q in ["energy","latency","makespan","success","confirm","cost","QB","QBmax","n_off"]})
    print(time.time()-t0)
