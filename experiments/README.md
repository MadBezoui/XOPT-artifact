# XOPT computational workspace

The guide to this artifact is the root [README](../README.en.md), also available [in French](../README.md). Run every command from the repository root, not from this folder.

The default check validates the saved records against their fingerprints and then runs all the test suites:

```bash
PYTHON_BIN="$PWD/.venv/bin/python" bash experiments/scripts/reproduce.sh --no-pdf
```

Each suite can also run on its own:

```bash
python3 -m unittest discover -s experiments/test -p 'test_*.py' -v
julia --startup-file=no --project=experiments experiments/test/runtests.jl
julia --startup-file=no --project=experiments experiments/test/robustness.jl
julia --startup-file=no --project=experiments experiments/test/literature_reference.jl
julia --startup-file=no --project=experiments experiments/test/anytime.jl
julia --startup-file=no --project=experiments experiments/test/levers.jl
julia --startup-file=no --project=experiments experiments/test/uc.jl
julia --startup-file=no --project=experiments experiments/test/corrections_20261024.jl
julia --startup-file=no --project=experiments experiments/test/coordinate_cost_regression.jl
```

A passing suite tests the code as it is now. It does not rerun the studies, which the root README explains how to do.

See [the license scope](LICENSING.md) and [the MIT license](LICENSE).
