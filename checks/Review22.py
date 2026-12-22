"""Regression checks and extra margin certificates, with writes isolated."""
from fractions import Fraction as F
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile

if not __debug__:
    raise RuntimeError("Use Python with assertions enabled.")

from Line22 import actual, code, flat
from Decide22 import decide
from Precision22 import code as canonical

P = Path(__file__).resolve().parent


def endpoints():
    for k in range(9):
        for z in range(-400, 401):
            y = F(z, 4)
            assert divmod(flat(y, k), 1 << k) == canonical(y, k)
        assert code(F(0), 4, k) == ((1 << k) - 1,)
    s = F(43467669504, 18395193857989)
    assert actual(s, 0, 1) == (1, 28, 329)
    answer = decide("promise", F(1, 4), [[0, 1, [0, 14, 164], [1, 0, 1]]])
    assert answer["s_interval"][1] == s and answer["included"][1]
    print("PASS 7209 scalar cases, 9 weight endpoints and 164.5 nm tie", flush=True)


def run():
    endpoints()
    with tempfile.TemporaryDirectory(prefix="review22-") as folder:
        out = Path(folder)
        for name in ("LineReplay22.py", "NetReplay22.py", "Strengthen22.py"):
            shutil.copyfile(P / name, out / name)
            subprocess.run([sys.executable, "-E", "-B", "-X", "utf8", name, str(P)],
                           cwd=out, check=True)
        actual_data = json.loads((out / "Strengthened.json").read_text(encoding="utf8"))
        assert actual_data == json.loads((P / "Strengthened.json").read_text(encoding="utf8"))
        assert sum(len(case[mode]["alternatives"]) for case in actual_data.values()
                   for mode in ("poles14", "axes42")) == 1064
    print("PASS R22 review, 1064 additional alternatives")


if __name__ == "__main__":
    run()
