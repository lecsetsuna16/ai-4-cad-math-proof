# Independent audit guide

This is a collection of AI-assisted working papers. The manuscripts are in Chinese. Equations, Lean modules, named statements, and test programs are linked below. Please record the commit SHA before starting. A passing build verifies statements as encoded. It cannot establish that a formal hypothesis follows from a geometric construction, that a model is suitable for an application, or that a result is novel.

## R55–65 audit priorities

Start with the [guide](papers/Guide-55-65.zh.md), [R65 manuscript](papers/Research-65.md), [scope](papers/Open-65.md) and [independent audit](papers/Prior-art-65.zh.md). The original input manifests cover mathematical and synthetic examples only. The replay script restores the manuscript links to their archive-relative form before verifying hashes. Lean copies inside archived checks must match the canonical files in proofs.

~~~sh
python -B tools/replay.py 55 56 57 58 59 60 61 62 63 64 65
python -B checks/audit65/density.py checks/r65/R65
python -B checks/audit65/moments.py checks/r65/R65
python -B checks/audit65/square.py checks/r65/R65
~~~

The independent density audit uses NumPy and reads only the proposed polynomial correction. It generates a fresh subdivision and checks every multiplier with integers. Other independent checks use the standard library. The final R65 result for arbitrary sixth-degree spacing relies on computer-assisted inequalities. The parity theorem for fixed degree has a separate analytic proof. Verify the order of limits, the two-sided moment test, the passage to finite convex combinations, and the quadratic margin used to transfer the local estimate. No uniform rate for jointly growing degrees is claimed. The nine R65 Lean declarations cover local steps only.

## R51–54 audit priorities

Begin with the [guide](papers/Guide-51-54.zh.md), [prior art](papers/Prior-art-54.zh.md), [R54 manuscript](papers/Research-54.md) and [open questions](papers/Open-54.md). All four rounds use synthetic fixtures. No private geometry is required or included.

~~~sh
python -B tools/replay.py 51 52 53 54
node tools/index.mjs
~~~

Use Python 3.11+ and install NumPy for the R53 and R54 shell checks. We tested Python 3.12.16 and NumPy 2.3.5. These replays run in full even with --quick. The optional proposal searches also use SciPy. Preserve binary observations and exact coefficient strings. Record the Git SHA and do not use --record during review.

1. Check R51's common tangent, orientation and regularity conditions before reducing the shape-operator test to a trace comparison. Distinguish design folds, periodic uses and unexpected intersections.
2. For R52 separate the analytic clearance bound from the independent parameter-box certificate. Rebuild the forward matrices and check both primal and dual witnesses. Review what changes when a side wall follows a decoded edge.
3. For R53 validate coverage at seams and vertices as well as within each chart. Check the counterexample against the exact published proposition and look for extra assumptions. The synthetic checker is specialized to two atlas types.
4. For R54 distinguish arbitrary point matching from a common strictly increasing map. Reproduce the 72-row claim using an independent matrix expansion and a hitting-set algorithm with a different branching rule. Verify all 13 entries in the cost table. Check the constant-data-path argument only under the stated worst-case observation model.
5. Report exactly which conclusions follow from the 38 new Lean declarations, which require paper proofs, and which are finite computations. A replay is not a proof of general CAD validity.

## R45–50 audit priorities

Start with the [round guide](papers/Guide-45-50.zh.md), [R50 paper](papers/Research-50.md), [limitations](papers/Open-50.md), [prior work](papers/Prior-art-50.zh.md) and [new seam diagnostic](papers/Seam-50.zh.md). The six additions have 64 named Lean statements, with separate hand proofs and reproducible finite experiments. No CAD kernel, network or model download is needed for the Python replays.

~~~sh
python -B tools/replay.py 50
python -B checks/r50/Check-Seam-Jets.py
python -B tools/replay.py 45 46 47 48 49 50
node tools/index.mjs
~~~

Use Python 3.11+ with assertions on. R45–47 support --quick. R48–50 always run the full replay. R45 omits a separate data-dependent axis-length comparison. Public examples are synthetic. The test-only oracle under r49/calibration contains generated control nets. Never provide it as input to a selector.

1. R45–46. Reconstruct the homogeneous nets and joint priors. Try to break the seven-site certificate within the open weight range. Check the limiting edge, composition of the two supporting directions, the remainder of the domain and the difference between a fixed table and reselecting all sites.
2. R47–48. Check whether every state satisfies the exchange premise. Try a different precision model, charged transformations, nonrectangular feasible sets, dependent factor supports and degenerating changes of basis. Do not transfer an asymptotic coefficient to a finite-bit optimum.
3. R49. Recompute the nine incompatible sources and eight cell certificates. Four bits measure the incremental worst-case cost given the public family and prior prefixes. The bearing surface, registration and exact rings are separately specified.
4. R50. Separate same-parameter displacement, spatial set distance, trim membership and engineering acceptance. Verify the necessary lower bound on each forced split using the specified tree. Check the exact rational triangle maps in both directions, the critical hole at radius 3/22, and whether common-edge updates preserve both adjacent surfaces under the stated registration. The 497-segment design is a feasible upper bound, not a proof of minimality.
5. Recompute the three narrow-strip counterexamples with exact arithmetic. The supplement tests a sampling shortcut. No general G1 or G2 network algorithm is claimed here.

Classify findings by assumption, failing input, first incorrect step, effect on the stated theorem, and a minimal independent reproducer. Report unavailable checks separately from failures. An unchanged local result or a passing test does not establish novelty or industrial performance.

## R39–44 audit priorities

Read the [round guide](papers/Guide-39-44.zh.md), [R44 manuscript](papers/Research-44.md), [related work](papers/Prior-art-44.zh.md) and [seven-site supplement](papers/Seven-44.zh.md). The new rounds use mathematical examples and synthetic data. The model fixes registration, open trim holes with retained rims, ordered binary prefixes, and an earlier quantized observation. The loss is excess over 5 µm among all sources satisfying the retained inequalities.

1. Check R44 §4 by reconstructing the actual source constraints. Distinguish all 56 counterexample nets from the number of sites. The lower bound relaxes admissible addresses to the full plane and replaces open disks by closed disks. Check exhaustion of all six-site candidates under that relaxation.
2. Recompute the signed distance test for every polytope vertex. Check the strict anchor and the direction of every open endpoint. Seven sites suffice at 10 nm. Two further feasible lists establish seven-site sufficiency at 9.231 and 9 nm. No optimal error among all seven-site lists is claimed.
3. In §5, verify the activity region, the weight in the integral and the order of the limits. The asymptotic expression alone gives no finite lower bound of seven.
4. In §§1–2, separate the 46-pair certificate restricted to a fixed library from the 12- and 11-pair optima over continuous sources. Pair counts do not change the 11/12-bit decision problem of R43.

Run the following with Python 3.11+ in the repository root. A full replay uses temporary directories. The quick check for R43 and R44 consumes existing certificates.

~~~sh
python -B checks/r44/Check-R44-Seven.py
python -B tools/replay.py 44 --quick
python -B tools/replay.py 39 40 41 42 43 44
~~~

The six new Lean modules contain 51 checked statements. They cover parts of the logical and algebraic reductions. The covering limit, original-surface reconstruction and exhaustive searches retain separate mathematical and executable checks.

## R31–38 audit priorities

Start with the [round guide](papers/Guide-31-38.zh.md). Read the [correction to R30, Proposition 3](papers/Erratum-30-31.md) before relying on the original boundary statement. The R36 sum test at the exact cutoff is proved in [R37](papers/Sum-37.md). The common-drift exception is analyzed in [R38](papers/Drift-38.md).

1. Verify the quantifier order in [Common38](proofs/Common38.lean). The affordable portfolios are chosen simultaneously for all sources. Each mixed subset then requires a common test with at least two different answers. Removing a test from a portfolio cannot increase its fee. Unlocks and per-batch charges need additional arguments.
2. [Width38](proofs/Width38.lean) bounds the size of a counterexample to **one proposed assignment**. The [supplement](papers/Global-38.zh.md) asks whether **every** assignment fails on a restricted sample. Its 72-row and 222-row constructions and dimension argument are provisional, with [separate tests](checks/r38/Check-R38-Global.py) and no Lean proof. See [prior work](papers/Prior-art-38.zh.md).
3. Check that a finite table covers every admissible physical source and every table row can be realized. A subset of real rows can supply a lower bound. A successful policy on it alone does not certify the whole geometry. Treat an exhausted search budget as unresolved.

Run `python -B tools/replay.py 38` and `python -B checks/r38/Check-R38-Global.py` at the repository root. The first command regenerates 13 mathematical files and verifies archived results. The second checks the independent supplement. Use `python -B tools/replay.py 31 32 33 34 35 36 37 38` to replay the new rounds together. R34–36 always run fully. Each run works in a temporary copy with the matching source modules and archived logs. Keep frozen fixtures byte-identical. The publication omits unrelated handoff notes and local toolchain scripts.

## Suggested order of review

For each claim, write down the quantifiers before checking the proof. Identify the allowed measurements, error set, edits, outputs, and persistent memory. A state budget counts distinct persistent values. Fixed programs and readout tables are free in these models. R1–14 assume no source distribution. In R20–21 the token tables measure a specified message encoding. R22 uses hypothetical tariffs or field depths. R23 counts new measurements conditional on the given exact records. These metrics do not predict model quality or engineering time.

| Claim | Machine-checkable entry points | What still needs scrutiny |
|---|---|---|
| R1–2. Worst-case recovery from measurements | [Recovery](proofs/Recovery.lean) | R1 is a reconstructed exposition. Verify the hand-derived matrices and prior sets. Separate unknown model class from conversion of the same source. |
| R3–4. Stateful recovery | [Exact budget](proofs/EditMemory.lean#L307), [reversible case](proofs/EditMemory.lean#L809), [independent argument](proofs/ReviewB.lean#L135) | Check joint reachability and reversibility. Read the R4 priority correction before attributing theorem B. |
| R4. Pair accounting | [Pair budget](proofs/Constrained.lean#L219), [matching budget](proofs/Constrained.lean#L671) | Test both directions. Check the one-initial-value-per-branch assumption, reachability, within-branch separation, and the extra recurrence required for matching. |
| R5–6. Restricted hardness | [Set Cover](proofs/OneEdit.lean), [layers](proofs/GeometryBoundary.lean#L140), [abstract decision](proofs/TwoReadings.lean#L341), [grid interface](proofs/TwoReadings.lean#L387) | Reconstruct all edges including missing ones, guard costs, and the finite input encoding. The full reduction, NP membership, scaling and algorithmic claims are not end-to-end Lean theorems. |
| R7. Editing rules | [Fibers](proofs/Fibers.lean#L222), [sorting](proofs/TwoPieces.lean#L128), [matching exchange](proofs/Reserve.lean) | Check how multiplicity of preimages affects matching. Recheck the two-piece classification, parameter dependence and separator argument by hand. |
| R8. Observation costs | [Tests](proofs/InitialTests.lean), [two-layer certificate](proofs/TwoLayers.lean#L143), [patch](proofs/SamplePatch.lean), [menu order](proofs/MenuOrder.lean) | Verify that the surfaces actually realize all assumptions of the abstract certificate. Check the closed noise endpoints, admissible test menus and the count of minimal conflicts. |
| R9. Feasibility and accuracy | [Readout table](proofs/EditVerdict.lean#L30), [patch projection](proofs/StopPatch.lean#L38), [window bounds](proofs/WindowTable.lean), [critical theorem](proofs/CriticalTable.lean#L18) | The command arrives after initialization, runs once and is unavailable at final readout. Only promised inputs must be handled. Audit the reduction from arbitrary programs to interval covers, the upper construction and equality cases. |
| R10. Geometry and memory | [Cut solid](proofs/CutShell.lean), [visible query](proofs/VisibleCode.lean), [export](proofs/ExportField.lean) | Commands are visible at readout. Verify how the measurement error sets enter the area counts. Separate the field alphabet from the final label budget. |
| R11. Experiment design | [Sufficiency](proofs/ProbeDesign.lean), [upper bound](proofs/ShellPlan.lean), [lower bound](proofs/MinimaxPair.lean), [simulation](proofs/ProbeSimulation.lean) | The narrow-window optimum is for two preselected probes. Check the general-width argument by hand. The 11-bit count also needs a planar covering estimate. |
| R12. Spline sections | [Projection](proofs/GraphProbe.lean), [displacement](proofs/TiltProbe.lean), [adaptive rows](proofs/AdaptiveRows.lean), [hidden pocket](proofs/HiddenPocket.lean) | Check the spline derivative and matrix bounds, the common record on adaptive paths and the change of geometric prior in §9. The count is sharp for the stated interface. The grid search does not optimize actual error over all probe positions. |
| R13. Unknown diagonals | [Edit threshold](proofs/OffsetBound.lean), [probe cost](proofs/CellCost.lean), [cell bounds](proofs/SeamCell.lean), [earlier corrections](papers/Errata-13.md) | Verify joint attainability across shared edges, the interior minimizer, monotonicity, and the step from an abstract transcript to physical queries. |
| R14. Required interior point | [Five-point case](proofs/FiveTerrain.lean), [global risk](proofs/FiveGlobal.lean), [quantifiers and scalar profile](proofs/TerrainRange.lean) | Audit the set of feasible triangulations, completion of each empty triangle, angular cycle recurrence, numerical enclosures and the general cone projection argument. The exact five-point result has a separate Lean proof. |
| R15–16. Paid measurements | [R15](papers/Research-15.md), [R16](papers/Research-16.md) | Keep the noise bound, allowed measurements, pre-existing evidence and joint history fixed when comparing prices. |
| R17–19. Trim and continuous coverage | [R17](papers/Research-17.md), [R18](papers/Research-18.md), [R19](papers/Research-19.md) | Distinguish a valid witness, an exterior point removed by trim, and a sufficient upper bound. Inspect the assumptions of the two-query lower bound. |
| R20–21. Shared unknown source | [R20](papers/Research-20.md), [R21](papers/Research-21.md) | Single-observation extrema may use different controls. Check re-encoding, the common source and the actual transcript. The exploratory 37-fallback result is separate from the frozen comparison. |
| R22. Identifiability | [Paper](papers/Research-22.md), [Lean](proofs/Cut22.lean), [adaptive paths](proofs/Bridge22.lean), [recipe](checks/README-22.md) | Verify the two different impossibility quantifiers, the restriction to exact control fields in Theorem 3, and the tiny promise margin. Distinguish a price for 400 candidates from a uniform bound for a continuous family. |
| R23. Minimum sample count | [Paper](papers/Research-23.md), [control fields](papers/Review-23.md), [Lean](proofs/Width23.lean), [recipe](checks/README-23.md) | Distinguish a spatial reading from a pole or a coordinate. Check that both signs replay the accepting path and one violates the threshold. The 42-coordinate bound requires a common center for all row-axis groups. The rounded 0.25 nm case has no proved upper bound. |
| R24–25. Adaptive vs fixed measurements | [R24](papers/Research-24.md), [R25](papers/Research-25.md), [shared checks](checks/r24-25/) | Compare schemes given identical free observations. An offline subset of a recorded path need not be a policy. |
| R26. Designing the chart | [Manuscript](papers/Research-26.md), [R25 supplement](papers/Addendum-25-in-26.md) | Distinguish physical precision, address bits, online calls, certificate size and chart overhead. |
| R27–28. Coupled directions | [R27](papers/Research-27.md), [15-bit supplement](papers/Addendum-27-in-28.md), [R28](papers/Research-28.md) | Check the admissible gray zone, binary restriction on the hard family, and joint error bound. Only B has matching bounds for both contracts here. |
| R29. Equivalent descriptions | [Manuscript](papers/Research-29.md), [pair checker](checks/r29/Pair29.py) | Check the registration, full prior, domain, and the order of rounding. Reproduce the search from anonymized data before supplying the answer files. |
| R30. Trimmed open shells | [Manuscript](papers/Research-30.md), [prior art](papers/Prior-art-30.zh.md), [boundary stress test](checks/r30/Boundary30.py) | Verify global weights across faces, exact domain membership and rational addresses. The Helly argument and the full decision-tree proofs include hand arguments. |

[Prior-art comparison for R13–14 (Chinese)](papers/Prior-art-13-14.zh.md) distinguishes standard tools from the specific geometric claims.

### Two explicit challenges

- **R8 §5.3.** The original center-height expression dropped the horizontal offset. Substitution gives $10025+80x+40d$ micrometres. Compare `StopPatch.previous_center`, the R8 control-net computation and the R9 noisy-record regression. The threshold at 2 micrometres belongs to this constructed family.
- **R9 §6.4.** Sorting arbitrary interval covers by right endpoint does not establish the `beginning` or `touch` premises of `CriticalTable.sharp`. Consider $[2,3],[6,7],[0,10]$. The [proposed repair](papers/GUIDE.zh.md) first keeps only distinct maximal hulls, then orders them and pads by repeating the first hull if necessary. At equality strict endpoint spacing rules out padding. Check preservation of the shared readout inequalities and the passage back to the original records. This bridge is a hand argument. Closed hulls alone do not settle the strict decision endpoints.

## Rebuild and reproduce

Use a fresh checkout. The [toolchain](lean-toolchain) is Lean 4.24.0 with Mathlib commit `f897ebcf72cd16f89ab4577d0c826cd14afaafc7`. For R1–19 the numerical checks use Node built-ins and an external Z3 CLI for R9 and R11. R20–44 certificate replay requires Python 3.11+ with assertions enabled. The reference runs used Node 24.24.0 and Z3 4.13.4 on Windows. To select Z3, set the `Z3` environment variable to an executable path or put `z3` on PATH. Use a short checkout path on Windows.

```sh
lean --version
node --version
z3 -version
lake exe cache get
lake env node tools/check-lean.mjs
node tools/check-examples.mjs
python -B tools/check-recent.py
python -B tools/replay.py
```

- [Lean runner](tools/check-lean.mjs) builds the project modules in dependency order, with warnings as errors. Each invocation uses a fresh directory under `.lake/`. It checks the explicit `#print axioms` reports, allowing only `propext`, `Classical.choice` and `Quot.sound`, and compares the named dependencies and source hashes with [axioms.jsonl](evidence/axioms.jsonl). Expected total: 120 modules, 950 named declarations. Do not pass `--record` during review. That maintainer switch replaces the baseline.
- For an independent compilation path, use `lake build CadAudit`. After the build, an individual module can also be checked with `lake env lean -DwarningAsError=true proofs/CriticalTable.lean`. The standard build and the audit runner have separate project output directories.
- The [declaration index](DECLARATIONS.md) locates every audited name. Inspect statement types, definitions, imports and assumptions in source. Historical [per-round logs](evidence/legacy/) overlap. Their different counts reflect different dependency closures.
- [Example runner](tools/check-examples.mjs) checks thirteen JSONL suites, regenerates the R12 plan, the R14 proof data and scale example, and verifies both rational endpoints of the R13 edit threshold. It ignores runtime version strings and checks the R10 floating-point peak against the reported tolerance. Each file below can also be run with `node checks/<file>.mjs`. R9 checks satisfiability of finite encodings. The published costs are computed from the formulas, not independently optimized over arbitrary programs.

| Round | Program | Expected output | Scope |
|---|---|---|---|
| 04 | [CheckPairs](checks/CheckPairs.mjs) | [results](evidence/PairChecks.jsonl) | Small finite pair systems including failures outside recurrence |
| 05 | [CheckBoundary](checks/CheckBoundary.mjs) | [results](evidence/Checks-05.jsonl) | Set Cover gadgets and one scalar |
| 06 | [CheckTwoReadings](checks/CheckTwoReadings.mjs) | [results](evidence/Checks-06.jsonl) | Finite grid realizations, direct enumeration for orders 2–3 only |
| 07 | [CheckFibers](checks/CheckFibers.mjs) | [results](evidence/Checks-07.jsonl) | Sorting and clipping, abstract cases, small hybrid systems |
| 08 | [CheckInitialTests](checks/CheckInitialTests.mjs) | [results](evidence/Checks-08.jsonl) | Small programs, initial ambiguities, noisy test menus |
| 09 | [CheckEdit](checks/CheckEdit.mjs) | [results](evidence/Checks-09.jsonl) | 280 Z3 checks, 13,122 control-net evaluations, R8 regression |
| 10 | [CheckShell](checks/CheckShell.mjs) | [results](evidence/Checks-10.jsonl) | 3D distance comparisons and discrete coding checks |
| 11 | [VerifyProbes](checks/VerifyProbes.mjs) | [results](evidence/Checks-11.jsonl) | Check the saved plan using Z3 satisfiability. Selection and verification share Z3. |
| 12 | [VerifySections](checks/VerifySections.mjs) | [results](evidence/Checks-12.jsonl) | Recompute the spline bounds and collision witnesses using a second basis formula. Both scripts use SectionMath. |
| 12 | [DecodeSections](checks/DecodeSections.mjs) | [results](evidence/Decoder-12.jsonl) | Direct recovery and rounding for 15 synthetic fixtures. |
| 13 | [Audit](checks/Audit-13.mjs) | [results](evidence/Audit-13.jsonl) | Recheck R10–12 corrections, including adaptive measurements and planar bounds |
| 13 | [CheckTransfer](checks/CheckTransfer-13.mjs) | [results](evidence/Transfer-13.jsonl) | Cell geometry, edit responses, partial edges and decision costs |
| 14 | [Verify](checks/Verify-14.mjs) | [results](evidence/Checks-14.jsonl) | Noncrossing edge enumeration, combinatorial comparisons, distance enclosures and cone projections |

The [R13 certificate](checks/Phase-13.json) is checked by [Phase-13](checks/Phase-13.mjs) in exact rational mode. The [R14 solver](checks/Solve-14.mjs) and [verifier](checks/Verify-14.mjs) share arithmetic and some data structures. They use different algorithms for enumerating the small cases and bounding local distances. Their agreement does not formally verify the implementation. For the examples in the R13 and R14 manuscripts, work in the checks directory.

To rerun the two selectors from the repository root, use fresh output names. R11 optimizes with Z3 and may return a different tied solution across versions. R12 uses millimetres. R11 program inputs use micrometres.

```sh
node checks/SelectProbes.mjs checks/Experiments-11.json replay11.tmp
node checks/VerifyProbes.mjs replay11.tmp checks/Experiments-11.json
node checks/ChooseSections.mjs checks/Sections-12.json replay12.tmp
node checks/VerifySections.mjs replay12.tmp checks/Sections-12.json
node tools/index.mjs
```

### Reproducing the new rounds

The [recent runner](tools/check-recent.py) copies checks into a fresh temporary directory. It runs representative node checks for R15–19, exact Python proof checkers for R20–21 and a rebuild of all 16 original R22 results, the R22 review, all nine R23 results, and independent checks of control fields and coverage. The default run checks claims about stored selections. Use the optional full mode to rescore all R21 addresses.

```sh
python -B tools/check-recent.py 15 16 17 18 19
python -B tools/check-recent.py 20 21 --full
python -B checks/Test22.py
python -B checks/Review22.py
python -B checks/Test23.py
python -B checks/Review23.py
python -B checks/Cross23.py
```

- R15 has instructions in the paper. For R16–23 see the per-round README files in [checks](checks/). Run manual generation commands in a disposable copy of that folder. Several rewrite their fixtures. The portable Lean command runs at the repository root.
- R20–23 use [publicly derived samples](checks/SOURCES.md). The default checks start from extracted geometry. They do not require the separate STEP pipeline. Re-running the search or a historical end-to-end data export may require NumPy, SciPy and the original data tools. Do not feed the evaluation witnesses to the selectors.
- For R22, compare [rounding collisions](checks/Regression-22.json) with [exact null directions](checks/Kernel-22.json). Check the grade of the new point by deducting the half-nanometre error per coordinate. The assumptions required for a pass are stronger than those required to rule out one candidate.
- For a small executable decision example, see [Decide22](checks/Decide22.py) and the [reply examples](checks/README-22.md). Run the same observation under the promise and review contracts. Changing the contract changes the decision.

### Reporting an issue

Record the commit, module or manuscript section, precise hypothesis, verdict and evidence. An especially useful report supplies a small counterexample or a missing lemma and says which later results rely on it. Separate prior-art overlap from a false statement, a gap in a hand proof, a mismatch between a model and its implementation, or a reproduction failure. Include tool versions for executable checks.

### Editorial scope

Round 1 was reconstructed from the original derivation. Rounds 2–38 retain their historical setting. Links, runner instructions and review notices have been adapted for this repository. The per-round PowerShell scripts used local toolchain layouts and were replaced by the portable runners above. The R9 program locates Z3 through an argument, environment variable or PATH. R11 accepts Z3_PATH, Z3 or PATH in that order. The original Lean sources are preserved. Bridge22 adds five statements and Width23 adds six. The R22 review fixes endpoint quantization and checks all 90 stored prices. The new R23 supplement documents the larger margin for control queries. R22 Test22 copies the Python dependencies without the two unused Lean files. Project-wide Lean verification runs separately. Citations link to the relevant external work rather than redistributing third-party papers.

## Replaying R24–65

Run `python -B tools/replay.py 30 --quick` for a short check or `python -B tools/replay.py 27 28` for specific full suites. Without round numbers, the runner selects R24 through R65. This calls the archived Python entry points in temporary working directories with assertions enabled. It includes the full R29 search by default. For R24, it verifies archived paths and certificates without recomputing the optional floating-point location adviser. R25's optional candidate extraction also uses external numerical packages. The standard checks require no network. Run `node checks/r30/CheckView30.cjs` for the offline illustration's state tests.

The per-round directories in [checks](checks/) retain isolated variants of the geometry libraries. R24–25 share a directory and use the corrected upstream R22 verifier. The small ZIP snapshots in R28–30 are inputs to integrity checks. Preserve their bytes and the original line endings of the listed frozen files. Publication edits adjust relative links, separate the Lean sources and remove local toolchain instructions and unrelated project comparisons. [Proof ledger](evidence/axioms.jsonl) and [declaration index](DECLARATIONS.md) cover every Lean module. R30 adds a public, standalone regression check of the boundary dependence after the archived run.
