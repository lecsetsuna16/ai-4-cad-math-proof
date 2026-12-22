"""Recheck continuous upper certificates and the R23 lower-bound witness rows.

Uses the new knot interpolation from Review23. No Audit20/Check21 charts,
legacy evaluation routines, R22 generators, or R23 optimization code.
Run with no arguments in Python 3.11+ with assertions enabled.
"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

from Review23 import basis, cover, dot, modes, read

ROOT = Path(__file__).resolve().parent


def saved(file):
    return json.loads((ROOT / file).read_text(encoding="utf8"))


def decode(job):
    # Work in nm from the serialized BCC and weight codes.
    step = job["G"][2] * 1000
    side = [step * k for k in (F(63, 50), F(63, 50), F(5000, 3969))]
    Q = [[(i + F(z % 2, 2)) * side[0], (j + F(z % 2, 2)) * side[1], F(z, 2) * side[2]]
         for i, j, z in job["G"][5]]
    V = [F(2)**(e-job["b"]) * (2**job["b"] + r) for e, r in job["W"][2]]
    assert Q == [[F(x*10**6, job["unit"]) for x in row] for row in job["X"]]
    assert V == [F(w, job["wscale"]) for _, w, _ in job["w"]]
    assert len(Q) == len(V) == 133
    u, v = job["G"][3:5]
    assert u[:3] == [6, 7, 0] and len(set(u[3])) == 2 and v[:3] == [10, 19, 1]
    return Q, V, side


def original(job, before, parameter, offset, cert):
    Q, V, _ = decode(job)
    start = before["anchor"]
    end = before["rays"][0]["end"]
    assert start[1] == end[1]
    t = F(parameter)
    W = [v * (1 + (a + (b-a)*t)/2**44)
         for v, a, b in zip(V, start[0], end[0], strict=True)]
    X = [[q + F(x * job["t"] * 1000, 2**36) + F(d)
          for q, x, d in zip(row, residual, offset, strict=True)]
         for row, residual in zip(Q, start[1], strict=True)]
    # R22 encodes only the half. Its split axes alternate from u.
    paths = [s[0] + "".join("uv"[i % 2] + b for i, b in enumerate(s[1:]))
             for s in cert["leaves"]]
    cover(job["G"][4], {"tree": paths, "upper": cert["upper_nm"]}, X, W, Q, V)
    return len(paths)


def cube(job, grid, meta, data):
    Q, V, side = decode(job)
    u, v = job["G"][3:5]
    tau, dim = meta["tau_nm"], meta["dimension"]
    gamma = F(meta["gamma_nm"])
    assert F(meta["upper_nm"]) <= tau - gamma
    W = [F(row[0], 10**17) for row in data["poles"]]
    X = [[q + F(r, 10**9) for q, r in zip(row, p[1:], strict=True)]
         for row, p in zip(Q, data["poles"], strict=True)]
    assert min(W) > 0 and max(W) == 1
    cover(v, {"tree": data["tree"], "upper": meta["upper_nm"]}, X, W, Q, V)
    # Fix sign from the original v witness, independently of the R23 probes.
    prev = saved("Kernel-22.json")[str(tau)]
    assert prev["id"] == meta["id"]
    obs = [basis(v, F(y, 65536)) for y in sorted({y for x, y in grid})]
    assert len(obs) == 17
    N = list(modes(obs))
    orient = basis(v, F(prev["uv"][1]))
    K = []
    for j in (7, 13):
        row, den = N[j]
        p = dot(row, orient)
        assert p
        K.append([F(w if p > 0 else -w, den) for w in row])
    L = data["L9"]
    assert len(L) == 14 and all(len(z) == dim for z in L)
    # Weighted pole displacement in nm. Its l1 norm over the cube coordinates
    # gives both endpoints of the attainable interval for that physical pole.
    A = [[(K[0][j]*L[2*i][s] + K[1][j]*L[2*i+1][s])/10**9 for s in range(dim)]
         for i, j in product(range(7), range(19))]
    for q, x, w, a in zip(Q, X, W, A, strict=True):
        for sign in (-1, 1):
            moved = [x[0], x[1] + sign*sum(map(abs, a))/w, x[2]]
            delta = [abs(y-z)/h for y, z, h in zip(moved, q, side)]
            assert max(delta) < F(1, 2) and sum(delta) < F(3, 4)
    assert len(data["witnesses"]) == dim
    for i, witness in enumerate(data["witnesses"]):
        a, b = map(F, witness["uv"])
        assert 0 < a < 1 and 0 < b < 1
        B = [x*y for x, y in product(basis(u, a), basis(v, b))]
        def point(net, weights):
            w = [r*s for r, s in zip(B, weights)]
            return [dot(w, col)/sum(w) for col in zip(*net)]
        dx, dy, dz = [x-y for x, y in zip(point(X, W), point(Q, V))]
        response = [dot(B, col)/dot(B, W) for col in zip(*A)]
        gap = abs(response[i]) - sum(abs(z) for k, z in enumerate(response) if k != i)
        assert gap >= F(witness["dominance_nm"]) > 0
        bound = F(witness["lower_nm"])
        assert dx*dx + dz*dz + (abs(dy)+gap)**2 >= bound**2
        assert bound >= F(meta["bad_lower_nm"]) > tau + gamma
    return len(data["tree"]), dim


def main():
    bundle, extra = read("Public-20"), read("Extra-21")
    kernel, more = saved("Kernel-22.json"), saved("Strengthened.json")
    old = added = leaves = rows = 0
    for case in saved("Regression-22.json").values():
        key = case["id"]
        job = bundle["jobs"][key]
        before = extra[key]["B"]["after"]
        old += original(job, before, case["parameters"][0], [0]*3, case["upper"])
        for group, names in [(kernel, ("wide", "row", "thin")), (more, ("poles14", "axes42"))]:
            summary = group[str(job["t"]*1000)]
            assert summary["id"] == key
            for name in names:
                r = summary[name]
                cert = r["good_certificate"]
                assert F(cert["upper_nm"]) <= job["t"]*1000 - F(r["gamma_nm"])
                n = original(job, before, r["s"], r["shift_nm"], cert)
                if group is kernel:
                    old += n
                else:
                    added += n
    assert (old, added) == (420, 244)
    print("PASS R22 original and additional upper leaves", old, added, flush=True)
    for data in saved("Cubes-23.json"):
        meta = data["summary"]
        job = bundle["jobs"][meta["id"]]
        n, r = cube(job, bundle["geo"][job["geom"]]["addresses"], meta, data)
        leaves += n
        rows += r
    assert (leaves, rows) == (195, 45)
    print("PASS R23 upper leaves and lower witness rows", leaves, rows)


if __name__ == "__main__":
    main()
