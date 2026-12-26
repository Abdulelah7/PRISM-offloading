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
| `code/run_all.py` | Main comparison, penalty study, ablation, sensitivity, robustness, scalability, and interval studies |
| `code/run_trace.py` | Trace-driven failure timing (Google cluster trace) |
| `code/run_nep.py`, `code/reduce_nep_trace.awk` | Demand and background load from the NEP edge trace (Xu et al., IMC 2021) |
| `code/run_solver.py` | `base`: exhaustive-search check and solver timing; `tight`: gaps when node capacity binds, against a mixed-integer program |
| `code/estimate.py` | Baum-Welch estimation of the filter parameters from probe outcomes |
| `code/reduce_google_trace.py` | Reduces the Google machine-event table to per-machine down slots |
| `code/analyze.py` | Statistics (bootstrap intervals, Wilcoxon tests with Holm correction, effect sizes) and figures |
| `code/interval_table.py` | Selected block intervals and slot costs of the interval study |
| `code/audit.py` | Recomputes the numbers quoted in the paper from the per-seed results |
| `results/*.json` | Per-seed outputs, one file per part of `run_all.py`, plus trace, NEP, and solver results |
| `results/facts.json`, `results/figures/` | Statistics and figures written by `analyze.py` |
| `results/dag_workloads.json` | The generated task graphs |
| `traces/` | The Google trace used for failure timing |

## Reproducing the results

Run from the folder that contains `code/`, `results/`, and `traces/`:

```
python3 code/run_all.py             # or one part: main, sweeps, weights, scale, robust, interval
python3 code/reduce_google_trace.py traces/google_clusterdata2011_machine_events.csv.gz
python3 code/run_trace.py
python3 code/run_nep.py              # needs the NEP trace, see Traces
python3 code/run_solver.py tight
python3 code/run_solver.py base     # run alone, since it measures time
python3 code/analyze.py
python3 code/interval_table.py
python3 code/audit.py manuscript.tex
```

The full set takes about 30 minutes on 4 cores. All runs are deterministic for a given seed,
except the measured solver times.

## Experimental design

- Each run has 240 warm-up slots and 960 evaluation slots with seeds 1–30. The weight study, the
  gateway study, and runs of 6,000 slots or more use seeds 1–10. The task-graph, node-count,
  interval, and gateway studies use 480 evaluation slots.
- All compared methods select the block interval with one common rule. `base_delta="fixed"`
  restores one assigned interval per baseline (`main_fixed` in `results/main.json`).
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

The six published schemes (EEDTO, Valitabar, Hosseinpour, Peng, Cao, FRESCO) are implemented as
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

In the Google study, only the failure timing is taken from the trace. The per-state failure
probabilities, the workload, and the ledger are modeled.

The NEP trace (Xu et al., "From Cloud to Edge: A First Look at Public Edge Platforms," IMC 2021)
may not be redistributed, so neither the trace nor the per-site series are included. Download it
from https://github.com/xumengwei/EdgeWorkloadsTraces and follow the steps at the top of
`code/run_nep.py`. The task sizes and the failure probabilities in that study remain modeled.

## Citation

If you use this code, please cite the paper named above.

## License

The code is released under the MIT License (see `LICENSE`). The Google trace files keep
their CC-BY 4.0 license.
