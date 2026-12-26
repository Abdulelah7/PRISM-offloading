"""Shares of the selected block intervals and slot costs of the interval study (results/interval.json)."""
import json,numpy as np
from collections import Counter
D=json.load(open('results/interval.json'))["interval"]
P="PRISM-GreedyRepair"
A=lambda k,q:np.array([D[k][P][str(s)][q] for s in range(1,31)])
for load in("constant","varying"):
  for N in(20,50):
    for nv in(4,13,25):
      b=f"{load}|{N}|{nv}|"
      c=Counter()
      for s in range(1,31): c.update(D[b+"chosen"][P][str(s)]["deltas"])
      tot=sum(c.values()); sh={k:round(100*v/tot,1) for k,v in sorted(c.items(),key=lambda x:float(x[0]))}
      r={l:(round(A(b+l,"cost").mean(),1),round(A(b+l,"confirm").mean(),1),round(A(b+l,"energy").mean())) for l in("chosen","fixed5","fixed10","fixed20","fixed40")}
      best=min((l for l in r if l!="chosen"),key=lambda l:r[l][0]); d=A(b+"chosen","cost")/A(b+best,"cost")-1; d5=A(b+"chosen","cost")/A(b+"fixed5","cost")-1
      print(load,N,nv,sh,r,"best",best,"vs best %.3f%% vs 5s %.3f%%"%(100*(r["chosen"][0]/r[best][0]-1),100*(r["chosen"][0]/r["fixed5"][0]-1)))
