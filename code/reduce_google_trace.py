"""Reduces the Google ClusterData2011_2 machine-event table to per-machine down slots.

Input : machine_events/part-00000-of-00001.csv.gz from the public bucket clusterdata-2011-2
        (347,211 bytes, MD5 f2db36613e6480e653eaa25b9e23eebf,
         SHA-256 fc44b8d2b33a96a261382488789855be7a0ce338888c99930ff45cb592249664).
Output: traces/google2011_machine_down_slots_eval80.txt and the fitted (g, h).
The file shipped in traces/ was produced by the same steps; this script must print
checksum 357132 and 80 machines.
Usage : python3 reduce_google_trace.py path/to/part-00000-of-00001.csv.gz"""
import gzip, sys
SLOT = 1800
ids, down, per, tmax = {}, {}, {}, 0.0
for ln in gzip.open(sys.argv[1], "rt"):
    p = ln.rstrip("\n").split(",")
    if len(p) < 3 or p[0] == "":
        continue
    t, mid, ty = float(p[0]) / 1e6, p[1], p[2]
    k = ids.setdefault(mid, len(ids)); tmax = max(tmax, t)
    if ty == "1":
        down[k] = t                                   # REMOVE
    elif ty == "0" and k in down:
        per.setdefault(k, []).append((down.pop(k), t))   # ADD after a removal
for k, t in down.items():
    per.setdefault(k, []).append((t, tmax))           # still removed at the end of the trace
T = int(tmax // SLOT)
sel = sorted(k for k, v in per.items() if len(v) >= 5)   # machines with at least five removals
def seq(k):
    b = [0] * T
    for a, e in per[k]:
        for s in range(int(a // SLOT), min(T - 1, int(e // SLOT)) + 1):
            b[s] = 1
    return b
seqs = [seq(k) for k in sel]
fit, ev = seqs[0::2], seqs[1::2]
gb = g = bg = bb = 0
for b in fit:
    for i in range(1, T):
        if b[i - 1] == 0:
            g += 1; gb += b[i]
        else:
            bb += 1; bg += 1 - b[i]
out, cs = [], 0
for b in ev:
    r, i = [], 0
    while i < T:
        if b[i]:
            j = i
            while j < T and b[j]:
                j += 1
            r.append(f"{i}:{j - i}"); cs += i + (j - i); i = j
        else:
            i += 1
    out.append(",".join(r))
open("traces/google2011_machine_down_slots_eval80.txt", "w").write(";".join(out) + "\n")
print("machines", len(ids), "selected", len(sel), "eval", len(ev), "slots", T, "checksum", cs, "g", gb / g, "h", bg / bb)
