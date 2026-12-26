"""Recomputes the numbers quoted in Section V from results/*.json and checks that each one appears in the manuscript.
Usage: python3 code/audit.py manuscript.tex"""
import json,sys,re,numpy as np
L=lambda f: json.load(open(f"results/{f}.json"))
M,W,WT,S,R,T=(L(f) for f in("main","sweeps","weights","scale","robust","trace")); F=L("facts"); P="PRISM-GreedyRepair"
tex=re.sub(r"\s+"," ",open(sys.argv[1]).read()).replace("{,}",",")
mu=lambda d,k: float(np.nanmean([r[k] for r in d.values()])); b=M["main"]["base"]; bad=0; n=0
def c(name,val,fmt,near):
    """near: a phrase of the text; the formatted value must occur within 260 characters of it."""
    global bad,n; s=format(val,fmt); n+=1
    ok=any(re.search(r"(?<![\d.,])"+re.escape(s)+r"(?![\d]|,\d|\.\d)",tex[max(0,m.start()-260):m.end()+260]) for m in re.finditer(re.escape(near),tex))
    if not ok: bad+=1; print("CHECK",name,s,"near",near)
red=lambda a,b_: 100*(1-a/b_); E=lambda B,m:mu(B[m],"energy"); LAT=lambda B,m:mu(B[m],"latency"); SU=lambda B,m:mu(B[m],"success"); CO=lambda B,m:mu(B[m],"confirm")
q="Table~\\ref{tab:main} reports"
c("E",E(b,P),",.0f",q); c("vF",red(E(b,P),E(b,"FRESCO")),".1f",q); c("vE",red(E(b,P),E(b,"EEDTO")),".1f",q); c("L",LAT(b,P),",.0f",q)
q="latency of 1,317 s"; c("LP",red(LAT(b,P),LAT(b,"Peng")),".1f",q); c("LE",red(LAT(b,P),LAT(b,"EEDTO")),".1f",q); c("SC",SU(b,"Cao"),".1f",q); c("SF",SU(b,"FRESCO"),".1f",q)
q="is not the lowest. Cao confirms"; c("CC",CO(b,"Cao"),".1f",q); c("nC",mu(b["Cao"],"n_off"),".1f",q); c("nP",mu(b[P],"n_off"),".1f",q)
for m in (P,"FRESCO"):
    for v in F["main"][m]["energy"]["ci"]: c("ci",v,",.0f","95\\% confidence interval of the energy")
assert all(F["main"][m][k]["p"]<1e-3 and abs(F["main"][m][k]["r"])>=0.98 for m in ("EEDTO","Valitabar","Peng","Cao","FRESCO") for k in("energy","latency","success","confirm"))
q="controllers without the filter"; c("LR",-red(E(b,"Lyap-Rep"),E(b,P)),".1f",q); c("LL",-red(E(b,"Lyap-LastOutcome"),E(b,P)),".1f",q); c("O",E(b,"Oracle"),".0f",q); c("Ov",red(E(b,"Oracle"),E(b,P)),".1f",q)
c("viol",mu(b[P],"viol"),".3f","deadline-violation share"); c("violE",mu(b["EEDTO"],"viol"),".3f","only method that exceeds")
gap=E(b,"Peng")-E(b,P); gnp=mu(b["Peng"],"energy_np")-mu(b[P],"energy_np"); q="PRISM saves against Peng"; c("gap",gap,".0f",q); c("pen",100*(1-gnp/gap),".0f",q); c("npen",100*gnp/gap,".0f",q)
for m in (P,"Peng","FRESCO","Valitabar"): c("np "+m,mu(b[m],"energy_np"),",.0f","the same runs give")
PUB=["EEDTO","Valitabar","Peng","Cao","FRESCO"]; best=lambda B,k:min(mu(B[m],k) for m in PUB)
for k,q in(("energy","lowest energy at every penalty"),("latency","lowest energy at every penalty")):
    v=[red(mu(B[P],k),best(B,k)) for B in M["sla"].values()]; c("min"+k,min(v),".1f",q); c("max"+k,max(v),".1f",q)
B=M["sla"]["0"]; q="Without any penalty it uses"; c("p0",E(B,P),".0f",q); c("p0P",E(B,"Peng"),".0f",q); c("s0",SU(B,P),".1f","At zero penalty"); c("s0F",SU(B,"FRESCO"),".1f","At zero penalty"); c("s0E",SU(B,"EEDTO"),".1f","At zero penalty")
assert all(SU(M["sla"][k],P)>max(SU(M["sla"][k],m) for m in PUB) for k in("500","800","1200","1800")) and not SU(M["sla"]["200"],P)>SU(M["sla"]["200"],"EEDTO")
q="stationary failure probability raises"; c("npE",-red(E(b,"No prediction"),E(b,P)),".1f",q); c("npL",-red(LAT(b,"No prediction"),LAT(b,P)),".1f",q); c("st",-red(E(b,"Static placement"),E(b,P)),".1f","static placement, selected")
c("c10",CO(b,"No blockchain control"),".1f","A fixed interval of 10 s"); assert all(set(r["deltas"])=={"5.0"} for r in b[P].values())
B=R["badnode"]; c("bad",E(B["2"],P),",.0f","in its healthy state"); c("badP",E(B["base"],"Peng"),",.0f","in its healthy state")
f=WT["floor"]; fl=WT["floor_long"]; q="removes the mismatch"; c("f1",SU(f["1000|0.985"],P),".2f",q); c("f2",SU(fl["1000|0.985"],P),".2f",q); q="is not met within these"; c("f3",E(f["1000|0.985"],P),",.0f",q); c("f4",E(f["1|0.985"],P),",.0f",q); c("f5",SU(f["1000|0.99"],P),".2f",q); c("f6",SU(fl["1000|0.99"],P),".2f",q); c("f7",E(f["1000|0.99"],P),",.0f",q)
B=W["failsweep"]; q="grows from 949 J"; c("s05",E(B["0.5"],P),",.0f",q); c("s15",E(B["1.5"],P),",.0f",q); q="against FRESCO at scale 0.5"; c("a",red(E(B["0.5"],P),E(B["0.5"],"FRESCO")),".1f",q); c("b",red(E(B["1.5"],P),E(B["1.5"],"Peng")),".1f",q)
q="The saving of prediction grows"; c("p1",red(E(B["0.5"],P),E(B["0.5"],"No prediction")),".1f",q); c("p2",red(E(B["1.5"],P),E(B["1.5"],"No prediction")),".1f",q)
for m in("Peng","Cao",P): c("su",SU(B["0.5"],m),".1f","At scale 0.5, Peng")
B=W["persistence"]; q="degraded phase at a fixed"; c("l4",red(E(B["4"],P),E(B["4"],"No prediction")),".1f",q); c("l.5",red(E(B["0.5"],P),E(B["0.5"],"No prediction")),".1f",q); c("lF",E(B["0.5"],"FRESCO"),",.0f",q); c("lP",E(B["0.5"],P),",.0f",q)
C=R["commission"]; v=[k for k in C if k!="250"]; q="slots of data, the energy"; c("ce",min(E(C[k],P) for k in v),",.0f",q); c("cE",max(E(C[k],P) for k in v),",.0f",q); c("cs",min(SU(C[k],P) for k in v),".1f",q); c("cS",max(SU(C[k],P) for k in v),".1f",q); c("c250",SU(C["250"],P),".1f","With 250 slots")
B=[W[e][k][P] for e in("misspec_pB","misspec_g","misspec_gh") for k in("0.75","1.25")]; q="Within $\\pm25\\%$"
for k,ff in(("energy",",.0f"),("success",".1f")): c("m",min(mu(x,k) for x in B),ff,q); c("m",max(mu(x,k) for x in B),ff,q)
c("ms",SU(W["misspec_pB"]["0.5"],P),".1f","Half of the true"); c("mg",E(W["misspec_g"]["2.0"],P),",.0f","Half of the true")
v=[E(B,P) for B in R["drift"].values()]; q="oscillates by up to"; c("d",min(v),",.0f",q); c("D",max(v),",.0f",q)
B=R["corr"]; q="Failures shared by all nodes are harder"; c("k5",E(B["0.5"],P),",.0f",q); c("k1",E(B["1.0"],P),",.0f",q); c("k1F",E(B["1.0"],"FRESCO"),",.0f",q); c("ks",red(E(B["1.0"],P),E(B["1.0"],"No prediction")),".1f","saving of prediction then falls")
B=W["bandwidth"]; q="lowest energy and latency throughout"; c("bw",red(E(B["0.5"],P),E(B["0.5"],"Peng")),".1f",q); c("bw2",red(E(B["2.0"],P),E(B["2.0"],"Peng")),".1f",q); c("bs",SU(B["2.0"],P),".1f",q); c("bC",SU(B["2.0"],"Cao"),".1f",q)
B=W["burst"]["0.4"]; q="bursts that cover"; c("bu",E(B,P),",.0f",q); c("bi",-red(E(B,P),E(b,P)),".1f",q); c("bv",red(E(B,P),E(B,"Peng")),".1f",q)
D=S["dagN_scaledB"]; q="for 10 to 100 tasks, by"; v=[red(E(D[N],P),E(D[N],"Peng")) for N in D]; c("dg",min(v),".1f",q); c("dG",max(v),".1f",q); ms=lambda N,m:mu(D[N][m],"makespan"); c("m20",red(ms("20",P),ms("20","Peng")),".1f",q); c("m100",red(ms("100",P),ms("100","Peng")),".1f",q)
q="For 10 tasks Valitabar finishes"; c("v",ms("10","Valitabar"),",.0f",q); c("v",ms("10",P),",.0f",q); c("v",ms("50","EEDTO"),",.0f",q); c("v",ms("50",P),",.0f",q)
B=S["dagN"]; q="With the bound kept at"; c("u",-red(E(B["50"],P),E(B["50"],"Peng")),".1f",q); c("u",-red(E(B["100"],P),E(B["100"],"Peng")),".1f",q)
v=[red(E(B_,P),E(B_,"Peng")) for B_ in S["dagK"].values()]; q="With 20 tasks and 3 to 20"; c("K",min(v),".1f",q); c("K",max(v),".1f",q)
for G in("1","2","8"): c("G"+G,red(E(S["gateways"][G],P),best(S["gateways"][G],"energy")),".1f","energy lead over the best baseline")
B=T["trace"]; q="Table~\\ref{tab:trace} gives"; c("t",E(B,P),".0f",q)
for m in("FRESCO","Cao","Peng"): c("t"+m,red(E(B,P),E(B,m)),".1f",q)
c("tl",red(LAT(B,P),LAT(B,"FRESCO")),".1f",q); q="PRISM does not lead in success"; c("ts",SU(B,P),".1f",q); c("tP",SU(B,"Peng"),".1f",q); c("tc",CO(B,"Cao"),".1f",q); c("tp",CO(B,P),".1f",q)
q="Without the penalty term, PRISM uses"; c("tn",mu(B[P],"energy_np"),".0f",q); c("tnF",red(mu(B[P],"energy_np"),mu(B["FRESCO"],"energy_np")),".1f",q); c("tx",E(T["trace_nopen"],"Peng"),".0f",q); c("ty",E(T["trace_nopen"],P),".0f",q)

for m in(P,"FRESCO"):
    for v in F["trace"][m]["energy"]["ci"]: c("tci",v,",.0f","775, 802")
assert all(F["dag"][N]["Peng"]["energy"]["p"]<1e-3 for N in F["dag"]) and all(F["dag"][N]["Peng"]["makespan"]["p"]<1e-3 for N in("20","100"))
q="of the variant without it, and"; c("tv",red(E(B,P),E(B,"No prediction")),".1f",q); c("to",-red(E(B,P),E(B,"Oracle")),".1f",q); c("sy",E(T["synthetic"],P),".0f",q); c("no",E(T["trace_nominal"],P),",.0f","gains require a fitted filter")
B=W["validators"]["25"]; q="instead of 4 validators"; c("v25",CO(B,P),".1f",q); c("v25",E(B,P),",.0f",q); c("v25",CO(B,"Cao"),".1f",q)
B=WT["bmax_long"]; q="the reported delay can be compared"; c("b12",CO(W["bmax"]["12"],P),".1f",q); c("b12",CO(B["12"],P),".1f",q); c("b10",CO(W["bmax"]["10"],P),".1f",q); c("b10",CO(B["10"],P),".1f",q)
D=L("nep"); a,g=D["nep"],D["nep_google"]; q="With the synthetic failures of"
c("n1",E(a,P),",.0f",q); c("n2",red(E(a,P),E(a,"Peng")),".1f",q); c("n3",red(LAT(a,P),LAT(a,"Peng")),".1f",q); c("n4",SU(a,P),".1f",q); c("n5",SU(a,"Cao"),".1f","against 97.2")
q="Google failure timing is used as well"; c("n6",E(g,P),",.0f",q); c("n7",E(g,"Peng"),",.0f",q); c("n8",SU(g,P),".1f","is the highest. Prediction"); q="energy in the first case"; c("n9",red(E(a,P),E(a,"No prediction")),".1f",q); c("n10",red(E(g,P),E(g,"No prediction")),".1f",q); c("n11",D["info"]["mean_active"],".1f","tasks are active")
print(n,"numbers checked,",bad,"to check")
