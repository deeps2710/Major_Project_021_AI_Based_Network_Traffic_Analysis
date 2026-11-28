# NetSentinels standing project instructions

Work in this existing repository. Preserve unrelated changes and historical evidence.
Follow the user's current phase scope; do not advance into another phase automatically.

Start every remaining phase from the latest fetched main branch. Before starting the
next phase, verify that remote main contains all completed phase changes. Preserve
existing work when updating the checkout; never reset or discard it to switch branches.

After each successfully completed phase, verify implementation and outputs, review Git
status/diffs, stage relevant code, actual metrics, figures and documentation, then commit
and push. If using a separate branch, automatically create a pull request targeting main
and merge it after successful verification when GitHub permissions and branch protection
allow. Verify the resulting remote main, then update the local checkout for the next phase.
Do not leave completed phases only on separate branches. If merging is unavailable,
report the pull request link and the exact action required; do not bypass protection.
The user authorizes these operations without repeated confirmation for all remaining phases.

Use commit email `deepshikhrani297@gmail.com`. Verify push success and report commit hash,
branch and GitHub repository link. Never force-push, rewrite history, discard existing
work or overwrite unrelated changes. Report merge conflicts or authentication failures.

Exclude credentials, environments, caches, raw/large processed datasets and large model
artifacts from Git. Preserve useful compact experimental evidence. Keep large per-record
outputs locally with hashes and reproducible generation code where practical.

Preserve readable training/evaluation logs, predictions, hyperparameters, thresholds,
loss histories and 300-DPI figures separately for every experiment. Never overwrite
previous experimental evidence. Keep figure source tables and commands to redisplay
results/regenerate images without retraining. Update report_assets/SCREENSHOT_GUIDE.md
throughout all phases. The user will collect screenshots after Phase 6; do not require
intermediate screenshots. The final guide must include number/title, command/path/page,
expected output, suggested filename/caption, report chapter and essential/optional status.
