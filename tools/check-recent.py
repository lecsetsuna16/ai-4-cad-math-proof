"""Run the published R15–23 checks in a disposable copy, without network access."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

CHECKS = Path(__file__).resolve().parents[1] / "checks"
# Large standard output streams (e.g. coefficient arrays) are captured, not
# compared as logs. For generated CSV files we compare against the repository.
SUITES = {
    15: ["Check-15.mjs", "Test-15.mjs"],
    16: ["Check-16.mjs", "Test-16.mjs"],
    17: ["CheckNet-17.mjs", "Test-17.mjs"],
    18: ["Audit-18.mjs", "Independent-18.mjs"],
    19: ["Audit-19.mjs", "Independent-19.mjs"],
    20: ["Audit20.py", "Opposite20.py", "Lower20.py", "Ring20.py"],
    21: ["Check21.py", "Covers21.py", "Replay21.py", "Summary21.py", "N15audit21.py", "Compare21.py"],
    22: ["Test22.py", "Review22.py"],
    23: ["Test23.py", "Review23.py", "Cross23.py"],
}

def run(tmp, name, full):
    node = name.endswith(".mjs")
    args = ["node", name] if node else [sys.executable, "-E", "-X", "utf8", "-B", name]
    if full and name == "Check21.py":
        args.append("--full")
    print("Running", name, flush=True)
    out = subprocess.run(args, cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if out.returncode:
        sys.stderr.buffer.write(out.stdout[-3000:] + out.stderr[-3000:])
        raise SystemExit(out.returncode)
    if name == "Test22.py":
        assert b"PASS reproducible tables and certificates 16" in out.stdout
    if name == "Review22.py":
        assert b"PASS R22 review, 1064 additional alternatives" in out.stdout
    if name == "Test23.py":
        assert b"PASS all 9 regenerated files, 9 receiver decisions" in out.stdout
    if name == "Review23.py":
        assert b"PASS 798 alternatives, 3990 history replays" in out.stdout
    if name == "Cross23.py":
        assert b"PASS R23 upper leaves and lower witness rows 195 45" in out.stdout
    if name in ("Test-17.mjs", "Independent-18.mjs"):
        reference = "Arc-17.json" if name == "Test-17.mjs" else "Independent-18.json"
        assert json.loads(out.stdout) == json.loads((CHECKS / reference).read_text("utf-8-sig")), reference
    print("PASS", name, flush=True)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("rounds", nargs="*", type=int, help="round numbers, default 15 through 23")
    ap.add_argument("--full", action="store_true", help="also score every R21 candidate address")
    args = ap.parse_args()
    if not __debug__ or sys.version_info < (3, 11):
        ap.error("Use Python 3.11+ with assertions enabled.")
    rounds = args.rounds or list(SUITES)
    if not all(r in SUITES for r in rounds):
        ap.error("Choose rounds 15 through 23.")
    with tempfile.TemporaryDirectory(prefix="cad-replay-") as d:
        tmp = Path(d)
        for p in CHECKS.iterdir():
            if p.is_file():
                shutil.copyfile(p, tmp / p.name)
        for r in rounds:
            for script in SUITES[r]:
                run(tmp, script, args.full)
        for name in ("NullSummary-21.csv", "Menu-21.csv", "Diverge-21.csv",
                     "Status-21.csv", "Exploratory-21.csv", "Route-21.csv", "Supplement-21.csv"):
            if 21 in rounds:
                assert (tmp / name).read_text("utf-8-sig") == (CHECKS / name).read_text("utf-8-sig"), name
        print("PASS rounds", *rounds)

if __name__ == "__main__":
    main()
