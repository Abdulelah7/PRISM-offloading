"""Every simulation of the paper except the trace-driven and solver studies.
Usage: python3 code/run_all.py [part]   (parts: main, sweeps, weights, scale, robust, interval)"""
import json, itertools, sys, time
from multiprocessing import Pool
import numpy as np
from prism_sim import *
from estimate import commission
S30=list(range(1,31)); S10=list(range(1,11))
DAGS={N:make_dag(N) for N in (10,20,50,100)}
PUB=["EEDTO","Valitabar","Peng","Cao","FRESCO"]; P="PRISM-GreedyRepair"
def task(a):
    exp,key,m,kw,seed=a; kw=dict(kw); G=kw.pop("_G",None); L=kw.pop("_commission",None)
    if L: kw["filt_params"]=commission(cfg_with(**kw),L,seed)
    cfg=cfg_with(**kw)
    return exp,key,m,seed,(run(ALL[m],cfg,seed) if G is None else run_multi(ALL[m],cfg,seed,G))
def specs(part):
    S=[]; A=lambda e,k,m,kw,seeds: S.extend((e,str(k),m,kw,s) for s in seeds); b=DEFAULT_CFG
    if part=="main":
        for m in ALL: A("main","base",m,{},S30)
        for m in PUB: A("main_fixed","base",m,dict(base_delta="fixed"),S30)
        for k in (0,200,500,800,1200,1800):
            for m in PUB+[P,"No prediction"]: A("sla",k,m,dict(kappa_e=float(k),kappa_t=k*800/1200),S30)
    if part=="sweeps":
        pred=PUB+[P,"No prediction","Lyap-Rep","Lyap-LastOutcome","Oracle"]
        for sc in (0.5,0.75,1.0,1.25,1.5):
            for m in pred: A("failsweep",sc,m,dict(pB_scale=sc),S30)
        for c in (0.5,1,2,4):
            kw=dict(g_mec=[x/c for x in b["g_mec"]],h_mec=[x/c for x in b["h_mec"]],g_mcc=b["g_mcc"]/c,h_mcc=b["h_mcc"]/c)
            for m in pred: A("persistence",c,m,kw,S30)
        for sc in (0.5,0.75,1.0,1.25,1.5,2.0):
            A("misspec_pB",sc,P,dict(filt_pB_scale=sc),S30); A("misspec_g",sc,P,dict(filt_g_scale=sc),S30)
            A("misspec_gh",sc,P,dict(filt_g_scale=sc,filt_h_scale=sc),S30)
        for sc in (0.5,0.75,1.0,1.5,2.0):
            kw=dict(bw_mec=tuple(x*sc for x in b["bw_mec"]),bw_mcc=tuple(x*sc for x in b["bw_mcc"]))
            for m in PUB+[P]: A("bandwidth",sc,m,kw,S30)
        for bf in (0.0,0.1,0.2,0.4):
            for m in PUB+[P]: A("burst",bf,m,dict(burst_frac=bf),S30)
        for nv in (4,7,10,13,16,25):
            for m in PUB+[P,"No blockchain control"]: A("validators",nv,m,dict(n_val=nv),S30)
        for B in (10,12,15,20,30,40): A("bmax",B,P,dict(Bmax=float(B)),S30)
        for V in (1,5,10,20,40,80,160): A("vsweep",V,P,dict(V=float(V)),S30)
        for wr in (0,2,50,200,500): A("wr_correct",wr,P,dict(w_r=float(wr)),S30)
        for rm in (0.90,0.95,0.97,0.98,0.99):
            for m in (P,"No reliability queue"): A("rmin",rm,m,dict(Rmin=rm),S30)
    if part=="weights":
        for le,lt in itertools.product([1,2,4],[0.25,1,2,4,6]):
            for m in PUB+[P]: A("weights",f"{le}|{lt}",m,dict(lam_E=float(le),lam_T=float(lt)),S10)
        for V in (1,5,20,80): A("v_binding",V,P,dict(V=float(V),Bmax=12.0,slots=6000),S10)
        for B in (10,12): A("bmax_long",B,P,dict(Bmax=float(B),slots=6000),S10)
        for rm in (0.985,0.99):
            A("floor","1|%s"%rm,P,dict(Rmin=rm,slots=6000),S10); A("floor","1000|%s"%rm,P,dict(Rmin=rm,qr_scale=1e3,slots=6000),S10)
            A("floor_long","1000|%s"%rm,P,dict(Rmin=rm,qr_scale=1e3,slots=24000),S10)
    if part=="scale":
        for N,dg in DAGS.items():
            for e,B in (("dagN",20.0),("dagN_scaledB",4.0*N)):
                for m in PUB+[P,"No prediction"]: A(e,N,m,dict(dg,f_mec=[2.0,3.0,4.0],cap_mec=220.0*N,slots=480,Bmax=B),S30)
        for K in (3,5,10,20):
            for m in PUB+[P]: A("dagK",K,m,dict(DAGS[20],K=K,f_mec=[2.0,3.0,4.0],cap_mec=220.0*20*3/K,slots=480),S30)
        for G in (1,2,4,8):
            for m in PUB+[P]: A("gateways",G,m,dict(_G=G,slots=480),S10)
    if part=="robust":
        four=["Peng","Cao","FRESCO",P,"No prediction","Oracle"]
        for c in (0,0.25,0.5,0.75,1.0):
            for m in four: A("corr",c,m,dict(corr=c),S30)
        for per in (60,480):
            for a in (0.5,1.0):
                for m in four: A("drift",f"{per}|{a}",m,dict(drift_amp=a,drift_period=per),S30)
        for L in (250,500,1000,2000,5000): A("commission",L,P,dict(_commission=L),S30)
        bad=dict(pG_mec=[0.02,0.02,0.30],filt_pG_mec=0.02)
        for wr in (0,2,100): A("badnode",wr,P,dict(bad,w_r=float(wr)),S30)
        for m in ("Peng","Cao","FRESCO"): A("badnode","base",m,bad,S30)
    if part=="interval":
        for nv in (4,13,25):
            for N in (20,50):
                base=dict(DAGS[N],f_mec=[2.0,3.0,4.0],cap_mec=220.0*N,slots=480,Bmax=4.0*N,n_val=nv)
                for load in ("constant","varying"):
                    for lab,D in [("chosen",[5.0,10.0,20.0,40.0])]+[(f"fixed{int(d)}",[d]) for d in (5.0,10.0,20.0,40.0)]:
                        for s in S30:
                            kw=dict(base,D=D)
                            if load=="varying":   # persistent random task count between N/10 and N
                                r=np.random.default_rng(3000+s); lo=max(1,N//10); cur=int(r.integers(lo,N+1)); a=[]
                                for t in range(720):
                                    if r.random()<0.1: cur=int(r.integers(lo,N+1))
                                    a.append(cur)
                                kw["active"]=a
                            S.append(("interval",f"{load}|{N}|{nv}|{lab}",P,kw,s))
    return S
if __name__=="__main__":
    for part in (sys.argv[1:] or ["main","sweeps","weights","scale","robust","interval"]):
        t0=time.time(); sp=specs(part)
        with Pool() as p: res=p.map(task,sp,chunksize=4)
        out={}
        for e,k,m,s,r in res: out.setdefault(e,{}).setdefault(k,{}).setdefault(m,{})[s]=r
        json.dump(out,open(f"results/{part}.json","w")); print(part,len(sp),"runs",round(time.time()-t0),"s",flush=True)
