"""Statistics and figures of the paper from results/*.json. Writes results/facts.json and results/figures/."""
import json, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.stats import wilcoxon
L=lambda f: json.load(open(f"results/{f}.json"))
M=L("main"); W=L("sweeps"); SC=L("scale"); TR=L("trace"); P="PRISM-GreedyRepair"; PUB=["EEDTO","Valitabar","Peng","Cao","FRESCO"]
arr=lambda d,k: np.array([d[s][k] for s in sorted(d,key=int)],float); mu=lambda d,k: float(np.nanmean(arr(d,k)))
def ci(v,B=10000):
    r=np.random.default_rng(0); m=r.choice(v,(B,len(v))).mean(1); return [float(np.percentile(m,q)) for q in (2.5,97.5)]
def holm(p):
    p=np.array(p); o=np.argsort(p); a=np.empty(len(p)); run=0
    for r,i in enumerate(o): run=max(run,(len(p)-r)*p[i]); a[i]=min(1,run)
    return a
def table(B,keys,ref=P,others=PUB):
    T={m:{k:dict(mean=mu(B[m],k),sd=float(arr(B[m],k).std(ddof=1)),ci=ci(arr(B[m],k))) for k in keys} for m in B}
    for k in keys:
        ps,rs=[],[]
        for m in others:
            d=arr(B[ref],k)-arr(B[m],k); d=np.round(d,9)
            ps.append(wilcoxon(d).pvalue if np.any(d) else 1.0); rk=np.argsort(np.argsort(np.abs(d)))+1; rs.append(float((rk[d>0].sum()-rk[d<0].sum())/rk.sum()))
        for m,p,r in zip(others,holm(ps),rs): T[m][k].update(p=float(p),r=r,diff=100*(mu(B[ref],k)/mu(B[m],k)-1),absd=mu(B[ref],k)-mu(B[m],k))
    return T
K=["energy","energy_np","latency","latency_np","success","confirm"]
F=dict(main=table(M["main"]["base"],K),trace=table(TR["trace"],K),dag={N:table(SC["dagN_scaledB"][N],K[:1]+["latency","makespan","success","confirm"]) for N in SC["dagN_scaledB"]},
       penalty={k:table(M["sla"][k],["energy","latency","success"]) for k in M["sla"]},trace_nopen=table(TR["trace_nopen"],K))
json.dump(F,open("results/facts.json","w"),indent=1)
os.makedirs("results/figures",exist_ok=True)
plt.rcParams.update({"font.size":11,"axes.grid":True,"grid.alpha":0.25,"axes.spines.top":False,"axes.spines.right":False,"legend.frameon":False})
ST={P:("#0072B2","o","-","PRISM"),"No prediction":("#56B4E9","v","--","PRISM w/o prediction"),"Peng":("#D55E00","s","-","Peng"),"Cao":("#E69F00","^","-","Cao"),"Valitabar":("#666666","P","-","Valitabar"),"FRESCO":("#CC79A7","X","-","FRESCO"),"Oracle":("#009E73","*",":","Oracle"),"EEDTO":("#000000","x","-","EEDTO")}
def line(ax,E,m,k,scale=None):
    X=list(E); y=[mu(E[x][m],k)/(float(x) if scale else 1) for x in X]; c,mk,ls,lb=ST[m]; ax.plot([float(x) for x in X],y,marker=mk,ls=ls,color=c,label=lb,ms=5,lw=1.4)
def legend(fig,ax,n):
    h,l=ax.get_legend_handles_labels(); fig.legend(h,l,loc="upper center",ncol=n,fontsize=9)
fig,ax=plt.subplots(1,3,figsize=(10.5,3.4))
for m in ["Valitabar","Peng","Cao","FRESCO","No prediction",P,"Oracle"]:
    line(ax[0],W["failsweep"],m,"energy"); line(ax[1],W["failsweep"],m,"success"); line(ax[2],W["persistence"],m,"energy")
for a,x,y in ((ax[0],"degraded-failure-probability scale\n(a)","energy (J)"),(ax[1],"degraded-failure-probability scale\n(b)","task-success rate (%)"),(ax[2],"degraded-phase length multiplier\n(c)","energy (J)")): a.set_xlabel(x); a.set_ylabel(y)
ax[2].set_xscale("log",base=2); legend(fig,ax[0],7); plt.tight_layout(rect=[0,0,1,0.92]); plt.savefig("results/figures/fig_failure.png",dpi=300); plt.close()
fig,ax=plt.subplots(1,2,figsize=(7,2.9))
for e,lb,c,mk in (("misspec_pB","assumed $p^{B}$","#0072B2","o"),("misspec_g","assumed $g$","#D55E00","s"),("misspec_gh","assumed $g$ and $h$","#009E73","^")):
    for a,k in zip(ax,("energy","success")): X=list(W[e]); a.plot([float(x) for x in X],[mu(W[e][x][P],k) for x in X],marker=mk,color=c,label=lb,ms=5)
B=M["main"]["base"]; be=min(PUB,key=lambda m:mu(B[m],"energy")); bs=max(PUB,key=lambda m:mu(B[m],"success"))
ax[0].axhline(mu(B[be],"energy"),color="0.35",ls=":",lw=1); ax[0].text(0.5,mu(B[be],"energy")+4,f"{be} (best baseline)",fontsize=8.5)
ax[1].axhline(mu(B[bs],"success"),color="0.35",ls=":",lw=1); ax[1].text(1.2,mu(B[bs],"success")-0.18,f"{bs} (best baseline)",fontsize=8.5)
for a,x,y in ((ax[0],"filter parameter scale\n(a)","energy (J)"),(ax[1],"filter parameter scale\n(b)","task-success rate (%)")): a.set_xlabel(x); a.set_ylabel(y)
ax[1].legend(fontsize=8.5,loc="lower right",bbox_to_anchor=(1,0.0)); plt.tight_layout(); plt.savefig("results/figures/fig_misspec.png",dpi=300); plt.close()
fig,ax=plt.subplots(1,3,figsize=(10.5,3.1))
for m in PUB+[P]:
    line(ax[0],SC["dagN_scaledB"],m,"energy",1); line(ax[1],SC["dagK"],m,"energy"); line(ax[2],SC["gateways"],m,"energy")
for a,x,y in ((ax[0],"number of tasks N\n(a)","energy per task (J)"),(ax[1],"number of MEC nodes K\n(b)","energy (J)"),(ax[2],"number of gateways G\n(c)","energy per gateway (J)")): a.set_xlabel(x); a.set_ylabel(y)
legend(fig,ax[0],6); plt.tight_layout(rect=[0,0,1,0.92]); plt.savefig("results/figures/fig_scale.png",dpi=300); plt.close()
fig,ax=plt.subplots(1,2,figsize=(7,3.3))
for m in ["Valitabar","Peng","Cao","FRESCO",P]:
    line(ax[0],M["sla"],m,"energy"); line(ax[1],M["sla"],m,"success")
for a,x,y in ((ax[0],"energy penalty per failure (J)\n(a)","energy (J)"),(ax[1],"energy penalty per failure (J)\n(b)","task-success rate (%)")): a.set_xlabel(x); a.set_ylabel(y)
legend(fig,ax[0],5); plt.tight_layout(rect=[0,0,1,0.91]); plt.savefig("results/figures/fig_penalty.png",dpi=300); plt.close()
print("ok")
