"""Run the R24–30 mathematical checks in temporary directories using Python 3.11+."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ROUNDS = range(24, 31)


def replay(number, quick):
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
    parser.add_argument("rounds", nargs="*", type=int, help="default 24 through 30")
    parser.add_argument("--quick", action="store_true", help="use each round's short checks")
    args = parser.parse_args()
    if sys.version_info < (3, 11) or not __debug__:
        parser.error("Use Python 3.11 or newer with assertions enabled.")
    selected = args.rounds or list(ROUNDS)
    if any(r not in ROUNDS for r in selected):
        parser.error("Choose rounds 24 through 30.")
    for number in selected:
        replay(number, args.quick)
    print("PASS", "short" if args.quick else "full", "replay for rounds", *selected)


if __name__ == "__main__":
    main()
