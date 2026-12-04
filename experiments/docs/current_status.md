# Status of version 1.0.4

Version 1.0.4 is the artifact of the paper "Constraint generation for temporal counterfactuals in mixed-integer planning". It adds the figure script of the paper and rewrites the documentation. Records, inputs, tests and the existing scripts are those of version 1.0.3. The dated protocols in this folder are kept as they were written.

The 43 record files in `experiments/results/`, with 2,668 records, are the evidence of the original studies. `experiments/provenance/frozen_manifest.json` fingerprints the code that produced them, and `experiments/provenance/objects/` keeps a copy of that code. This snapshot was taken after the studies. It identifies the code, but it does not prove that the records were made with it.

Later checks are stored apart and never overwrite the original records. `experiments/results/corrections_20261024/` holds the first corrections. Their recorded protocol fingerprint differs from the protocol file distributed with version 1.0.2. The exact protocol and the seven other source files they depend on were recovered afterwards and are kept in `experiments/provenance/corrections_20261024/`.

`experiments/results/corrections_20261028/` holds three later checks. The first is the corrected unit commitment run, with cost 0.204387890099 where the original record reports 0.252853612595. The second recomputes the 50 stability radii of the recorded witnesses. The third rebuilds a witness for each of the 94 one-coordinate interventions marked valid, whose original witnesses were not stored. A rebuilt witness shows that the recorded intervention is admissible and reaches the recorded cost. It does not prove that the intervention is optimal.

With the correction, dual cuts agree with enumeration on all 140 unit commitment references, against 139 in the original records. In the recorded runs, the enumeration references ran to completion without an enforced time limit, for up to 6,581 seconds. The current code enforces the 300-second limit passed to them.

`experiments/scripts/validate_artifact.py` checks the records, the corrections and their fingerprints, and `reproduce.sh` runs it before the tests.
