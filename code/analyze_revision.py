"""Statistics, tables (results/revision_tables.md, results/revision_stats.json) and figures for the paper."""
import json, numpy as np, matplotlib, os
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.stats import wilcoxon
R=json.load(open("results/revision_per_seed.json")); R2=json.load(open("results/revision2_per_seed.json")); SC=json.load(open("results/solver_checks.json"))
R.update(R2)
K=["energy","latency","success","confirm"]
def arr(d,k): return np.array([d[s][k] for s in sorted(d,key=int)],float)
def mu(d,k): return float(np.nanmean(arr(d,k)))
def ci(v,B=5000,seed=0):
    r=np.random.default_rng(seed); m=r.choice(v,(B,len(v))).mean(1); return float(np.percentile(m,2.5)),float(np.percentile(m,97.5))
def holm(p):
    p=np.array(p); o=np.argsort(p); adj=np.empty(len(p)); run=0
    for r,i in enumerate(o): run=max(run,(len(p)-r)*p[i]); adj[i]=min(1,run)
    return adj
L=[]; P=L.append; stats={}
main=R["main"]["base"]; ref="PRISM-GreedyRepair"
order=["EEDTO","Valitabar","Hosseinpour","Peng","Cao","Lyap-Rep","Lyap-LastOutcome","PRISM-GreedyRepair","PRISM-Exact","Oracle"]
P("# Results (30 seeds unless stated)\n\n## Main comparison: mean ± SD [95% bootstrap CI]\n")
P("| Method | Energy (J) | Latency (s) | Success (%) | Confirmation (s) |"); P("|---|---|---|---|---|")
for m in order:
    row=[]; stats[m]={}
    for k in K:
        v=arr(main[m],k); lo,hi=ci(v); stats[m][k]=dict(mean=float(v.mean()),sd=float(v.std(ddof=1)),ci=[lo,hi])
        row.append(f"{v.mean():.1f} ± {v.std(ddof=1):.1f} [{lo:.1f}, {hi:.1f}]")
    P(f"| {m} | "+" | ".join(row)+" |")
P("\n## Paired Wilcoxon signed-rank tests, PRISM-GreedyRepair vs. each method (two-sided, Holm-adjusted per metric); r = matched-pairs rank-biserial effect size\n")
cmp=[m for m in order if m not in (ref,"PRISM-Exact")]
P("| Method | "+" | ".join(f"{k}: diff (%), p, r" for k in K)+" |"); P("|---|---|---|---|---|")
cells={m:[] for m in cmp}; stats["tests"]={}
for k in K:
    ps=[];rs=[];dfs=[]
    for m in cmp:
        a=arr(main[ref],k); b=arr(main[m],k); d=a-b
        ps.append(wilcoxon(a,b).pvalue if np.any(d!=0) else 1.0)
        rk=np.argsort(np.argsort(np.abs(d)))+1; rs.append(float((rk[d>0].sum()-rk[d<0].sum())/rk.sum()))
        dfs.append(100*(a.mean()-b.mean())/b.mean() if k!="success" else a.mean()-b.mean())
    ad=holm(ps)
    for i,m in enumerate(cmp):
        cells[m].append(f"{dfs[i]:+.1f}{'' if k!='success' else ' (abs.)'}, {ad[i]:.1g}, {rs[i]:+.2f}"); stats["tests"].setdefault(m,{})[k]=dict(diff=dfs[i],p_holm=float(ad[i]),r=rs[i])
for m in cmp: P(f"| {m} | "+" | ".join(cells[m])+" |")
P("\n## Long-term constraint satisfaction in the base scenario (bounds: violation share ≤ 0.20, success ≥ 90%, confirmation ≤ 20 s)\n")
P("| Method | Deadline-violation share | Success (%) | Confirmation (s) | Offloaded tasks per slot |"); P("|---|---|---|---|---|")
for m in order: P(f"| {m} | {mu(main[m],'viol'):.3f} | {mu(main[m],'success'):.2f} | {mu(main[m],'confirm'):.2f} | {mu(main[m],'n_off'):.2f} |")
P("\n## Ablation (base scenario)\n"); P("| Variant | Energy (J) | Latency (s) | Success (%) | Confirmation (s) |"); P("|---|---|---|---|---|")
for m in ["PRISM-GreedyRepair","No prediction","No reputation","No blockchain control","No reliability queue","Lyap-Rep","Lyap-LastOutcome","Oracle"]:
    P(f"| {m} | "+" | ".join(f"{mu(main[m],k):.1f} ± {arr(main[m],k).std(ddof=1):.1f}" for k in K)+" |")
def sweep(exp,title,keys=K,fmt=".1f"):
    P(f"\n## {title}\n"); xs=list(R[exp]); ms=list(R[exp][xs[0]])
    P("| x | Method | "+" | ".join(keys)+" |"); P("|---|---|"+"---|"*len(keys))
    for x in xs:
        for m in ms: P(f"| {x} | {m} | "+" | ".join(format(mu(R[exp][x][m],k),fmt) for k in keys)+" |")
sweep("failsweep","Failure severity (degraded failure probability scale)",["energy","latency","success"])
sweep("persistence","Failure correlation (mean bad-phase length multiplier, stationary share fixed)",["energy","latency","success"])
for e,t in [("misspec_pB","Filter misspecification: assumed p^{f,B} scale"),("misspec_g","Filter misspecification: assumed g scale"),("misspec_gh","Filter misspecification: assumed g and h scale")]: sweep(e,t,["energy","latency","success"])
sweep("bandwidth","Network congestion (bandwidth scale)"); sweep("burst","Background-load bursts (share of slots with MEC capacity cut to 30%)")
sweep("rmin","Reliability floor R_min",["energy","success","QR"],".2f"); sweep("wr_correct","Reputation weight w_r, correct filter",["energy","latency","success"],".2f"); sweep("wr_misspec","Reputation weight w_r, misspecified filter (p^{f,B} and g halved)",["energy","latency","success"],".2f")
sweep("validators","Number of validators n_val",["energy","success","confirm","throughput","n_off"],".2f")
sweep("bmax","Confirmation bound B_max (960 slots)",["energy","confirm","QB","n_off"],".2f"); sweep("bmax_long","Confirmation bound B_max (6,000 slots, 10 seeds)",["energy","confirm","QB","n_off"],".2f")
sweep("vsweep","Control parameter V (R_min = 0.98; constraints slack)",["energy","latency","cost","QR","QB"],".2f"); sweep("v_binding","Control parameter V with binding bound B_max = 12 s (6,000 slots, 10 seeds)",["energy","latency","cost","confirm","QB","QBmax"],".2f")
sweep("sla","SLA penalty",["energy","success"])
sweep("dagN","Random layered DAGs, N tasks, B_max = 20 s (10 seeds)",["energy","latency","makespan","success","confirm"]); sweep("dagN_scaledB","Random layered DAGs, N tasks, B_max = 4N s (10 seeds)",["energy","latency","makespan","success","confirm"])
sweep("dagK","20-task DAG, K MEC nodes (10 seeds)",["energy","latency","makespan","success","confirm"]); sweep("gateways","G gateways sharing MEC capacity (10 seeds)",["energy","latency","success","confirm"])
P("\n## Weight sensitivity: PRISM-Exact vs. the best of the five baselines on each metric (10 seeds)\n")
P("| λ_E | λ_T | Energy PRISM / best | Latency PRISM / best | Success PRISM / best | Confirm. PRISM / best | Metrics led |"); P("|---|---|---|---|---|---|---|")
wl={k:0 for k in K}; tot=0
for x,dm in R["weights"].items():
    Pm=dm["PRISM-Exact"]; B=[d for m,d in dm.items() if m!="PRISM-Exact"]
    b=dict(energy=min(mu(d,"energy") for d in B),latency=min(mu(d,"latency") for d in B),success=max(mu(d,"success") for d in B),confirm=min(mu(d,"confirm") for d in B))
    w=dict(energy=mu(Pm,"energy")<b["energy"],latency=mu(Pm,"latency")<b["latency"],success=mu(Pm,"success")>b["success"],confirm=mu(Pm,"confirm")<b["confirm"]); tot+=1
    for k in K: wl[k]+=w[k]
    le,lt=x.split("|"); P(f"| {le} | {lt} | {mu(Pm,'energy'):.0f} / {b['energy']:.0f} | {mu(Pm,'latency'):.0f} / {b['latency']:.0f} | {mu(Pm,'success'):.2f} / {b['success']:.2f} | {mu(Pm,'confirm'):.1f} / {b['confirm']:.1f} | {sum(w.values())} |")
P(f"\nPRISM leads in {wl['energy']}/{tot} settings on energy, {wl['latency']}/{tot} on latency, {wl['success']}/{tot} on success, {wl['confirm']}/{tot} on confirmation.\n"); stats["weights_led"]=dict(wl,total=tot)
P("\n## Solver checks\n"); b=SC["base"]
P(f"Base workload, 3,000 slots: Algorithm 1 equals the unconstrained brute-force optimum in {b['exact_nocap']['share_zero']:.1f}% of slots (max gap {b['exact_nocap']['max']:.3f}%). Capacity binds in {b['capacity_binding_share']:.1f}% of slots. Against the capacity-constrained brute-force optimum: Exact with capacity fitting mean gap {b['exactfit']['mean']:.4f}%, max {b['exactfit']['max']:.2f}%, optimal in {b['exactfit']['share_zero']:.1f}% of slots; GreedyRepair mean gap {b['greedy']['mean']:.4f}%, max {b['greedy']['max']:.2f}%, optimal in {b['greedy']['share_zero']:.1f}% of slots.\n")
P(f"Platform: {SC['platform']}\n"); P("| N | Exact (ms) | GreedyRepair (ms) | Speed-up | Greedy gap mean / max (%) |"); P("|---|---|---|---|---|")
for n,s in SC["scale"].items(): P(f"| {n} | {s['exact_ms']:.3f} | {s['greedy_ms']:.3f} | {s['exact_ms']/s['greedy_ms']:.1f}× | {s['gap_mean']:.4f} / {s['gap_max']:.4f} |")
open("results/revision_tables.md","w").write("\n".join(L)); json.dump(stats,open("results/revision_stats.json","w"),indent=1)

# ------------------------------- figures -------------------------------
os.makedirs("results/figures_revised",exist_ok=True)
plt.rcParams.update({"figure.facecolor":"white","axes.facecolor":"white","savefig.facecolor":"white","font.size":11,"axes.grid":True,"grid.alpha":0.25,"axes.spines.top":False,"axes.spines.right":False,"legend.frameon":False})
ST={"PRISM-GreedyRepair":("#0072B2","o","-","PRISM"),"No prediction":("#56B4E9","v","--","PRISM w/o prediction"),"Peng":("#D55E00","s","-","Peng"),"Cao":("#E69F00","^","-","Cao"),"Hosseinpour":("#999999","D","-","Hosseinpour"),"Valitabar":("#666666","P","-","Valitabar"),"Oracle":("#009E73","*",":","Oracle"),"Lyap-Rep":("#CC79A7","X","--","Lyap-Rep"),"EEDTO":("#000000","x","-","EEDTO"),"No blockchain control":("#56B4E9","v","--","PRISM w/o ABC"),"Lyap-LastOutcome":("#F0E442","h","--","Lyap-LastOutcome")}
def line(ax,exp,m,k,xs=None,scale=None):
    X=list(R[exp]) if xs is None else xs; y=[mu(R[exp][x][m],k) for x in X]
    if scale: y=[a/s for a,s in zip(y,scale)]
    c,mk,ls,lb=ST[m]; ax.plot([float(x) for x in X],y,marker=mk,ls=ls,color=c,label=lb,ms=5,lw=1.4)
fig,ax=plt.subplots(1,3,figsize=(10.5,3.5))
for m in ["Hosseinpour","Peng","Cao","Lyap-Rep","No prediction","PRISM-GreedyRepair","Oracle"]:
    line(ax[0],"failsweep",m,"energy"); line(ax[1],"failsweep",m,"success"); line(ax[2],"persistence",m,"energy")
ax[0].set_xlabel("degraded-failure-probability scale\n(a)"); ax[0].set_ylabel("energy (J)"); ax[1].set_xlabel("degraded-failure-probability scale\n(b)"); ax[1].set_ylabel("task-success rate (%)"); ax[2].set_xlabel("bad-phase length multiplier\n(c)"); ax[2].set_ylabel("energy (J)"); ax[2].set_xscale("log",base=2)
h_,l_=ax[0].get_legend_handles_labels(); fig.legend(h_,l_,loc="upper center",ncol=7,fontsize=9); plt.tight_layout(rect=[0,0,1,0.92]); plt.savefig("results/figures_revised/fig_failure.png",dpi=300); plt.close()
fig,ax=plt.subplots(1,2,figsize=(7,2.9))
for e,lb,c,mk in [("misspec_pB","assumed $p^{f,B}$","#0072B2","o"),("misspec_g","assumed $g$","#D55E00","s"),("misspec_gh","assumed $g$ and $h$","#009E73","^")]:
    X=list(R[e]); ax[0].plot([float(x) for x in X],[mu(R[e][x][ref],"energy") for x in X],marker=mk,color=c,label=lb,ms=5); ax[1].plot([float(x) for x in X],[mu(R[e][x][ref],"success") for x in X],marker=mk,color=c,label=lb,ms=5)
ax[0].axhline(mu(main["Peng"],"energy"),color="#D55E00",ls=":",lw=1); ax[0].text(0.52,mu(main["Peng"],"energy")+4,"Peng (best baseline)",fontsize=8.5)
ax[1].axhline(mu(main["Cao"],"success"),color="#E69F00",ls=":",lw=1); ax[1].text(1.2,mu(main["Cao"],"success")-0.18,"Cao (best baseline)",fontsize=8.5)
ax[0].set_xlabel("filter parameter scale\n(a)"); ax[0].set_ylabel("energy (J)"); ax[1].set_xlabel("filter parameter scale\n(b)"); ax[1].set_ylabel("task-success rate (%)"); ax[0].legend(fontsize=8.5); plt.tight_layout(); plt.savefig("results/figures_revised/fig_misspec.png",dpi=300); plt.close()
fig,ax=plt.subplots(1,3,figsize=(10.5,3.1))
Ns=list(R["dagN_scaledB"])
for m in ["EEDTO","Valitabar","Peng","Cao","PRISM-GreedyRepair"]:
    line(ax[0],"dagN_scaledB",m,"energy",scale=[float(n) for n in Ns]); line(ax[1],"dagK",m,"energy")
for m in ["Valitabar","Peng","Cao","PRISM-GreedyRepair"]: line(ax[2],"gateways",m,"energy")
ax[0].set_xlabel("number of tasks N\n(a)"); ax[0].set_ylabel("energy per task (J)"); ax[1].set_xlabel("number of MEC nodes K\n(b)"); ax[1].set_ylabel("energy (J)"); ax[2].set_xlabel("number of gateways G\n(c)"); ax[2].set_ylabel("energy per gateway (J)")
h_,l_=ax[0].get_legend_handles_labels(); fig.legend(h_,l_,loc="upper center",ncol=5,fontsize=9); plt.tight_layout(rect=[0,0,1,0.92]); plt.savefig("results/figures_revised/fig_scale.png",dpi=300); plt.close()
fig,ax=plt.subplots(1,2,figsize=(7,2.9))
for m in ["Valitabar","Cao","No blockchain control","PRISM-GreedyRepair"]: line(ax[0],"validators",m,"confirm"); line(ax[1],"validators",m,"energy")
ax[0].set_xlabel("number of validators\n(a)"); ax[0].set_ylabel("confirmation delay (s)"); ax[1].set_xlabel("number of validators\n(b)"); ax[1].set_ylabel("energy (J)"); ax[0].legend(fontsize=8.5); plt.tight_layout(); plt.savefig("results/figures_revised/fig_validators.png",dpi=300); plt.close()
fig,ax=plt.subplots(figsize=(3.5,2.7)); Ns=[int(n) for n in SC["scale"]]
ax.plot(Ns,[SC["scale"][str(n)]["exact_ms"] for n in Ns],"o-",color="#D55E00",label="PRISM-Exact",ms=5); ax.plot(Ns,[SC["scale"][str(n)]["greedy_ms"] for n in Ns],"s-",color="#0072B2",label="PRISM-GreedyRepair",ms=5)
ax.set_xlabel("number of tasks N"); ax.set_ylabel("solver time per slot (ms)"); ax.set_yscale("log"); ax.set_xscale("log"); ax.legend(fontsize=8.5); plt.tight_layout(); plt.savefig("results/figures_revised/fig_solver.png",dpi=300); plt.close()
print("ok")
