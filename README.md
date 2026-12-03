# PRISM — simulator, data, and results

Code and data for the paper "PRISM: Predictive Reliability, Integrity, and Service-Aware
Blockchain-Constrained Offloading for IoT–Edge–Cloud Computing" (A. Alwabel).

PRISM is an online task-offloading controller for blockchain-enabled IoT–edge–cloud systems.
It predicts the next-slot failure probability of each node with a two-state Bayesian filter,
feeds it into a Lyapunov controller with deadline, reliability, and confirmation constraints,
and selects task placements and the blockchain block interval jointly.

## Requirements

Python 3.13, NumPy 2.5, SciPy 1.18, Matplotlib 3.11. No other dependencies.

## Layout

| Path | Contents |
|---|---|
| `code/prism_sim.py` | Simulator: environment, PRISM-Exact, PRISM-GreedyRepair, the compared methods, and the ablation variants |
| `code/run_revision.py`, `code/run_revision2.py` | Main comparison, ablation, and all sensitivity and scalability studies |
| `code/run_solver.py` | Exhaustive-search checks of both solvers and solver timing |
| `code/run_trace2.py` | Trace-driven failure timing (Google cluster trace) |
| `code/reduce_google_trace.py` | Reduces the Google machine-event table to per-machine down slots |
| `code/run_extra.py` | Unmodeled unreliable node, and reliability floors with and without constraint scaling |
| `code/analyze_revision.py` | Statistics, tables, and figures |
| `code/audit.py` | Recomputes the numbers quoted in the paper from the per-seed results |
| `results/*_per_seed.json` | Per-seed outputs of every run |
| `results/revision_tables.md` | All result tables |
| `results/revision_stats.json` | Means, standard deviations, bootstrap confidence intervals, Wilcoxon tests, effect sizes |
| `results/solver_checks.json` | Solver optimality gaps and run times |
| `results/dag_workloads.json` | The generated task graphs |
| `results/figures_revised/` | Figures of the paper |
| `traces/` | The Google trace used for failure timing |

## Reproducing the results

Run from the folder that contains `code/`, `results/`, and `traces/`:

```
python3 code/run_revision.py        # about 15 minutes on 2 cores
python3 code/run_revision2.py       # about 5 minutes
python3 code/run_solver.py          # about 2 minutes
python3 code/reduce_google_trace.py traces/google_clusterdata2011_machine_events.csv.gz
python3 code/run_trace2.py          # about 5 minutes
python3 code/run_extra.py           # about 10 minutes
python3 code/analyze_revision.py
python3 code/audit.py
```

All runs are deterministic for a given seed.

## Experimental design

- Each run has 240 warm-up slots and 960 evaluation slots. Seeds 1–30 are used, except the
  weight study (seeds 1–10) and the task-graph, node-count, and gateway studies (seeds 1–10,
  480 evaluation slots). Long-horizon runs use 6,000 slots and seeds 1–10.
- Within a seed, all methods face the same node-state trajectories, bandwidth series, and
  failure draws, so comparisons are paired.
- All parameters are in `DEFAULT_CFG` at the top of `code/prism_sim.py` and in the parameter
  table of the paper.
- The bandwidth range and the cost weights λ_E, λ_T, and λ_B were selected by a grid search on
  calibration seeds (101–103) that are not used in the evaluation. The search minimized the
  distance to reference values from an earlier version of the study, so these parameters were
  chosen with knowledge of the outcome. The weight-sensitivity study in the paper shows how
  the comparison changes with the weights.

## Compared methods

The five published schemes (EEDTO, Valitabar, Hosseinpour, Peng, Cao) are implemented as
adaptations of their decision principles to the common system model. They are not
reproductions of the original code, and the learning baseline ("Cao") is a tabular
Q-learning stand-in. Their decision rules are documented in the class docstrings of
`prism_sim.py` and in the paper. `Lyap-Rep`, `Lyap-LastOutcome`, and `Oracle` are variants
of the PRISM controller with a different failure estimate.

## Traces

| File | Source |
|---|---|
| `traces/google_clusterdata2011_machine_events.csv.gz` | Google ClusterData2011_2, `machine_events/part-00000-of-00001.csv.gz` in the public bucket `clusterdata-2011-2` (347,211 bytes, MD5 `f2db36613e6480e653eaa25b9e23eebf`) |
| `traces/google2011_machine_down_slots_eval80.txt` | Output of `reduce_google_trace.py`: run-length-encoded down slots (30-minute slots) of the 80 replayed machines |

The Google cluster data are © Google and are redistributed here unchanged under the
[CC-BY 4.0 license](https://creativecommons.org/licenses/by/4.0/), as stated at
https://github.com/google/cluster-data.

Only the failure timing is taken from the trace. The per-state failure probabilities,
the workload, and the ledger are modeled.

## Citation

If you use this code, please cite the paper named above.

## License

The code is released under the MIT License (see `LICENSE`). The Google trace files keep
their CC-BY 4.0 license.
