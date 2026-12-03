import json, numpy as np, itertools
from prism_sim import *
R=json.load(open("results/revision_per_seed.json")); R.update(json.load(open("results/revision2_per_seed.json")))
S=json.load(open("results/revision_stats.json")); SC=json.load(open("results/solver_checks.json")); T2=json.load(open("results/trace2_per_seed.json"))
mu=lambda d,k: float(np.nanmean([r[k] for r in d.values()]))
M=R["main"]["base"]; P="PRISM-GreedyRepair"
print("== 1. reproducibility: rerun 4 seeds of 4 methods with current code")
for m in ["Peng","Cao",P,"PRISM-Exact"]:
    d=max(abs(run(ALL[m],cfg_with(),s)[k]-M[m][str(s)][k]) for s in (1,7,19,30) for k in ["energy","latency","success","confirm"])
    print("  ",m,"max abs diff",d)
print("== 2. main table / reductions")
for m in ["EEDTO","Valitabar","Hosseinpour","Peng","Cao"]:
    print("  ",m,[round(100*(1-mu(M[P],k)/mu(M[m],k)),1) for k in ["energy","latency","confirm"]],round(mu(M[m],"success"),1),"p_holm max",max(S["tests"][m][k]["p_holm"] for k in S["tests"][m]),"min|r|",min(abs(S["tests"][m][k]["r"]) for k in S["tests"][m]))
print("   CI PRISM",S[P]["energy"]["ci"],"Peng",S["Peng"]["energy"]["ci"])
print("   n_off PRISM",mu(M[P],"n_off"),"viol PRISM",mu(M[P],"viol"),"viol EEDTO",mu(M["EEDTO"],"viol"),"n_off Valitabar",mu(M["Valitabar"],"n_off"))
print("   confirm>20:",[m for m in M if mu(M[m],"confirm")>20])
e=mu(M[P],"energy")
print("   noPred +%",100*(mu(M["No prediction"],"energy")/e-1),"lat +%",100*(mu(M["No prediction"],"latency")/mu(M[P],"latency")-1),"PRISM below noPred %",100*(1-e/mu(M["No prediction"],"energy")))
print("   LyapRep +%",100*(mu(M["Lyap-Rep"],"energy")/e-1),"LastOut +%",100*(mu(M["Lyap-LastOutcome"],"energy")/e-1),"Oracle below %",100*(1-mu(M["Oracle"],"energy")/e),"oracle lat below",100*(1-mu(M["Oracle"],"latency")/mu(M[P],"latency")))
print("   noABC confirm",mu(M["No blockchain control"],"confirm"),"+%",100*(mu(M["No blockchain control"],"confirm")/mu(M[P],"confirm")-1),"max other change %",max(abs(100*(mu(M["No blockchain control"],k)/mu(M[P],k)-1)) for k in ["energy","latency","success"]))
print("   noRep/noQR max diff",max(abs(mu(M[v],k)-mu(M[P],k)) for v in ["No reputation","No reliability queue"] for k in ["energy","latency","success","confirm"]))
print("== 3. rmin / w_r")
print("  ",{x:(round(mu(R["rmin"][x][P],"energy"),1),round(mu(R["rmin"][x][P],"success"),2)) for x in R["rmin"]})
for e_ in ["wr_correct","wr_misspec"]: print("  ",e_,{x:(round(mu(R[e_][x][P],"energy"),1),round(mu(R[e_][x][P],"success"),2)) for x in R[e_]})
print("== 4. failure sweep / persistence")
F=R["failsweep"]
for x in F:
    nb={m:mu(F[x][m],"energy") for m in ["Hosseinpour","Peng","Cao"]}; b=min(nb,key=nb.get)
    print("  ",x,"PRISM E",round(mu(F[x][P],"energy")),"best base",b,round(100*(1-mu(F[x][P],"energy")/nb[b]),1),"pred saving",round(100*(1-mu(F[x][P],"energy")/mu(F[x]["No prediction"],"energy")),1),"succ PRISM/Peng/Cao",[round(mu(F[x][m],"success"),1) for m in [P,"Peng","Cao"]],"all non-oracle lowest?",all(mu(F[x][P],"energy")<mu(F[x][m],"energy") for m in F[x] if m not in (P,"Oracle")))
for x in R["persistence"]: print("   pers",x,"saving",round(100*(1-mu(R["persistence"][x][P],"energy")/mu(R["persistence"][x]["No prediction"],"energy")),1))
print("== 5. misspec")
for e_ in ["misspec_pB","misspec_g","misspec_gh"]: print("  ",e_,{x:(round(mu(R[e_][x][P],"energy")),round(mu(R[e_][x][P],"success"),1)) for x in R[e_]})
print("== 6. bandwidth / burst")
for x in R["bandwidth"]: d=R["bandwidth"][x]; print("  bw",x,"vs Peng %",round(100*(1-mu(d[P],"energy")/mu(d["Peng"],"energy")),1),"lowest lat/conf",all(mu(d[P],k)<mu(d[m],k) for m in d if m!=P for k in ["latency","confirm"]),"succ",round(mu(d[P],"success"),1),round(mu(d["Cao"],"success"),1))
b=R["burst"]; print("  burst",round(mu(b["0.0"][P],"energy")),round(mu(b["0.4"][P],"energy")),round(100*(mu(b["0.4"][P],"energy")/mu(b["0.0"][P],"energy")-1),1),"vs Peng",round(100*(1-mu(b["0.4"][P],"energy")/mu(b["0.4"]["Peng"],"energy")),1))
print("== 7. scale")
for e_ in ["dagN_scaledB","dagN"]:
    for x in R[e_]:
        d=R[e_][x]; print("  ",e_,x,{m:[round(mu(d[m],k),1) for k in ["energy","latency","makespan","success","confirm"]] for m in ["Peng","Cao",P]},"lowest E",min(d,key=lambda m:mu(d[m],"energy")),"lowest lat",min(d,key=lambda m:mu(d[m],"latency")),"lowest mk",min(d,key=lambda m:mu(d[m],"makespan")),"lowest conf",min(d,key=lambda m:mu(d[m],"confirm")))
for x in R["dagK"]: d=R["dagK"][x]; print("   K",x,round(100*(1-mu(d[P],"energy")/mu(d["Peng"],"energy")),1),"lowest",min(d,key=lambda m:mu(d[m],"energy")))
for x in R["gateways"]: d=R["gateways"][x]; bb=min((m for m in d if m!=P),key=lambda m:mu(d[m],"energy")); print("   G",x,bb,round(100*(1-mu(d[P],"energy")/mu(d[bb],"energy")),1),"lat PRISM/Peng",round(mu(d[P],"latency"),1),round(mu(d["Peng"],"latency"),1))
print("== 8. validators / bmax / V")
v=R["validators"]; print("  ",{x:[round(mu(v[x][P],k),2) for k in ["confirm","energy","throughput","success"]] for x in v},"lowest conf all",all(mu(v[x][P],"confirm")<mu(v[x][m],"confirm") for x in v for m in v[x] if m!=P),"gap",[round(mu(v[x]["No blockchain control"],"confirm")-mu(v[x][P],"confirm"),1) for x in v])
print("   bmax",{x:round(mu(R["bmax"][x][P],"confirm"),2) for x in R["bmax"]},"long",{x:round(mu(R["bmax_long"][x][P],"confirm"),2) for x in R["bmax_long"]},"E",{x:round(mu(R["bmax"][x][P],"energy")) for x in R["bmax"]})
print("   V slack",{x:round(mu(R["vsweep"][x][P],"energy"),1) for x in R["vsweep"]}); print("   V bind",{x:[round(mu(R["v_binding"][x][P],k),2) for k in ["QB","confirm","cost"]] for x in R["v_binding"]})
print("== 9. weights")
led=dict(energy=0,latency=0,success=0,confirm=0);a4=0;mn=9;worst=0;best=0;smax=0;cmin=99
for x,dm in R["weights"].items():
    Pm=dm["PRISM-Exact"];B=[d for m,d in dm.items() if m!="PRISM-Exact"]
    b=dict(energy=min(mu(d,"energy") for d in B),latency=min(mu(d,"latency") for d in B),success=max(mu(d,"success") for d in B),confirm=min(mu(d,"confirm") for d in B))
    w=dict(energy=mu(Pm,"energy")<b["energy"],latency=mu(Pm,"latency")<b["latency"],success=mu(Pm,"success")>b["success"],confirm=mu(Pm,"confirm")<b["confirm"])
    for k in led: led[k]+=w[k]
    a4+=all(w.values()); mn=min(mn,sum(w.values())); r=100*(mu(Pm,"energy")/b["energy"]-1); worst=max(worst,r); best=min(best,r); smax=max(smax,mu(Pm,"success")); cmin=min(cmin,mu(Pm,"confirm"))
print("  ",led,"all4",a4,"min led",mn,"worst +%",round(worst,1),"best %",round(best,1),"succ max",round(smax,1),"conf min",round(cmin,1))
print("== 10. solver"); print("  ",json.dumps(SC["base"])); print("  ",{n:(round(s["exact_ms"],3),round(s["greedy_ms"],3),round(s["exact_ms"]/s["greedy_ms"],1),s["gap_max"]) for n,s in SC["scale"].items()})
