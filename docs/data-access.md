# Data access

`results/heldout/` contains the derived records behind every number in the README:
per-arm summaries, per-seed gate calculations, and all 149 paired request records.
`scripts/summarize_public_results.py` and `scripts/plot_heldout.py` read only these.

The raw run archives (full request traces and server logs) are not public; they are
available on request. The held-out archive is `results.tar.gz` with SHA-256

`43cbdaaf4aa3071110293171de81f958517810f85526c2e5e8b78dadad553ee1`

To re-audit it, place the archive and its `.sha256` file in
`evidence/heldout-20261014a/`, verify the checksum, extract into `extracted/` in that
directory, and run:

```bash
PYTHONPATH=. python scripts/audit_heldout_snapshot.py
```

This re-checks the frozen source and config hashes, that every arm is complete, trace
integrity, the per-seed thresholds and the paired fairness records. The other
`scripts/audit_*_snapshot.py` tools do the same for earlier runs and need their own
archives.
