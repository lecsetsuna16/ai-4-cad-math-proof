"""Run the R24–65 mathematical checks in temporary directories using Python 3.11+."""
import argparse
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ROUNDS = range(24, 66)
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


SYNTHETIC = {
    39: ("Lazy39 LazyCheck39", "Lazy39.json Ordered39.json Table38.py Price38.py Cuts38.py Leaves38.py Geometry37.py"),
    40: ("Cover40 VerifyCover40 Receiver40 Boundary40", "Jobs40.json Costs40.csv Plans40.json Trace40.json Boundary40.json"),
    41: ("Nets41 CheckNets41 Atlas41 Spline41 Ring41 AuditRing41 Stop41 Curved41 Strips41 StripCheck41 Cost41", "Surfaces41.json.gz Nets41.json Atlas41.csv Spline41.json Ring41.json Replay41.json Curved41.json.gz Strips41.json Costs41.csv"),
    42: ("Check-R41-Bridge42 RingGap42 Select42 Dual42 Build42 Replay42 Audit42 Other42 Peak42 Cover42 AuditCover42 Move42 AuditMove42 Status42 Pair42", "Plan42.json RingGap42.json Dual42.json Nets42.json Replay42.json Other42.json Peak42.json Cover42.json Move42.json Costs42.csv Pairs42.json"),
}


def recent(number, quick):
    """Use only mathematical inputs. Recreate all deterministic outputs in a fresh directory."""
    import gzip
    import json
    origin = ROOT / "checks" / f"r{number}"
    with tempfile.TemporaryDirectory(prefix=f"r{number}-math-") as tmp:
        path = Path(tmp)
        if number >= 51:
            # Only R53 and R54 require site packages. All generated data stay in tmp.
            target = path / f"r{number}"
            shutil.copytree(origin, target)
            flags = ["-E", "-B", "-X", "utf8"]
            if number <= 52:
                flags.append("-S")
            else:
                subprocess.run([sys.executable, *flags, "-c", "import numpy"], cwd=target, check=True)
            subprocess.run([sys.executable, *flags, f"Replay{number}.py"], cwd=target, check=True)
            return
        if number >= 45:
            job = f"Run{number}.py" if number <= 47 else f"Replay{number}.py"
            local = path / "checks" / f"r{number}"
            shutil.copytree(origin, local)
            if number == 47:
                (path / "proofs").mkdir()
                shutil.copyfile(ROOT / "proofs" / "Exchange47.lean", path / "proofs" / "Exchange47.lean")
            opts = ["--check" if quick else "--full"] if number <= 47 else []
            subprocess.run([sys.executable, "-E", "-B", "-S", "-X", "utf8", job, *opts],
                           cwd=local, check=True)
            return
        if number >= 43:
            shutil.copytree(origin, path, dirs_exist_ok=True)
            entry = "Run44.py" if number == 44 else "Redo43.py"
            opts = ["--check"] if quick else (["--full"] if number == 44 else [])
            subprocess.run([sys.executable, "-E", "-B", "-S", "-X", "utf8", entry, *opts],
                           cwd=path, check=True)
            if number == 44:
                subprocess.run([sys.executable, "-E", "-B", "-S", "-X", "utf8",
                                "Check-R44-Seven.py"], cwd=path, check=True)
            return
        sequence, files = SYNTHETIC[number]
        for item in origin.glob("*.py"):
            shutil.copy2(item, path)
        if number == 40:
            shutil.copy2(origin / "Jobs40.json", path)
        for name in sequence.split():
            subprocess.run([sys.executable, "-E", "-B", "-S", "-X", "utf8", name+".py"],
                           cwd=path, check=True)
        def content(p):
            if p.suffix == ".gz":
                return json.loads(gzip.decompress(p.read_bytes()))
            if p.suffix == ".json":
                return json.loads(p.read_bytes())
            return p.read_text(encoding="utf8")
        generated = [s for s in files.split() if not s.endswith(".py") and s != "Jobs40.json"]
        for item in generated:
            if content(path / item) != content(origin / item):
                raise ValueError(f"R{number} mismatch in {item}")
        print("PASS", number, len(generated), "regenerated results", flush=True)


def replay(number, quick):
    if number >= 55:
        import hashlib
        print(f"R{number} verifying manifest and running in a temporary copy", flush=True)
        with tempfile.TemporaryDirectory(prefix=f"cad-r{number}-") as tmp:
            work = Path(tmp)
            shutil.copytree(ROOT / "checks" / f"r{number}", work, dirs_exist_ok=True)
            case = work / f"R{number}"
            for name in ("Research", "Note", "Open"):
                fn = f"{name}-{number}.md"
                text = (ROOT / "papers" / fn).read_text(encoding="utf-8")
                text = text.replace(f"](../checks/r{number}/R{number}/", f"](R{number}/")
                (work / fn).write_bytes(text.encode("utf-8"))
            lean = f"Round{number}.lean"
            if (ROOT / "proofs" / lean).read_bytes() != (case / lean).read_bytes():
                raise ValueError("Archived Lean differs from proof source: " + lean)
            inventory = work / "SHA256SUMS.txt"
            names = set()
            for line in inventory.read_text(encoding="ascii").splitlines():
                digest, fn = line.split("  ", 1)
                target = (work / fn).resolve()
                if not target.is_relative_to(work.resolve()) or fn in names:
                    raise ValueError(fn)
                if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
                    raise ValueError("Manifest mismatch: " + fn)
                names.add(fn)
            actual = {p.relative_to(work).as_posix() for p in work.rglob("*") if p.is_file() and p != inventory}
            if names != actual:
                raise ValueError(names ^ actual)
            subprocess.run([sys.executable, "-B", "-E", "-X", "utf8", str(case / f"Verify{number}.py")],
                           cwd=work, check=True)
        return
    if number >= 39:
        return recent(number, quick)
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
    parser.add_argument("rounds", nargs="*", type=int, help="default 24 through 65")
    parser.add_argument("--quick", action="store_true", help="use each round's short checks")
    args = parser.parse_args()
    if sys.version_info < (3, 11) or not __debug__:
        parser.error("Use Python 3.11 or newer with assertions enabled.")
    selected = args.rounds or list(ROUNDS)
    if any(r not in ROUNDS for r in selected):
        parser.error("Choose rounds 24 through 65.")
    for number in selected:
        replay(number, args.quick)
    print("PASS", "short" if args.quick else "full", "replay for rounds", *selected)


if __name__ == "__main__":
    main()
