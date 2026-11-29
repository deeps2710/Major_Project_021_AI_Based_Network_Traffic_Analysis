# NetSentinels standing project instructions

Work in this existing repository. Preserve unrelated changes and historical evidence.
Follow the user's current phase scope; do not advance into another phase automatically.

Continue on `codex/phase-1-cleanup`, preserving completed phases and unrelated work.
The user's latest instruction overrides the former automatic-main integration policy:
push project changes ONLY to `codex/phase-1-cleanup`. The user will manually merge into
main. Do not push to main, create/merge pull requests, or require completed phases to
be on main before continuing. Never reset or discard work to switch branches.

After each successfully completed phase, verify implementation and outputs, review Git
status/diffs, stage relevant code, actual metrics, figures and documentation, then commit
and push only to `codex/phase-1-cleanup`. Verify the remote branch contains the commit
and provide its hash and repository link for the user's manual integration into main.
The user authorizes branch-only commits and pushes without repeated confirmation.

Use commit email `deepshikhrani297@gmail.com`. Verify push success and report commit hash,
branch and GitHub repository link. Never force-push, rewrite history, discard existing
work or overwrite unrelated changes. Report merge conflicts or authentication failures.

Exclude credentials, environments, caches and large model artifacts from Git. The user
explicitly requested the eight CICIDS2017 raw CSVs in `data/raw/` and the four Phase 2
processed artifacts in `data/processed/phase2/` be pushed; track only those dataset
files through Git LFS, with hashes from the saved dataset manifest. Preserve useful
compact experimental evidence. Keep large per-record prediction outputs locally with
hashes and reproducible generation code where practical.

Preserve readable training/evaluation logs, predictions, hyperparameters, thresholds,
loss histories and 300-DPI figures separately for every experiment. Never overwrite
previous experimental evidence. Keep figure source tables and commands to redisplay
results/regenerate images without retraining. The user has completed the report, paper
and screenshot collection and explicitly authorized removing both screenshot guides
and the obsolete legacy dashboard, environment lock, baseline trainer and loader.
Do not recreate those guides. Preserve actual screenshots and current research evidence;
removed historical files remain recoverable through Git history.
