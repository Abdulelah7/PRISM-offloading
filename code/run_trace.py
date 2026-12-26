"""Failure timing from the Google ClusterData2011_2 machine-event table (see reduce_google_trace.py).
trace: filter fitted on 81 separate machines; trace_nominal: filter of the parameter table;
synthetic: two-state chain with the transition probabilities of the replayed data;
trace_nopen: as trace, with the energy penalty lowered from 1,200 J to 200 J."""
import json, numpy as np
from multiprocessing import Pool
from prism_sim import *
def stats(seqs):
    gb=g=bg=ones=n=bb=runs=0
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
MS=["EEDTO","Valitabar","Peng","Cao","FRESCO","PRISM-GreedyRepair","No prediction","Lyap-Rep","Lyap-LastOutcome","Oracle"]
KW=dict(trace=dict(trace_state=G,**gh(GFIT)),trace_nominal=dict(trace_state=G),synthetic=gh(GEV),
        trace_nopen=dict(trace_state=G,kappa_e=200.0,kappa_t=200*800/1200,**gh(GFIT)))
def task(a): return (*a,run(ALL[a[1]],cfg_with(**KW[a[0]]),a[2]))
if __name__=="__main__":
    sp=[(s,m,seed) for s in KW for m in MS for seed in range(1,31)]
    with Pool() as p: res=p.map(task,sp,chunksize=8)
    out={"info":dict(fit=GFIT,replayed=GEV)}
    for s,m,seed,r in res: out.setdefault(s,{}).setdefault(m,{})[seed]=r
    json.dump(out,open("results/trace.json","w"))
