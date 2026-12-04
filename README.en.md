# XOPT: constraint generation for temporal counterfactuals in mixed-integer planning

This repository holds the code, data and computational records of the paper "Constraint generation for temporal counterfactuals in mixed-integer planning" by Madani Bezoui. It is version 1.0.4 of the research artifact, archived on Zenodo under the concept DOI [10.5281/zenodo.23458561](https://doi.org/10.5281/zenodo.23458561). A French version of this guide is in [README.md](README.md).

XOPT looks for the cheapest bounded changes of costs and capacities that make a preferred property of a plan optimal, in planning models with binary activations and continuous recourse. Budgets limit how many parameters and how many periods an explanation may edit.

## Contents

| Location | Contents |
|---|---|
| `experiments/src/` | Julia models, oracles and methods: constraint generation with dual and trajectory cuts, capacity menus, the stability radius, recourse levers, unit commitment and the enumeration references |
| `experiments/scripts/` | Study drivers, parallel launchers, analysis scripts, the figure script and the validators |
| `experiments/test/` | Eight Julia test suites and the Python tests |
| `experiments/results/` | The records of every study (43 JSONL files, 2,668 records) and the summaries derived from them |
| `experiments/results/corrections_20261024/` and `corrections_20261028/` | Later checks, kept apart from the original records |
| `experiments/provenance/` | Fingerprints and copies of the code that produced the records |
| `experiments/docs/` | Dated study protocols and the [current status](experiments/docs/current_status.md) |
| `data/` | UCI Online Retail and NHS England inputs, processed series and checksums |
| `experiments/data/pglib_uc/` | PGLib-UC unit commitment cases |

`uc.jl` is the unit commitment code used in the paper, and `uc2.jl` holds exploratory variants that the paper does not use. `literature_cg.jl` reimplements the method of Engelhardt et al. with the models and solver of this repository. It is not the authors' own software.

## Setup

The code needs Julia 1.11 with the lockfile `experiments/Manifest.toml`, and Python 3.11 with the versions pinned in `experiments/requirements.txt`. The solver HiGHS comes with the Julia environment and needs no license.

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r experiments/requirements.txt
```

Run every command from the repository root. `JULIA_BIN` and `PYTHON_BIN` can point to other executables, including paths with spaces.

## Checking the saved results

```bash
PYTHON_BIN="$PWD/.venv/bin/python" bash experiments/scripts/reproduce.sh --no-pdf
```

This command checks the saved records and inputs against their recorded fingerprints, installs the Julia environment and runs the test suites. It stops at the first record or input that does not match, and it rewrites nothing. It does not rerun the studies.

## Rerunning the studies

```bash
XOPT_RESULTS_DIR=/tmp/xopt-rerun XOPT_WORKERS=2 \
  PYTHON_BIN="$PWD/.venv/bin/python" \
  bash experiments/scripts/reproduce.sh --recompute --no-pdf
```

`XOPT_RESULTS_DIR` must be a new or empty directory outside `experiments/results/`, so that new records never overwrite the published ones. `XOPT_WORKERS` sets how many runs execute at once, two by default. A complete rerun takes many hours. Timings depend on the machine and its load, so runs that stop at a time limit may end differently. This command does not compute stability radii, and it does not repeat the six timing repairs of Study 1.

| Study in the paper | Driver | Records in `experiments/results/` | Analysis |
|---|---|---|---|
| Primary study, 320 runs | `run_experiments.jl` with the profiles `correctness`, `main`, `sensitivity`, `scale`, `long`, `multifoil` and `capacity` | files named after the profiles | `analyze.py` |
| External comparison, 168 runs | `run_external_reference.jl` | `external_reference` | `analyze_external.py` |
| One-coordinate baseline, 108 runs | `run_single_lever.jl` | `single_lever` | `analyze.py` and `analyze_audit.py` |
| Study 1, 256 runs | `run_revision.jl` with `extended`, `compound` and `capacity_stress`, then `run_timing_repairs.jl` | `revision_*` | `analyze_revision.py` |
| Study 2, 1,216 runs | `launch_workers.py audit`, which runs `run_audit.jl` | `audit_*` | `analyze_audit.py` |
| Study 3, 40 + 210 runs | `launch_workers.py levers`, which runs `run_levers.jl` | `levers_enum_*` and `levers_bench_*` | `analyze_levers.py` |
| Study 4, 140 + 160 runs | `launch_workers.py uc`, which runs `run_uc.jl` | `uc_enum_*` and `uc_bench_*` | `analyze_uc.py` |
| Stability radii, 50 witnesses | `run_robustness.jl` | `robustness` and `corrections_20261028/` | `analyze.py` |

The analysis scripts compute the numbers reported in the text and the tables, and write the tables to `article/tables/`. `experiments/scripts/paper_figures.py` then draws the figures of the paper from the same records into `article/figures/paper/`. It uses Arial when the font is installed and the default font of matplotlib otherwise.

## Reading the results

The retail and hospital demands are observed, but their costs, capacities and foils are constructed. The NHS series are workload profiles, not patient records. The unit commitment model is a ten-unit, single-bus subset of a test system, and the marginal-cost levers require dispatch without ramps.

A record marked `SOLVER_VALIDATED` passed the numerical acceptance rule of the paper, with floating-point tolerances. `FEASIBLE_*` keeps an admissible explanation whose optimality was not established. `TIME_LIMIT` marks a run stopped by its time limit, which may keep a reported incumbent and never proves infeasibility. `SOLVER_INFEASIBLE` is the solver's conclusion that no explanation exists within the allowed edits. No exact rational certificate is produced.

In Studies 3 and 4, enumeration serves only as a correctness reference. In the recorded runs it always ran to completion, because the 300-second limit passed to it was not enforced inside the enumeration at the time. Forty-one of the 140 unit commitment references took longer than 300 seconds, up to 6,581 seconds. The current code enforces that limit, so a rerun stops these references at 300 seconds and records them as unresolved. Their timings are never compared with those of constraint generation.

One unit commitment run with dual cuts reported the cost 0.2529 where the optimum is 0.2044. Its record is kept as it was, and the corrected run is stored separately in `corrections_20261028/`. The paper reports both.

## Versions, citation and license

Version 1.0.4 adds the figure script and rewrites the documentation. Records, inputs, tests and the existing scripts are those of version 1.0.3. Each version keeps its own DOI on Zenodo: [1.0.3](https://doi.org/10.5281/zenodo.24294154), [1.0.2](https://doi.org/10.5281/zenodo.23627564) and [1.0.1](https://doi.org/10.5281/zenodo.23472314). The concept DOI always resolves to the latest version. To cite the artifact, use [CITATION.cff](CITATION.cff).

The code is under the [MIT license](experiments/LICENSE). Data and dependencies keep their own licenses, listed in [LICENSING.md](experiments/LICENSING.md). The manuscript sources are not part of the artifact.
