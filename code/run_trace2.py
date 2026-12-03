"""Trace-driven failure timing from the Google ClusterData2011_2 machine-event table.
30-minute slots; the 161 machines with at least five removals; the even-ranked 81 fit (g, h)
and the odd-ranked 80 are replayed (see reduce_google_trace.py).
Settings: trace (filter fitted), trace_nominal (filter of the parameter table),
synthetic (two-state chain with the transition probabilities of the replayed data)."""
import json, numpy as np
from multiprocessing import Pool
from prism_sim import *
def stats(seqs):
    gb=g=bg=bb=ones=n=runs=0
    for b in seqs:
        b=np.asarray(b); ones+=b.sum(); n+=len(b); g+=(1-b[:-1]).sum(); gb+=((1-b[:-1])*b[1:]).sum(); bb+=b[:-1].sum(); bg+=(b[:-1]*(1-b[1:])).sum(); runs+=int(b[0])+int(((1-b[:-1])*b[1:]).sum())
    return dict(g=float(gb/g),h=float(bg/bb),share=float(ones/n),mean_run=float(ones/runs))
T=1392; G=[]
for m in open("traces/google2011_machine_down_slots_eval80.txt").read().strip().split(";"):
    b=np.zeros(T,int)
    for p in m.split(","):
        a,l=map(int,p.split(":")); b[a:a+l]=1
    G.append(b.tolist())
GFIT=dict(g=0.0057422537382457225,h=0.06588579795021962)   # printed by reduce_google_trace.py
GEV=stats(G)
def gh(d): return dict(g_mec=[d["g"]],h_mec=[d["h"]],g_mcc=d["g"],h_mcc=d["h"])
MS=["EEDTO","Valitabar","Hosseinpour","Peng","Cao","PRISM-GreedyRepair","No prediction","Lyap-Rep","Oracle"]
def task(a):
    setting,m,seed=a
    if setting=="trace": kw=dict(trace_state=G,**gh(GFIT))
    elif setting=="trace_nominal": kw=dict(trace_state=G)
    else: kw=gh(GEV)
    return setting,m,seed,run(ALL[m],cfg_with(**kw),seed)
if __name__=="__main__":
    sp=[(s,m,seed) for s in ["trace","trace_nominal","synthetic"] for m in MS for seed in range(1,31)]
    with Pool(2) as p: res=p.map(task,sp,chunksize=8)
    out={"info":{"google":dict(fit=GFIT,replayed=GEV)},"google":{}}
    for s,m,seed,r in res: out["google"].setdefault(s,{}).setdefault(m,{})[seed]=r
    json.dump(out,open("results/trace2_per_seed.json","w"))
    for s in out["google"]:
        print("==",s)
        for m in MS: print(f"  {m:20s}"+" ".join(f"{q}={np.mean([r[q] for r in out['google'][s][m].values()]):.1f}" for q in ["energy","latency","success","confirm"]))
