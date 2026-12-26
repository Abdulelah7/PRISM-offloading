"""Demand and background load from NEP, a public edge platform (Xu et al., IMC 2021).
The trace may not be redistributed, so the per-site series are not part of this repository. To build them:
download Full_trace.7z from https://github.com/xumengwei/EdgeWorkloadsTraces, then
  7z x -so Full_trace.7z Full_trace/VM_CPU.csv | mawk -f code/reduce_nep_trace.awk > traces/nep_site30.csv
Usage: python3 code/run_nep.py   -> results/nep.json
Per 30-minute slot of June 2020: the CPU use of one random site, divided by its monthly peak, gives the number of
active tasks (of 20); the CPU use share of three other random sites takes that share of the MEC capacities."""
import json, csv, numpy as np
from multiprocessing import Pool
from prism_sim import *
from run_trace import G, GFIT, gh
def sites():
    D={}
    for s,k,u,q,n in csv.reader(open("traces/nep_site30.csv")): D.setdefault(s,{})[int(k)]=(float(u),float(q),int(n))
    ks=sorted({k for d in D.values() for k in d}); out={}
    for s,d in D.items():
        n=np.median([v[2] for v in d.values()])
        ok=[k for k in ks if k in d and d[k][2]>=0.5*n]
        if len(ok)<0.95*len(ks): continue                      # sites with gaps are skipped
        out[s]=np.interp(ks,ok,[d[k][0]/d[k][1] for k in ok])
    return ks,out
KS,SITE=sites(); NAMES=sorted(SITE)
DG=make_dag(20); MS=["EEDTO","Valitabar","Peng","Cao","FRESCO","PRISM-GreedyRepair","No prediction","Oracle"]
def kw(setting,seed):
    r=np.random.default_rng(9000+seed); pick=r.choice(len(NAMES),4,replace=False); s=SITE[NAMES[pick[0]]]; off=int(r.integers(len(s)))
    dem=np.roll(s,-off)[:720]; act=np.clip(np.rint(20*dem/s.max()),1,20).astype(int).tolist()
    k=dict(DG,f_mec=[2.0,3.0,4.0],cap_mec=220.0*20,slots=480,Bmax=80.0,active=act,load_trace=[SITE[NAMES[i]].tolist() for i in pick[1:]])
    if setting=="nep_google": k.update(trace_state=G,**gh(GFIT))
    return k
def task(a): return (*a,run(ALL[a[1]],cfg_with(**kw(a[0],a[2])),a[2]))
if __name__=="__main__":
    a=np.array([np.mean(kw("nep",s)["active"]) for s in range(1,31)]); u=np.array([SITE[n].mean() for n in NAMES])
    info=dict(slots=len(KS),sites=len(NAMES),mean_active=float(a.mean()),min_active=float(a.min()),max_active=float(a.max()),mean_util=float(u.mean()),max_util=float(max(SITE[n].max() for n in NAMES)))
    print(info,flush=True)
    sp=[(s,m,seed) for s in ("nep","nep_google") for m in MS for seed in range(1,31)]
    with Pool() as p: res=p.map(task,sp,chunksize=2)
    out={"info":info}
    for s,m,seed,r in res: out.setdefault(s,{}).setdefault(m,{})[seed]=r
    json.dump(out,open("results/nep.json","w"))
