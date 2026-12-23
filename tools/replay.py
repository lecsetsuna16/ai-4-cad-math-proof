"""Run the R24–38 mathematical checks in temporary directories using Python 3.11+."""
import argparse
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ROUNDS = range(24, 39)
PROOF_FILES = {31: ['Bridge31.lean',
      'Even31.lean',
      'Glued30.lean',
      'Path31.lean',
      'Prices31.lean',
      'Robust31.lean'],
 32: ['Even31.lean',
      'Glued30.lean',
      'Joint32.lean',
      'Opposed32.lean',
      'Path31.lean',
      'Robust31.lean',
      'Threshold32.lean'],
 33: ['Cracks33.lean', 'Even31.lean', 'Group33.lean', 'Image33.lean', 'Select33.lean'],
 34: ['Blocks34.lean',
      'Cost34.lean',
      'Even31.lean',
      'Gap34.lean',
      'Group33.lean',
      'Prior34.lean',
      'Select33.lean'],
 35: ['Cost34.lean', 'Cut35.lean', 'Even31.lean', 'Gap34.lean', 'Ring35.lean'],
 36: ['Common36.lean', 'Critical36.lean', 'Even31.lean'],
 37: ['Bridge37.lean', 'Budget37.lean', 'Even31.lean', 'First37.lean', 'Seven37.lean'],
 38: ['Common38.lean', 'First37.lean', 'Ledger38.lean', 'Width38.lean']}


def replay(number, quick):
    if number >= 31:
        folder = ROOT / "checks" / f"r{number}"
        with tempfile.TemporaryDirectory(prefix=f"cad-r{number}-") as tmp:
            work = Path(tmp) / f"r{number}"
            shutil.copytree(folder, work)
            for name in ("Verification", "Run" if number < 34 else "Replay"):
                log = ROOT / "evidence" / f"{name}{number}.txt"
                shutil.copy2(log, work)
            for module in PROOF_FILES.get(number, []):
                shutil.copy2(ROOT / "proofs" / module, work)
            entry = ("Test" if number < 34 else "Replay") + str(number) + ".py"
            opts = ["--quick"] if quick and number in (31,32,33,38) else []
            print(f"R{number} {entry}", *opts, flush=True)
            subprocess.run([sys.executable, "-E", "-B", "-X", "utf8", entry, *opts],
                           cwd=work, check=True)
        return
    folder = "r24-25" if number in (24, 25) else f"r{number}"
    directory = ROOT / "checks" / folder
    options = []
    if quick and number != 29:
        options = ["--short" if number <= 27 else "--quick"]
    if number == 29 and not quick:
        options = ["--full"]
    with tempfile.TemporaryDirectory(prefix=f"cad-r{number}-") as tmp:
        def run(script, args=()):
            print(f"R{number} {script}", *args, flush=True)
            subprocess.run([sys.executable, "-E", "-B", "-X", "utf8",
                            str(directory / script), *args], cwd=tmp, check=True)
        run(f"Test{number}.py", options)
        if number == 30:
            run("Boundary30.py")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rounds", nargs="*", type=int, help="default 24 through 38")
    parser.add_argument("--quick", action="store_true", help="use each round's short checks")
    args = parser.parse_args()
    if sys.version_info < (3, 11) or not __debug__:
        parser.error("Use Python 3.11 or newer with assertions enabled.")
    selected = args.rounds or list(ROUNDS)
    if any(r not in ROUNDS for r in selected):
        parser.error("Choose rounds 24 through 38.")
    for number in selected:
        replay(number, args.quick)
    print("PASS", "short" if args.quick else "full", "replay for rounds", *selected)


if __name__ == "__main__":
    main()
