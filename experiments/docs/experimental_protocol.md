> Protocol addendum after scientific review: all primary experiments are rerun with lower-bound stopping and qualified solver statuses. The matched literature comparison adds 84 paired queries (168 supplementary runs); see `external_comparison.md`. Exact-arithmetic theorems are distinguished from Float64 numerical validation.

# Executed protocol

The real data are turned into semi-synthetic benchmarks, not into validated operational models.

- Retail: all positive transactions at a positive price, excluding cancellations and non-product codes, aggregated by complete week. 30 products are selected on January to March 2011 only, experiments run on April to November, and each series is normalized by its mean over the 13 calibration weeks.
- NHS: monthly Type 1 A&E attendances 2024–25, 30 complete providers selected by April volume. Evaluation starts in May, with normalization by April. The load feeds a hypothetical model of persistent staff mobilization. There is no patient waiting across months and no clinical ICU model.
- Activation costs Uniform[2,3] with MersenneTwister(seed). Quantity cost 0.25, storage 0.2 or staffing 0.5, hospital retention 0.8. Capacity is 1.4 times the maximum aggregated demand of the window. Capacity is calibrated on the full horizon: this is a deterministic benchmark, not an out-of-sample forecast.
- Foil: flip one bit of the nominal solution. The item and the period are chosen deterministically before the explanation is solved. Easy foils are never selected after the fact.
- Editable costs within ±80%. Temporal sparsity 0.01 per period, relative L1 sum and period budget. Strong margin 0.02 by default. Epsilon is additive and is not called relative.
- Methods: global CCG, multicut (at most 3 patterns per iteration), full pattern enumeration with recourse LPs for small cases. No solver from the literature is claimed to be reproduced.
- Correction: 40 runs, 2 families × 5 seeds × 2 regimes × 2 methods, I=2, T=4, 30 s per method.
- Main comparison: 120 runs, 2 families × 3 sizes × 5 seeds × 2 regimes × 2 methods, sizes (1,4), (2,6), (3,8), 15 s per method.
- Sensitivity: 72 runs, 2 families × 4 seeds × budgets K={1,2,6} × regimes weak, epsilon=.1 and strong gamma=.1, 15 s.
- Scale: 36 runs, 2 families × sizes (5,8), (5,11), (10,11) × 3 seeds × 2 regimes, 20 s.
- Capacities: 16 runs, 2 families × 4 seeds × 2 regimes. The menu holds the nominal capacity and a 25% increase in each of the six periods, K=3, total limit 30 s.
- Precompilation and warmup are excluded. Model building and all subproblem times are included. The independent validation oracle is excluded and reported separately. HiGHS uses one thread. The job order is permuted with seed 20261016. The machine is shared, and the absence of repeated timings is stated.
- Timeouts, infeasible and uncertified statuses are kept. Mean times over certified runs come with their denominator, and paired statistics are computed only on an explicit intersection. Aggregation is descriptive, with no misleading iid test on windows that share data.
- The programs stop and record an unknown or time-limit status. They never turn a solver failure into an infeasibility certificate.

Executed extensions: 12 long retail horizons (5,24) and (10,32), 24 two-literal foils, 108 one-coordinate baselines and 50 stability radii. The baseline and the radii are analyzed separately from the 320 main runs. The initial warmup uses the weak mode, so some branch compilations may remain in the first strong timings.
