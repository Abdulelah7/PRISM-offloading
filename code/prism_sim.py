"""
PRISM simulator.

Discrete-time simulator for "PRISM: Predictive Reliability, Integrity, and
Service-Aware Blockchain-Constrained Offloading for IoT-Edge-Cloud Computing".
It implements the system model, PRISM-Exact (Algorithm 1), PRISM-GreedyRepair
(Algorithm 2), the compared methods, and the ablation variants. DEFAULT_CFG
holds the base scenario listed in the parameter table of the paper.

All methods in one seed see the same environment (common random numbers):
node-state trajectories, bandwidth series, and the uniform draws that decide
whether an offload fails.
"""
import math
import time
import copy
import numpy as np

# ----------------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------------
DEFAULT_CFG = dict(
    # --- workload (base scenario, from EEDTO) ---
    omega=[300.0, 100.0, 20.0, 1000.0, 200.0],      # Gcycles
    data_kb=[10.0, 20.0, 4.0, 100.0, 200.0],         # KB
    # --- locations: 0 = local, 1..K = MEC, K+1 = MCC ---
    K=3,
    f_local=0.5, f_mec=3.0, f_mcc=5.0,                # GHz (paper)
    tau_lan=0.5e-3, tau_wan=30e-3,                     # s (paper)
    p_ex=0.9, p_idle=0.3, p_tr=1.3,                    # W (paper)
    # bandwidth AR(1), selected by grid search on calibration seeds
    bw_mec=(0.004, 0.016), bw_mcc=(0.0008, 0.004),     # Mbps (calibrated)
    rho_b=0.8,
    # --- reliability (parameter table of the paper) ---
    pG_mec=0.02, pG_mcc=0.01,
    pB_mec=[0.50, 0.55, 0.60], pB_mcc=0.25,
    g_mec=[0.06, 0.07, 0.08], g_mcc=0.06,
    h_mec=[0.35, 0.375, 0.40], h_mcc=0.40,
    pB_scale=1.0,                                       # failure-severity sweep
    kappa_t=800.0, kappa_e=1200.0,                      # SLA penalties (paper)
    # --- capacity ---
    cap_mec=1100.0, cap_mcc=1e9,                        # Gcycles per slot
    # --- blockchain ---
    c_v=2.5, D=[5.0, 10.0, 20.0, 40.0], Delta0=5.0,
    # PBFT-style permissioned consensus: n_val validators, three phases.
    # Defaults give 0.5 s consensus delay and 2.0 J per block (calibrated values).
    n_val=4, phase_delay=1.0 / 6.0, e_val=0.4, e_msg=0.025,
    # --- constraints (paper) ---
    Bmax=20.0, Rmin=0.90, rho=0.2,
    # deadline per task = theta * local execution time
    deadline_theta=1.0,
    # --- controller ---
    V=20.0, lam_R=6.0, w_r=2.0, w0=15.0, P_max=3,       # paper
    lam_E=2.0, lam_T=4.0, lam_B=40.0,                   # selected by grid search on calibration seeds
    alpha=0.9, nu=0.98, R0=0.8,                         # reputation
    p_thr=0.3,                                          # greedy repair threshold
    # --- fixed block intervals of the compared methods ---
    delta_eedto=20.0, delta_hoss=10.0, delta_peng=20.0, delta_cao=10.0,
    delta_noabc=10.0,
    # --- run length (paper) ---
    warmup=240, slots=960,
    # --- extensions (defaults reproduce the base scenario) ---
    dag=None,                    # list of predecessor lists; None = star workload
    burst_frac=0.0, burst_cap=0.3, burst_stay=0.7,   # background-load bursts on MEC capacity
    filt_g_scale=1.0, filt_h_scale=1.0, filt_pB_scale=1.0,   # filter misspecification
    qr_scale=1.0,                # scaling of the reliability constraint (1 = unscaled)
    filt_pG_mec=None,            # healthy failure probability the filter assumes (None = true value)
    trace_state=None,            # 0/1 failure-prone indicator per slot taken from a trace
    base_delta="cost",           # interval of the compared methods: "cost" = min lam_E*E^bc + lam_B*T^bc, "fixed" = delta_* above
    corr=0.0,                    # share of slots in which all nodes use one common transition draw
    drift_amp=0.0, drift_period=480,   # g_l(t) = g_l (1 + drift_amp sin(2 pi t / drift_period))
    filt_params=None,            # dict(g,h,pB,pG) of per-location arrays used by the filter instead of the true values
    load_trace=None,             # background CPU share of the MEC nodes per slot, one sequence per site
    active=None,                 # number of tasks active in each slot (first n tasks); None = all
)


def make_nodes(cfg):
    K = cfg["K"]
    def rep(x, n):
        if isinstance(x, (list, tuple)):
            return [x[i % len(x)] for i in range(n)]
        return [x] * n
    f = [cfg["f_local"]] + rep(cfg["f_mec"], K) + [cfg["f_mcc"]]
    tau = [0.0] + [cfg["tau_lan"]] * K + [cfg["tau_wan"]]
    pB = [0.0] + rep(cfg["pB_mec"], K) + [cfg["pB_mcc"]]
    pB = [min(1.0, p * cfg["pB_scale"]) for p in pB]
    pG = [0.0] + rep(cfg["pG_mec"], K) + [cfg["pG_mcc"]]
    g = [0.0] + rep(cfg["g_mec"], K) + [cfg["g_mcc"]]
    h = [1.0] + rep(cfg["h_mec"], K) + [cfg["h_mcc"]]
    bw = [(1e9, 1e9)] + [cfg["bw_mec"]] * K + [cfg["bw_mcc"]]
    cap = [1e12] + rep(cfg["cap_mec"], K) + [cfg["cap_mcc"]]
    return dict(M=K + 2, f=np.array(f), tau=np.array(tau), pB=np.array(pB),
                pG=np.array(pG), g=np.array(g), h=np.array(h), bw=bw,
                cap=np.array(cap))


# ----------------------------------------------------------------------------
# Environment (common random numbers per seed)
# ----------------------------------------------------------------------------
class Environment:
    def __init__(self, cfg, seed, N=None, omega=None, data=None):
        self.cfg = cfg
        nodes = make_nodes(cfg)
        self.__dict__.update(nodes)
        rng = np.random.default_rng(seed)
        self.omega = np.array(omega if omega is not None else cfg["omega"], float)
        self.data = np.array(data if data is not None else cfg["data_kb"], float)
        self.N = len(self.omega)
        Tt = cfg["warmup"] + cfg["slots"]
        self.T = Tt
        M = self.M
        # hidden two-state chains, start from stationary
        st = np.zeros((Tt, M), dtype=bool)          # True = degraded
        pi = np.where(self.g + self.h > 0, self.g / (self.g + self.h), 0.0)
        cur = rng.random(M) < pi
        cur[0] = False
        u = rng.random((Tt, M))
        if cfg.get("corr", 0.0) > 0:        # a shared uniform keeps every node's own chain exact
            rc = np.random.default_rng(seed + 9191)
            shared = rc.random(Tt) < cfg["corr"]
            u = np.where(shared[:, None], rc.random(Tt)[:, None], u)
        amp, per = cfg.get("drift_amp", 0.0), cfg.get("drift_period", 480)
        for t in range(Tt):
            # transition at the start of each slot
            gt = self.g * (1 + amp * math.sin(2 * math.pi * t / per)) if amp else self.g
            nxt = np.where(cur, u[t] >= self.h, u[t] < gt)
            nxt[0] = False
            cur = nxt
            st[t] = cur
        tr = cfg.get("trace_state")
        if tr is not None:      # trace-driven failure timing: replay with a random offset per node
            r3 = np.random.default_rng(seed + 4242)
            many = isinstance(tr[0], (list, tuple, np.ndarray))   # one sequence per real machine
            for l in range(1, M):
                b = np.asarray(tr[int(r3.integers(len(tr)))] if many else tr, dtype=bool)
                off = int(r3.integers(len(b)))
                st[:, l] = b[(off + np.arange(Tt)) % len(b)]
        self.state = st
        self.pfail = np.where(st, self.pB[None, :], self.pG[None, :])
        # failure draws per (slot, task, location)
        self.ufail = rng.random((Tt, self.N, M))
        # bandwidth AR(1), Mbps
        bw = np.zeros((Tt, M))
        lo = np.array([b[0] for b in self.bw]); hi = np.array([b[1] for b in self.bw])
        prev = rng.uniform(lo, hi)
        eps = rng.uniform(lo, hi, size=(Tt, M))
        rb = cfg["rho_b"]
        for t in range(Tt):
            prev = np.clip(rb * prev + (1 - rb) * eps[t], lo, hi)
            bw[t] = prev
        self.bwt = bw
        self.deadline = cfg["deadline_theta"] * self.omega / self.f[0]
        self.dag = cfg.get("dag")
        self.cap0 = self.cap.copy()
        self.cap_t = None
        if cfg.get("burst_frac", 0.0) > 0:        # separate stream: base scenario unchanged
            r2 = np.random.default_rng(seed + 7777)
            pb, stay = cfg["burst_frac"], cfg["burst_stay"]
            enter = pb * (1 - stay) / max(1 - pb, 1e-9)
            b = r2.random(M) < pb
            ct = np.tile(self.cap, (Tt, 1))
            for t in range(Tt):
                u2 = r2.random(M)
                b = np.where(b, u2 < stay, u2 < enter)
                ct[t, 1:-1] = np.where(b[1:-1], self.cap[1:-1] * cfg["burst_cap"], self.cap[1:-1])
            self.cap_t = ct
        lt = cfg.get("load_trace")
        if lt is not None:                        # capacity left by the background load of a real edge site
            r4 = np.random.default_rng(seed + 5151)
            ct = np.tile(self.cap, (Tt, 1))
            for l in range(1, M - 1):
                b = np.asarray(lt[int(r4.integers(len(lt)))], float)
                off = int(r4.integers(len(b)))
                ct[:, l] = self.cap[l] * (1 - b[(off + np.arange(Tt)) % len(b)])
            self.cap_t = ct


# ----------------------------------------------------------------------------
# Cost primitives
# ----------------------------------------------------------------------------
def nominal_time_energy(env, bw_hat):
    """Per-task, per-location nominal (no-failure) time and device energy."""
    cfg = env.cfg
    N, M = env.N, env.M
    texe = env.omega[:, None] / env.f[None, :] + env.tau[None, :]
    ttr = np.zeros((N, M))
    ttr[:, 1:] = (env.data[:, None] * 8e-3) / bw_hat[None, 1:]   # KB -> Mb
    t = texe + ttr
    e = np.empty((N, M))
    e[:, 0] = cfg["p_ex"] * env.omega / env.f[0]
    e[:, 1:] = cfg["p_idle"] * texe[:, 1:] + cfg["p_tr"] * ttr[:, 1:]
    return t, e


def recovery(env, cfg):
    trec = env.omega / env.f[0] + cfg["kappa_t"]
    erec = cfg["p_ex"] * env.omega / env.f[0] + cfg["kappa_e"]
    return trec, erec


def e_block(cfg):
    """Energy per committed block: validator signing/verification plus O(n_val^2) messages."""
    nv = cfg["n_val"]
    return nv * cfg["e_val"] + nv * nv * cfg["e_msg"]


def t_cons(cfg):
    """Three-phase (pre-prepare, prepare, commit) consensus delay; grows with quorum size."""
    return 3.0 * cfg["phase_delay"] * cfg["n_val"] / 4.0


def ebc(cfg, n, Delta):
    if n <= 0:
        return 0.0
    return e_block(cfg) * math.ceil(n / max(Delta / cfg["Delta0"], 1.0))


def tbc(cfg, n, Delta):
    return Delta + t_cons(cfg) + cfg["c_v"] * n


# ----------------------------------------------------------------------------
# Controllers
# ----------------------------------------------------------------------------
class Base:
    name = "base"
    uses_prediction = False

    def __init__(self, env, cfg):
        self.env, self.cfg = env, cfg
        M = env.M
        self.beta = np.where(env.g + env.h > 0, env.g / (env.g + env.h), 0.0)
        self.R = np.full(M, cfg["R0"]); self.R[0] = 1.0
        self.QT = self.QR = self.QB = 0.0
        self.last_bw = np.array([(b[0] + b[1]) / 2 for b in env.bw])
        self.n_prev = 0
        self.solve_time = 0.0
        self.fg = np.clip(env.g * cfg["filt_g_scale"], 0, 1)
        self.fh = np.clip(env.h * cfg["filt_h_scale"], 0, 1); self.fh[0] = 1.0
        self.fpB = np.clip(env.pB * cfg["filt_pB_scale"], 0, 1)
        self.fpG = env.pG.copy()
        if cfg.get("filt_pG_mec") is not None:
            self.fpG[1:-1] = cfg["filt_pG_mec"]
        fp = cfg.get("filt_params")
        if fp is not None:
            self.fg, self.fh, self.fpB, self.fpG = (np.asarray(fp[k], float).copy() for k in ("g", "h", "pB", "pG"))
        self.beta = np.where(self.fg + self.fh > 0, self.fg / (self.fg + self.fh), 0.0)
        # model-free last-outcome predictor: counts [node, last outcome] -> (fails, uses)
        self.lo_cnt = np.zeros((M, 2, 2)); self.lo_last = np.zeros(M, dtype=int)

    # --- estimators --------------------------------------------------------
    def predict(self):
        env = self.env
        bh = self.beta * (1 - self.fh) + (1 - self.beta) * self.fg
        bh[0] = 0.0
        self.beta_hat = bh
        p = bh * self.fpB + (1 - bh) * self.fpG
        p[0] = 0.0
        return p

    def update_belief(self, outcomes):
        env = self.env
        if not hasattr(self, "beta_hat"):
            self.predict()
        b = self.beta_hat.copy()
        for l, (nf, ns) in outcomes.items():
            if l == 0:
                continue
            lb = self.fpB[l] ** nf * (1 - self.fpB[l]) ** ns
            lg = self.fpG[l] ** nf * (1 - self.fpG[l]) ** ns
            den = b[l] * lb + (1 - b[l]) * lg
            if den > 0:
                b[l] = b[l] * lb / den
        self.beta = b

    def update_rep(self, outcomes):
        cfg = self.cfg
        for l in range(1, self.env.M):
            if l in outcomes:
                nf, ns = outcomes[l]
                o = ns / (nf + ns)          # aggregation: fraction of verified successes
                self.R[l] = cfg["alpha"] * self.R[l] + (1 - cfg["alpha"]) * o
            else:
                self.R[l] = cfg["nu"] * self.R[l] + (1 - cfg["nu"]) * cfg["R0"]

    def feedback(self, t, x, Delta, outcomes, succ_rate, sigma, Tbc):
        cfg = self.cfg
        self.QT = max(self.QT - cfg["rho"], 0.0) + sigma
        self.QR = max(self.QR + cfg["qr_scale"] * (cfg["Rmin"] - succ_rate), 0.0)
        self.QB = max(self.QB + Tbc - cfg["Bmax"], 0.0)
        if self.uses_prediction:
            self.update_belief(outcomes)
            for l, (nf, ns) in outcomes.items():
                s0 = self.lo_last[l]
                self.lo_cnt[l, s0, 0] += nf; self.lo_cnt[l, s0, 1] += nf + ns
                self.lo_last[l] = 1 if nf > 0 else 0
        self.update_rep(outcomes)
        self.last_bw = self.env.bwt[t].copy()
        self.n_prev = int(sum(1 for l in x if l != 0))

    def interval(self, x, fixed):
        """Block interval of a compared method: the cheapest one for its record count,
        or the fixed value when base_delta = "fixed"."""
        cfg = self.cfg
        if cfg["base_delta"] == "fixed":
            return fixed
        n = sum(1 for l in x if l)
        return min(cfg["D"], key=lambda d: cfg["lam_E"] * ebc(cfg, n, d) + cfg["lam_B"] * tbc(cfg, n, d))

    @staticmethod
    def fit_capacity(env, x, order_cost):
        """Move overflowing tasks to their next-cheapest feasible location."""
        load = np.zeros(env.M)
        x = list(x)
        for v in np.argsort(-env.omega):
            l = x[v]
            if load[l] + env.omega[v] <= env.cap[l]:
                load[l] += env.omega[v]
                continue
            for l2 in np.argsort(order_cost[v]):
                if load[l2] + env.omega[v] <= env.cap[l2]:
                    x[v] = int(l2); load[l2] += env.omega[v]; break
        return x


class PRISM(Base):
    """PRISM controller; solver = 'exact' (Algorithm 1) or 'greedy' (Algorithm 2)."""
    uses_prediction = True

    def __init__(self, env, cfg, solver="exact", predict=True, abc=True,
                 reputation=True, name=None, pred_mode=None, use_qr=True):
        super().__init__(env, cfg)
        self.solver, self.use_pred, self.abc, self.use_rep = solver, predict, abc, reputation
        self.pred_mode = pred_mode or ("hmm" if predict else "stationary")
        self.use_qr = use_qr
        self.name = name or ("PRISM-Exact" if solver == "exact" else "PRISM-GreedyRepair")

    def phi(self, t):
        cfg, env = self.cfg, self.env
        p = self.predict()
        if self.pred_mode == "stationary":      # stationary failure probability
            pi = np.where(env.g + env.h > 0, env.g / (env.g + env.h), 0.0)
            p = pi * env.pB + (1 - pi) * env.pG; p[0] = 0.0
        elif self.pred_mode == "reputation":    # reactive: failure estimate = 1 - reputation
            p = 1.0 - self.R; p[0] = 0.0
        elif self.pred_mode == "oracle":        # knows the hidden state of the current slot
            p = env.pfail[t].copy(); p[0] = 0.0
        elif self.pred_mode == "lastoutcome":   # model-free conditional failure frequency
            c = self.lo_cnt[np.arange(env.M), self.lo_last]
            p = (c[:, 0] + 0.5) / (c[:, 1] + 5.0); p[0] = 0.0
        self.p_hat = p
        tn, en = nominal_time_energy(env, self.last_bw)
        trec, erec = recovery(env, cfg)
        V = cfg["V"]
        trust = cfg["w_r"] * (1 - self.R) if self.use_rep else np.zeros(env.M)
        trust = trust.copy(); trust[0] = 0.0
        # expected deadline violation probability per task/location
        viol = np.where(tn > env.deadline[:, None] + 1e-9, 1.0, p[None, :])
        viol[:, 0] = (tn[:, 0] > env.deadline + 1e-9).astype(float)
        phi = (V * (cfg["lam_E"] * en + cfg["lam_T"] * (tn + p[None, :] * trec[:, None])
                    + cfg["lam_R"] * p[None, :] * erec[:, None] / 1.0
                    + trust[None, :])
               + self.QT * viol / env.N + (cfg["qr_scale"] * self.QR if self.use_qr else 0.0) * p[None, :] / env.N)
        cap_bad = env.omega[:, None] > env.cap[None, :]
        phi[cap_bad] = np.inf
        return phi

    def psi(self, n, Delta):
        cfg = self.cfg
        T = tbc(cfg, n, Delta)
        return (cfg["V"] * (cfg["lam_E"] * ebc(cfg, n, Delta) + cfg["lam_B"] * T)
                + (self.QB + cfg["w0"]) * T)

    def deltas(self):
        return self.cfg["D"] if self.abc else [self.cfg["delta_noabc"]]

    def best_delta(self, n):
        return min(self.deltas(), key=lambda d: self.psi(n, d))

    # --- Algorithm 1 --------------------------------------------------------
    def solve_sort(self, phi):
        """Exact without capacity limits: sort by the best offloading saving, scan the count."""
        N = len(phi)
        lstar = phi[:, 1:].argmin(1) + 1
        diff = phi[np.arange(N), lstar] - phi[:, 0]
        order = np.argsort(diff, kind="stable")
        S = float(phi[:, 0].sum()); ds = diff[order].tolist()
        best, bc, bd = float("inf"), 0, self.deltas()[0]
        for c in range(N + 1):
            if c:
                S += ds[c - 1]
            for d in self.deltas():
                J = S + self.psi(c, d)
                if J < best:
                    best, bc, bd = J, c, d
        x = [0] * N
        for v in order[:bc]:
            x[v] = int(lstar[v])
        return x, bd

    # --- dynamic program over the offload count, kept for the solver study ---
    def solve_exact(self, phi):
        env = self.env
        N, M = env.N, env.M
        INF = float("inf")
        cost = [0.0] + [INF] * N
        assign = [[]] + [None] * N
        for v in range(N):                         # topological order (star)
            ncost = [INF] * (N + 1); nassign = [None] * (N + 1)
            for c in range(v + 1):
                if cost[c] == INF:
                    continue
                for l in range(M):
                    c2 = c + (1 if l else 0)
                    val = cost[c] + phi[v, l]
                    if val < ncost[c2]:
                        ncost[c2] = val; nassign[c2] = assign[c] + [l]
            cost, assign = ncost, nassign
        best, bx, bd = INF, None, None
        for c in range(N + 1):
            if cost[c] == INF:
                continue
            for d in self.deltas():
                J = cost[c] + self.psi(c, d)
                if J < best:
                    best, bx, bd = J, assign[c], d
        return bx, bd

    # --- Algorithm 2 --------------------------------------------------------
    def total_cost(self, phi, x, d):
        n = sum(1 for l in x if l)
        return sum(phi[v, l] for v, l in enumerate(x)) + self.psi(n, d)

    def solve_greedy(self, phi):
        """Algorithm 2. Every accepted move sets `accepted`, so the loop runs
        until a full pass changes nothing or P_max passes are done."""
        env, cfg = self.env, self.cfg
        N, M = env.N, env.M
        d = self.best_delta(self.n_prev)                                   # line 3
        # line 4: tasks with the largest offloading benefit choose first
        order = sorted(range(N), key=lambda v: -(phi[v, 0] - phi[v, 1:].min()))
        x = [0] * N; n = 0; load = np.zeros(M)
        for v in order:                                                     # lines 5-6
            best_l, best_c = 0, phi[v, 0]
            step = self.psi(n + 1, d) - self.psi(n, d)
            for l in range(1, M):
                if load[l] + env.omega[v] > env.cap[l]:
                    continue
                c = phi[v, l] + step
                if c < best_c:
                    best_l, best_c = l, c
            x[v] = best_l
            if best_l:
                n += 1; load[best_l] += env.omega[v]
        tn, _ = nominal_time_energy(env, self.last_bw)
        p = self.p_hat
        psi_cache = {}
        def psi(nn):             # batch term with the interval re-optimized for the count
            if nn not in psi_cache:
                psi_cache[nn] = min(self.psi(nn, dd) for dd in self.deltas())
            return psi_cache[nn]

        def gain(v, l):          # DPP-cost reduction of moving task v to l (positive = better)
            l0 = x[v]
            n2 = n + (1 if l else 0) - (1 if l0 else 0)
            return phi[v, l0] - phi[v, l] + psi(n) - psi(n2)

        def move(v, l):
            nonlocal n
            l0 = x[v]
            if l0: load[l0] -= env.omega[v]
            if l: load[l] += env.omega[v]
            n += (1 if l else 0) - (1 if l0 else 0)
            x[v] = l

        def best_move(v, cands):
            bl, bg = None, 1e-12
            for l in cands:
                if l == x[v] or (l and load[l] + env.omega[v] > env.cap[l]):
                    continue
                g_ = gain(v, l)
                if g_ > bg:
                    bl, bg = l, g_
            return bl

        allL = range(M)
        for _ in range(cfg["P_max"]):                                       # lines 7-20
            accepted = False
            for v in range(N):                                              # lines 9-10: latency repair
                if tn[v, x[v]] > env.deadline[v]:
                    l = best_move(v, allL)
                    if l is not None: move(v, l); accepted = True
            safe = [0] + sorted(range(1, M), key=lambda l: -self.R[l])
            for v in range(N):                                              # lines 11-12: reliability repair
                if x[v] and p[x[v]] > cfg["p_thr"]:
                    l = best_move(v, [l for l in safe if p[l] <= cfg["p_thr"]])
                    if l is not None: move(v, l); accepted = True
            if tbc(cfg, n, d) > cfg["Bmax"]:                                # lines 13-16: confirmation repair
                d2 = self.best_delta(n)
                if d2 != d:
                    d = d2; psi_cache.clear(); accepted = True
                while tbc(cfg, n, d) > cfg["Bmax"] and n > 0:
                    v = max((v for v in range(N) if x[v]), key=lambda v: gain(v, 0))
                    if gain(v, 0) > 1e-12:
                        move(v, 0); accepted = True
                    else:
                        break
            for v in range(N):                                              # line 17: cost refinement
                l = best_move(v, allL)
                if l is not None: move(v, l); accepted = True
            # line 18: exchange, or add/drop up to three tasks at once, so the
            # search can cross the steps that block creation puts in the batch term
            def best_off(v):
                c = [(phi[v, l], l) for l in range(1, M) if load[l] + env.omega[v] <= env.cap[l]]
                return min(c) if c else (float("inf"), 0)
            loc = sorted(((phi[v, 0] - best_off(v)[0], v) for v in range(N) if not x[v]), reverse=True)
            off = sorted((phi[v, 0] - phi[v, x[v]], v) for v in range(N) if x[v])
            best_g, plan = 1e-12, None
            for k in (1, 2, 3):
                if len(loc) >= k:
                    g_ = sum(sv for sv, _ in loc[:k]) + psi(n) - psi(n + k)
                    if g_ > best_g: best_g, plan = g_, ("add", k)
                if len(off) >= k:
                    g_ = -sum(sv for sv, _ in off[:k]) + psi(n) - psi(n - k)
                    if g_ > best_g: best_g, plan = g_, ("drop", k)
            if loc and off and loc[0][0] - off[0][0] > best_g:
                best_g, plan = loc[0][0] - off[0][0], ("swap", 1)
            if plan:
                kind, k = plan
                if kind in ("drop", "swap"):
                    for _, v in off[:k]: move(v, 0)
                if kind in ("add", "swap"):
                    for _, v in loc[:k]:
                        c_, l_ = best_off(v)
                        if l_: move(v, l_)
                accepted = True
            d2 = self.best_delta(n)                                         # line 19
            if d2 != d:
                d = d2; accepted = True
            if not accepted:
                break
        return x, d

    def decide(self, t):
        phi = self.phi(t)
        t0 = time.perf_counter()
        if self.solver == "exact":
            x, d = self.solve_sort(phi)
        elif self.solver == "dp":
            x, d = self.solve_exact(phi)
        else:
            x, d = self.solve_greedy(phi)
        x = self.fit_capacity(self.env, x, phi)
        self.solve_time += time.perf_counter() - t0
        return x, d


class StaticPlacement(PRISM):
    """Ablation: the placement is fixed once from mean bandwidth and stationary failure
    probabilities; only the block interval is chosen in every slot."""
    def __init__(self, env, cfg):
        super().__init__(env, cfg, "exact", predict=False, name="Static placement")
        self.x0 = None

    def decide(self, t):
        if self.x0 is None:
            self.x0, _ = self.solve_sort(self.phi(t))
            self.x0 = self.fit_capacity(self.env, self.x0, self.phi(t))
        n = sum(1 for l in self.x0 if l)
        return list(self.x0), self.best_delta(n)


class EEDTO(Base):
    """Lyapunov energy-delay control, whole-application decision, no reliability."""
    name = "EEDTO"

    def decide(self, t):
        env, cfg = self.env, self.cfg
        tn, en = nominal_time_energy(env, self.last_bw)
        best, bx = float("inf"), None
        for l in range(env.M):
            if env.omega.sum() > env.cap[l]:
                continue
            x = [l] * env.N
            viol = float(np.mean(tn[:, l] > env.deadline + 1e-9))
            J = cfg["V"] * (cfg["lam_E"] * en[:, l].sum() + cfg["lam_T"] * tn[:, l].sum()) \
                + self.QT * viol
            if J < best:
                best, bx = J, x
        return bx, self.interval(bx, cfg["delta_eedto"])


class PerTaskNominal(Base):
    """Per-task placement on nominal (failure-blind) energy and delay."""

    def task_costs(self):
        env, cfg = self.env, self.cfg
        tn, en = nominal_time_energy(env, self.last_bw)
        return cfg["lam_E"] * en + cfg["lam_T"] * tn

    def place(self, cost):
        env = self.env
        x = [int(np.argmin(cost[v])) for v in range(env.N)]
        return self.fit_capacity(env, x, cost)


class Valitabar(PerTaskNominal):
    """Joint offloading and block generation; no reliability state."""
    name = "Valitabar"

    def decide(self, t):
        cfg = self.cfg
        cost = self.task_costs()
        x = self.place(cost)
        n = sum(1 for l in x if l)
        d = min(cfg["D"], key=lambda d: cfg["lam_E"] * ebc(cfg, n, d) + cfg["lam_B"] * tbc(cfg, n, d))
        return x, d


class Hosseinpour(PerTaskNominal):
    """QoE-oriented placement with processing/mining separation (fixed interval)."""
    name = "Hosseinpour"

    def decide(self, t):
        x = self.place(self.task_costs())
        return x, self.interval(x, self.cfg["delta_hoss"])


class Peng(PerTaskNominal):
    """Reliability-aware placement using a reactive reputation (no prediction)."""
    name = "Peng"

    def decide(self, t):
        env, cfg = self.env, self.cfg
        tn, en = nominal_time_energy(env, self.last_bw)
        trec, erec = recovery(env, cfg)
        p = 1.0 - self.R; p[0] = 0.0
        cost = (cfg["lam_E"] * (en + p[None, :] * erec[:, None])
                + cfg["lam_T"] * (tn + p[None, :] * trec[:, None]))
        x = self.place(cost)
        return x, self.interval(x, cfg["delta_peng"])


class Fresco(PerTaskNominal):
    """FRESCO adapted to the common model (Zilic et al.).

    Kept from the source: the linear on-chain reputation R <- (1-w) R + w inc with the
    incentive inc = max((deadline - response time) / deadline, 0), its weight w = 0.3, the
    reputation threshold equal to the k-th highest score, and the placement that minimizes a
    weighted score of response time and energy among the servers that pass it, with the
    deadline as a constraint. The score uses the common weights lam_T and lam_E. Resource
    price is not part of the common model. A task with no admissible server runs locally."""
    name = "FRESCO"

    def __init__(self, env, cfg, omega_r=0.3, k=2):
        super().__init__(env, cfg)
        self.w, self.k = omega_r, k
        self.score = np.full(env.M, 1.0)        # optimistic start: every server is tried

    def decide(self, t):
        env, cfg = self.env, self.cfg
        tn, en = nominal_time_energy(env, self.last_bw)
        cost = cfg["lam_E"] * en + cfg["lam_T"] * tn
        rp = np.sort(self.score[1:])[::-1][min(self.k, env.M - 1) - 1]
        ok = self.score >= rp - 1e-12; ok[0] = True
        c = np.where(ok[None, :] & (tn <= env.deadline[:, None] + 1e-9), cost, cost + 1e9)
        c[:, 0] = cost[:, 0]
        x = self.place(c)
        return x, self.interval(x, cfg["delta_cao"])

    def observe(self, x, Tv):
        dl = self.env.deadline
        for v, l in enumerate(x):
            if l:
                inc = max((dl[v] - Tv[v]) / dl[v], 0.0)
                self.score[l] = (1 - self.w) * self.score[l] + self.w * inc


class Cao(PerTaskNominal):
    """Learning-based dependency-aware placement (tabular contextual Q-learning).

    State per (task, location) = whether the location failed the last time it
    was used; the agent learns the expected realized cost and acts epsilon-greedily.
    Trained online from slot 0, so the warm-up acts as its training phase.
    """
    name = "Cao"

    def __init__(self, env, cfg, lr=0.1, eps0=0.3, eps_min=0.02, decay=0.99):
        super().__init__(env, cfg)
        self.rng = np.random.default_rng(12345)
        tn, en = nominal_time_energy(env, self.last_bw)
        base = cfg["lam_E"] * en + cfg["lam_T"] * tn
        self.Q = np.stack([base, base], axis=2)        # [task, loc, lastfail]
        self.lastfail = np.zeros(env.M, dtype=int)
        self.lr, self.eps, self.eps_min, self.decay = lr, eps0, eps_min, decay

    def decide(self, t):
        env = self.env
        cost = self.Q[:, np.arange(env.M), self.lastfail]
        x = []
        for v in range(env.N):
            if self.rng.random() < self.eps:
                x.append(int(self.rng.integers(env.M)))
            else:
                x.append(int(np.argmin(cost[v])))
        x = self.fit_capacity(env, x, cost)
        self.eps = max(self.eps_min, self.eps * self.decay)
        self._state = self.lastfail.copy()
        return x, self.interval(x, self.cfg["delta_cao"])

    def learn(self, x, task_cost, fails):
        for v, l in enumerate(x):
            s = self._state[l]
            self.Q[v, l, s] += self.lr * (task_cost[v] - self.Q[v, l, s])
        for v, l in enumerate(x):
            if l:
                self.lastfail[l] = int(fails[v])


# ----------------------------------------------------------------------------
# Simulation loop
# ----------------------------------------------------------------------------
def run(method_factory, cfg, seed, record_trace=False):
    env = Environment(cfg, seed)
    ctl = method_factory(env, cfg)
    trec, erec = recovery(env, cfg)
    W = cfg["warmup"]
    act = cfg.get("active"); full = (env.omega, env.data, env.deadline)
    Enp = []; Tnp = []; Dcnt = {}
    E = []; Tl = []; S = []; C = []; nfail_tot = 0; ntask = 0
    succ_trace = []
    SIG = []; NOFF = []; TB = []; MK = []; QTr = []; QRr = []; QBr = []; COST = []
    for t in range(env.T):
        if env.cap_t is not None:
            env.cap = env.cap_t[t]
        if act is not None:                      # only the first act[t] tasks are present
            k = int(act[t]); env.N = k
            env.omega, env.data, env.deadline = full[0][:k], full[1][:k], full[2][:k]
            trec, erec = recovery(env, cfg)
        x, d = ctl.decide(t)
        tn, en = nominal_time_energy(env, env.bwt[t])
        fails = np.zeros(env.N, dtype=bool)
        outcomes = {}
        Tv = np.zeros(env.N); Ev = np.zeros(env.N)
        for v, l in enumerate(x):
            Tv[v] = tn[v, l]; Ev[v] = en[v, l]
            if l:
                f = env.ufail[t, v, l] < env.pfail[t, l]
                fails[v] = f
                nf, ns = outcomes.get(l, (0, 0))
                outcomes[l] = (nf + int(f), ns + int(not f))
                if f:
                    Tv[v] += trec[v]; Ev[v] += erec[v]
        n = sum(1 for l in x if l)
        Ebc = ebc(cfg, n, d); Tbc = tbc(cfg, n, d)
        Eslot = Ev.sum() + Ebc
        Tslot = Tv.sum()
        succ = 1.0 - fails.mean()
        sigma = float(np.mean(Tv > env.deadline + 1e-9))
        ctl.feedback(t, x, d, outcomes, succ, sigma, Tbc)
        if isinstance(ctl, Cao):
            task_cost = cfg["lam_E"] * Ev + cfg["lam_T"] * Tv
            ctl.learn(x, task_cost, fails)
        if isinstance(ctl, Fresco):
            ctl.observe(x, Tv)
        succ_trace.append(succ)
        if t >= W:
            E.append(Eslot); Tl.append(Tslot); S.append(succ)
            Enp.append(Eslot - cfg["kappa_e"] * fails.sum()); Tnp.append(Tslot - cfg["kappa_t"] * fails.sum())
            if n > 0:
                Dcnt[d] = Dcnt.get(d, 0) + 1
                C.append(Tbc)
            SIG.append(sigma); NOFF.append(n); TB.append(Tbc)
            QTr.append(ctl.QT); QRr.append(ctl.QR); QBr.append(ctl.QB)
            Erec = float((erec * fails).sum())
            COST.append(cfg["lam_E"] * (Eslot - Erec) + cfg["lam_T"] * Tslot
                        + cfg["lam_R"] * Erec + cfg["lam_B"] * Tbc)
            if env.dag is not None:
                done = np.zeros(env.N)
                for v in range(env.N):
                    st = 0.0
                    for u in env.dag[v]:
                        xfer = 0.0
                        if x[u] != x[v]:
                            bw_ = min(env.bwt[t][l_] for l_ in (x[u], x[v]) if l_) 
                            xfer = env.data[u] * 8e-3 / bw_
                        st = max(st, done[u] + xfer)
                    done[v] = st + Tv[v]
                MK.append(done.max())
    out = dict(energy=float(np.mean(E)), latency=float(np.mean(Tl)),
               success=100.0 * float(np.mean(S)),
               confirm=float(np.mean(C)) if C else float("nan"),
               solve_ms=1e3 * ctl.solve_time / env.T,
               viol=float(np.mean(SIG)), n_off=float(np.mean(NOFF)),
               tbc_all=float(np.mean(TB)), throughput=float(np.sum(NOFF) / max(np.sum(TB), 1e-9)),
               QT=float(np.mean(QTr)), QR=float(np.mean(QRr)), QB=float(np.mean(QBr)),
               QBmax=float(np.max(QBr)), cost=float(np.mean(COST)),
               makespan=float(np.mean(MK)) if MK else float("nan"))
    out.update(energy_np=float(np.mean(Enp)), latency_np=float(np.mean(Tnp)),
               deltas={str(k): v for k, v in sorted(Dcnt.items())})
    if record_trace:
        out["succ_trace"] = succ_trace
    return out


METHODS = {
    "EEDTO": lambda e, c: EEDTO(e, c),
    "Valitabar": lambda e, c: Valitabar(e, c),
    "Hosseinpour": lambda e, c: Hosseinpour(e, c),
    "Peng": lambda e, c: Peng(e, c),
    "Cao": lambda e, c: Cao(e, c),
    "FRESCO": lambda e, c: Fresco(e, c),
    "PRISM-GreedyRepair": lambda e, c: PRISM(e, c, "greedy"),
    "PRISM-Exact": lambda e, c: PRISM(e, c, "exact"),
}

# Additional comparison points and ablation variants
EXTRA = {
    "Lyap-Rep": lambda e, c: PRISM(e, c, "greedy", pred_mode="reputation", name="Lyap-Rep"),
    "Lyap-LastOutcome": lambda e, c: PRISM(e, c, "greedy", pred_mode="lastoutcome", name="Lyap-LastOutcome"),
    "Oracle": lambda e, c: PRISM(e, c, "greedy", pred_mode="oracle", name="Oracle"),
    "No prediction": lambda e, c: PRISM(e, c, "greedy", pred_mode="stationary", name="No prediction"),
    "No reputation": lambda e, c: PRISM(e, c, "greedy", reputation=False, name="No reputation"),
    "No blockchain control": lambda e, c: PRISM(e, c, "greedy", abc=False, name="No ABC"),
    "Static placement": lambda e, c: StaticPlacement(e, c),
    "No prediction, fixed interval": lambda e, c: PRISM(e, c, "greedy", pred_mode="stationary", abc=False, name="No pred/ABC"),
    "No reliability queue": lambda e, c: PRISM(e, c, "greedy", use_qr=False, name="No Q_R"),
}
ALL = {**METHODS, **EXTRA}


def cfg_with(**kw):
    c = copy.deepcopy(DEFAULT_CFG)
    c.update(kw)
    return c


# ----------------------------------------------------------------------------
# Extensions: random layered DAG workloads and multiple gateways
# ----------------------------------------------------------------------------
def make_dag(N, seed=2026):
    """Random layered DAG with log-uniform workloads; tasks are indexed in topological order."""
    r = np.random.default_rng(seed + N)
    L = max(2, int(round(math.sqrt(N))))
    layer = np.sort(np.concatenate([np.arange(L), r.integers(0, L, N - L)])) if N >= L else np.arange(N)
    preds = []
    for v in range(N):
        prev = [u for u in range(v) if layer[u] == layer[v] - 1]
        k = min(len(prev), int(r.integers(1, 4))) if prev else 0
        preds.append(sorted(r.choice(prev, k, replace=False).tolist()) if k else [])
    omega = np.exp(r.uniform(math.log(20), math.log(1000), N)).round(1).tolist()
    data = np.exp(r.uniform(math.log(4), math.log(200), N)).round(1).tolist()
    return dict(dag=preds, omega=omega, data_kb=data)


def run_multi(method_factory, cfg, seed, G):
    """G gateways run the same controller and share the MEC capacity of each slot.
    Node states and bandwidth are common; failure draws are per gateway.
    Gateways decide in a rotating order and see the capacity left by earlier ones."""
    envs = []
    for g in range(G):
        e = Environment(cfg, seed)
        if g:
            e.ufail = np.random.default_rng(seed * 1000 + g).random(e.ufail.shape)
        envs.append(e)
    ctls = [method_factory(e, cfg) for e in envs]
    trec, erec = recovery(envs[0], cfg)
    W = cfg["warmup"]; acc = dict(energy=[], latency=[], success=[], confirm=[], n_off=[])
    for t in range(envs[0].T):
        remaining = envs[0].cap0.copy()
        for k in range(G):
            g = (t + k) % G
            env, ctl = envs[g], ctls[g]
            env.cap = remaining.copy()
            x, d = ctl.decide(t)
            tn, en = nominal_time_energy(env, env.bwt[t])
            fails = np.zeros(env.N, dtype=bool); outcomes = {}
            Tv = np.zeros(env.N); Ev = np.zeros(env.N)
            for v, l in enumerate(x):
                Tv[v] = tn[v, l]; Ev[v] = en[v, l]
                if l:
                    remaining[l] = max(remaining[l] - env.omega[v], 0.0)
                    f = env.ufail[t, v, l] < env.pfail[t, l]; fails[v] = f
                    a, b = outcomes.get(l, (0, 0)); outcomes[l] = (a + int(f), b + int(not f))
                    if f:
                        Tv[v] += trec[v]; Ev[v] += erec[v]
            n = sum(1 for l in x if l); Tb = tbc(cfg, n, d)
            succ = 1.0 - fails.mean()
            ctl.feedback(t, x, d, outcomes, succ, float(np.mean(Tv > env.deadline + 1e-9)), Tb)
            if isinstance(ctl, Cao):
                ctl.learn(x, cfg["lam_E"] * Ev + cfg["lam_T"] * Tv, fails)
            if isinstance(ctl, Fresco):
                ctl.observe(x, Tv)
            if t >= W:
                acc["energy"].append(Ev.sum() + ebc(cfg, n, d)); acc["latency"].append(Tv.sum())
                acc["success"].append(100 * succ); acc["n_off"].append(n)
                if n: acc["confirm"].append(Tb)
    return {k: float(np.mean(v)) if v else float("nan") for k, v in acc.items()}
