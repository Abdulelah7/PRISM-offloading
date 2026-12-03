"""Two designed-for scenarios for the components that are inactive in the base scenario.
 (a) unmodeled unreliable node: MEC node 3 has a healthy-state failure probability of 0.30,
     while the filter assumes 0.02 for every MEC node; reputation weight w_r is varied.
 (c) the floor of (b) with the reliability constraint scaled by c_R (results/extra_floor_scaled.json).
 (b) binding reliability floor: R_min above the unconstrained success rate, long horizon,
     with and without the reliability queue, for two values of V."""
import json, numpy as np
from multiprocessing import Pool
from prism_sim import *
def task(a):
    exp,key,m,kw,seed=a
    return exp,key,m,seed,run(ALL[m],cfg_with(**kw),seed)
def specs():
    S=[]; A=lambda e,k,m,kw,seeds: S.extend((e,str(k),m,kw,s) for s in seeds)
    bad=dict(pG_mec=[0.02,0.02,0.30],filt_pG_mec=0.02)
    for wr in [0,2,20,100,300,1000]: A("badnode_wr",wr,"PRISM-GreedyRepair",dict(bad,w_r=float(wr)),range(1,31))
    for m in ["Peng","Cao","Valitabar","Lyap-Rep","Oracle"]: A("badnode_wr","base",m,bad,range(1,31))
    for V in [1,20]:
        for rm in [0.98,0.985,0.99]:
            for m in ["PRISM-GreedyRepair","No reliability queue"]: A("floor",f"V{V}|R{rm}",m,dict(V=float(V),Rmin=rm,slots=6000),range(1,11))
    for rm in [0.985,0.99]:      # (c) the same floor with the reliability constraint scaled by c_R = 1000
        A("floor_scaled",f"R{rm}","PRISM-GreedyRepair",dict(Rmin=rm,qr_scale=1e3,slots=6000),range(1,11))
    return S
if __name__=="__main__":
    with Pool(2) as p: res=p.map(task,specs(),chunksize=4)
    out={}
    for e,k,m,s,r in res: out.setdefault(e,{}).setdefault(k,{}).setdefault(m,{})[s]=r
    json.dump(out,open("results/extra_per_seed.json","w"))
    for e in out:
        for k in out[e]:
            for m,d in out[e][k].items(): print(e,k,m," ".join(f"{q}={np.mean([r[q] for r in d.values()]):.2f}" for q in ["energy","latency","success","confirm","QR"]))
