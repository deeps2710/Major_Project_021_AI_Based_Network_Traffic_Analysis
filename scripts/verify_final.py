"""Run final read-only experiment audits into an immutable Phase 6 evidence directory."""
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from time import perf_counter

from src.paths import ROOT


def main():
    started = datetime.now(timezone.utc)
    target = ROOT / "results/final" / started.strftime("%Y%m%dT%H%M%S%fZ")
    target.mkdir(parents=True, exist_ok=False)
    # Audits must reuse these artifacts; never trigger StandardData's recovery fit.
    for file in ["models/preprocessing/unseen_attack_phase4.joblib", "results/unseen_attack/preprocessing_verification.json"]:
        if not (ROOT / file).is_file():
            raise FileNotFoundError(f"Restore the existing artifact before final verification: {file}")
    steps = [
        ("dataset", ["scripts.verify_dataset", "--check-raw"]),
        ("standard_individual", ["scripts.verify_individual", "--all-scores", "--output", str(target / "standard_individual.json")]),
        ("heldout_individual", ["scripts.verify_individual", "--experiment", "unseen_attack", "--all-scores", "--output", str(target / "heldout_individual.json")]),
        ("hybrid_and_selection", ["scripts.verify_phase4", "--output", str(target / "hybrid_and_selection.json")]),
        ("functional_tests", ["unittest", "discover", "-s", "tests", "-v"]),
    ]
    report = {"started_at_utc": started.isoformat(), "scope": "Saved experiments and final functionality; no detector training", "steps": []}
    env = dict(os.environ, PYTHONUTF8="1")
    for name, args in steps:
        command = [sys.executable, "-u", "-m", *args]
        begin = perf_counter()
        print(f"START {name}", flush=True)
        with (target / f"{name}_log.txt").open("w", encoding="utf-8") as log:
            log.write("Command: python -u -m " + " ".join(args).replace(str(ROOT), "<repository>") + "\n")
            log.flush()
            process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
            for line in process.stdout:
                log.write(line)
                log.flush()
                print(line, end="", flush=True)
            code = process.wait()
        report["steps"].append({"name": name, "exit_code": code, "seconds": perf_counter() - begin, "log": f"{name}_log.txt"})
        report["status"] = "running" if code == 0 else "failed"
        (target / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        if code:
            raise SystemExit(f"Final audit failed: {name}. Saved log: {target.relative_to(ROOT)}/{name}_log.txt")
    report["status"] = "passed"
    report["completed_at_utc"] = datetime.now(timezone.utc).isoformat()
    (target / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (ROOT / "results/final/LATEST.json").write_text(json.dumps({"run": target.relative_to(ROOT).as_posix()}, indent=2) + "\n", encoding="utf-8")
    print("PASS final audits:", target.relative_to(ROOT), flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
