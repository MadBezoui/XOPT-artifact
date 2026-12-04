# XOPT version 1.0.4

Version 1.0.4 adds `experiments/scripts/paper_figures.py`, which draws the figures of the paper from the records, and rewrites the README files, the status note and the citation file. It also adds `experiments/results/uc_rerun_20261204/`, the 160 unit commitment benchmark runs of Study 4 repeated on 4 December 2026 with the final code and six workers. Every run keeps its status, the validated explanations keep their cost exactly, and only the run times change. The times of the paper's unit commitment table come from these records. Every record, input, test and existing script of version 1.0.3 is unchanged.

The concept DOI [10.5281/zenodo.24841115](https://doi.org/10.5281/zenodo.24841115) resolves to the latest version of this repository, and version 1.0.4 has the DOI [10.5281/zenodo.24841116](https://doi.org/10.5281/zenodo.24841116). Earlier versions were archived under the concept DOI [10.5281/zenodo.23458561](https://doi.org/10.5281/zenodo.23458561), with version DOIs [1.0.3](https://doi.org/10.5281/zenodo.24294154), [1.0.2](https://doi.org/10.5281/zenodo.23627564) and [1.0.1](https://doi.org/10.5281/zenodo.23472314).

The release is built from the explicit list of files in `experiments/docs/publication_allowlist.json`, and `experiments/scripts/validate_publication.py` inspects the tree and the archive before publication. Manuscript sources are not published.

The original code is under the MIT license. Data and dependencies keep their own licenses, described in [LICENSING.md](LICENSING.md). Version 1.0.0 included CE4IO v1.1 under AGPL-3.0-only. Later versions removed it, which does not withdraw copies downloaded earlier.
