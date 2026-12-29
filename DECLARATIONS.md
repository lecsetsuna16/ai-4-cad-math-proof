# Lean declarations by round

950 names across 120 modules. Links point to the theorem statements. The last column gives the direct local imports at module level. See the [axiom ledger](evidence/axioms.jsonl) for the full per-name dependencies on axioms. R1 has no dedicated Lean module.

| Round | Module | Named theorems | Local imports |
|---|---|---:|---|
| [2](papers/Research-02.md) | [Recovery](#recovery) | 33 | — |
| [3](papers/Research-03.md) | [EditMemory](#editmemory) | 56 | [Recovery](proofs/Recovery.lean) |
| [4](papers/Research-04.md) | [ReviewB](#reviewb) | 8 | [EditMemory](proofs/EditMemory.lean) |
| [4](papers/Research-04.md) | [Constrained](#constrained) | 44 | [EditMemory](proofs/EditMemory.lean) |
| [5](papers/Research-05.md) | [OneEdit](#oneedit) | 24 | [Constrained](proofs/Constrained.lean) |
| [5](papers/Research-05.md) | [GeometryBoundary](#geometryboundary) | 21 | [OneEdit](proofs/OneEdit.lean) |
| [6](papers/Research-06.md) | [TwoReadings](#tworeadings) | 29 | [GeometryBoundary](proofs/GeometryBoundary.lean) |
| [7](papers/Research-07.md) | [Fibers](#fibers) | 14 | [GeometryBoundary](proofs/GeometryBoundary.lean) |
| [7](papers/Research-07.md) | [TwoPieces](#twopieces) | 16 | [Fibers](proofs/Fibers.lean) |
| [7](papers/Research-07.md) | [Reserve](#reserve) | 5 | [Fibers](proofs/Fibers.lean) |
| [8](papers/Research-08.md) | [InitialTests](#initialtests) | 10 | [Constrained](proofs/Constrained.lean) |
| [8](papers/Research-08.md) | [SamplePatch](#samplepatch) | 10 | [Recovery](proofs/Recovery.lean) |
| [8](papers/Research-08.md) | [TwoLayers](#twolayers) | 9 | [Constrained](proofs/Constrained.lean) |
| [8](papers/Research-08.md) | [MenuOrder](#menuorder) | 4 | [InitialTests](proofs/InitialTests.lean) |
| [9](papers/Research-09.md) | [EditVerdict](#editverdict) | 7 | [Recovery](proofs/Recovery.lean) |
| [9](papers/Research-09.md) | [WindowTable](#windowtable) | 9 | [Recovery](proofs/Recovery.lean) |
| [9](papers/Research-09.md) | [StopPatch](#stoppatch) | 8 | [SamplePatch](proofs/SamplePatch.lean) |
| [9](papers/Research-09.md) | [CriticalTable](#criticaltable) | 1 | [WindowTable](proofs/WindowTable.lean) |
| [10](papers/Research-10.md) | [CutShell](#cutshell) | 8 | [Recovery](proofs/Recovery.lean) |
| [10](papers/Research-10.md) | [VisibleCode](#visiblecode) | 10 | [CutShell](proofs/CutShell.lean) |
| [10](papers/Research-10.md) | [StaticShell](#staticshell) | 6 | [VisibleCode](proofs/VisibleCode.lean) |
| [10](papers/Research-10.md) | [ExportField](#exportfield) | 3 | [StaticShell](proofs/StaticShell.lean) |
| [11](papers/Research-11.md) | [ProbeDesign](#probedesign) | 6 | [VisibleCode](proofs/VisibleCode.lean) |
| [11](papers/Research-11.md) | [ShellPlan](#shellplan) | 7 | [ProbeDesign](proofs/ProbeDesign.lean) |
| [11](papers/Research-11.md) | [DecisiveProbes](#decisiveprobes) | 3 | [ProbeDesign](proofs/ProbeDesign.lean) |
| [11](papers/Research-11.md) | [ProbeSimulation](#probesimulation) | 3 | [ShellPlan](proofs/ShellPlan.lean) |
| [11](papers/Research-11.md) | [Sweep](#sweep) | 5 | [ShellPlan](proofs/ShellPlan.lean) |
| [11](papers/Research-11.md) | [MinimaxPair](#minimaxpair) | 8 | [Sweep](proofs/Sweep.lean) |
| [12](papers/Research-12.md) | [GraphProbe](#graphprobe) | 7 | [CutShell](proofs/CutShell.lean) |
| [12](papers/Research-12.md) | [TiltProbe](#tiltprobe) | 5 | [GraphProbe](proofs/GraphProbe.lean) |
| [12](papers/Research-12.md) | [SectionBound](#sectionbound) | 2 | [TiltProbe](proofs/TiltProbe.lean) |
| [12](papers/Research-12.md) | [HiddenPocket](#hiddenpocket) | 4 | [TiltProbe](proofs/TiltProbe.lean) |
| [12](papers/Research-12.md) | [HeightBox](#heightbox) | 2 | [TiltProbe](proofs/TiltProbe.lean) |
| [12](papers/Research-12.md) | [AdaptiveRows](#adaptiverows) | 4 | [GraphProbe](proofs/GraphProbe.lean) |
| [13](papers/Research-13.md) | [BlendKnot](#blendknot) | 4 | [DecisiveProbes](proofs/DecisiveProbes.lean) |
| [13](papers/Research-13.md) | [SeamCell](#seamcell) | 10 | [GraphProbe](proofs/GraphProbe.lean) |
| [13](papers/Research-13.md) | [CellCost](#cellcost) | 4 | [SeamCell](proofs/SeamCell.lean) |
| [13](papers/Research-13.md) | [OffsetBound](#offsetbound) | 3 | [CutShell](proofs/CutShell.lean) |
| [14](papers/Research-14.md) | [FiveTerrain](#fiveterrain) | 11 | [CutShell](proofs/CutShell.lean) |
| [14](papers/Research-14.md) | [FiveGlobal](#fiveglobal) | 5 | [FiveTerrain](proofs/FiveTerrain.lean) |
| [14](papers/Research-14.md) | [TerrainRange](#terrainrange) | 5 | [FiveGlobal](proofs/FiveGlobal.lean) |
| [15](papers/Research-15.md) | [Bent15](#bent15) | 8 | [FiveGlobal](proofs/FiveGlobal.lean) |
| [15](papers/Research-15.md) | [Bore15](#bore15) | 5 | [Decision15](proofs/Decision15.lean) |
| [15](papers/Research-15.md) | [Budget15](#budget15) | 4 | [Decision15](proofs/Decision15.lean) |
| [15](papers/Research-15.md) | [Decision15](#decision15) | 5 | [FiveGlobal](proofs/FiveGlobal.lean) |
| [16](papers/Research-16.md) | [Axis16](#axis16) | 4 | [Recovery](proofs/Recovery.lean) |
| [16](papers/Research-16.md) | [Frontier16](#frontier16) | 3 | [Recovery](proofs/Recovery.lean) |
| [16](papers/Research-16.md) | [History16](#history16) | 7 | [Recovery](proofs/Recovery.lean) |
| [16](papers/Research-16.md) | [Lattice16](#lattice16) | 4 | [History16](proofs/History16.lean) |
| [17](papers/Research-17.md) | [Active17](#active17) | 4 | — |
| [17](papers/Research-17.md) | [Trim17](#trim17) | 7 | — |
| [18](papers/Research-18.md) | [Pack18](#pack18) | 7 | — |
| [18](papers/Research-18.md) | [Rim18](#rim18) | 4 | — |
| [19](papers/Research-19.md) | [Safe19](#safe19) | 6 | [Pack18](proofs/Pack18.lean) |
| [20](papers/Research-20.md) | [Solid20](#solid20) | 7 | — |
| [21](papers/Research-21.md) | [Ray21](#ray21) | 6 | — |
| [22](papers/Research-22.md) | [Cut22](#cut22) | 6 | [Ray21](proofs/Ray21.lean) |
| [22](papers/Research-22.md) | [Bridge22](#bridge22) | 5 | [Cut22](proofs/Cut22.lean) |
| [23](papers/Research-23.md) | [Width23](#width23) | 6 | — |
| [24](papers/Research-24.md) | [Brackets24](#brackets24) | 8 | — |
| [25](papers/Research-25.md) | [Addresses25](#addresses25) | 8 | — |
| [26](papers/Research-26.md) | [Signs26](#signs26) | 8 | — |
| [27](papers/Research-27.md) | [Coupled27](#coupled27) | 11 | — |
| [28](papers/Research-28.md) | [Bands28](#bands28) | 13 | — |
| [29](papers/Research-29.md) | [Equiv29](#equiv29) | 10 | — |
| [30](papers/Research-30.md) | [Glued30](#glued30) | 10 | — |
| [31](papers/Research-31.md) | [Bridge31](#bridge31) | 12 | [Path31](proofs/Path31.lean) |
| [31](papers/Research-31.md) | [Even31](#even31) | 12 | — |
| [31](papers/Research-31.md) | [Path31](#path31) | 9 | [Glued30](proofs/Glued30.lean), [Even31](proofs/Even31.lean) |
| [31](papers/Research-31.md) | [Prices31](#prices31) | 7 | [Bridge31](proofs/Bridge31.lean) |
| [31](papers/Research-31.md) | [Robust31](#robust31) | 4 | [Path31](proofs/Path31.lean) |
| [32](papers/Research-32.md) | [Joint32](#joint32) | 6 | [Robust31](proofs/Robust31.lean) |
| [32](papers/Research-32.md) | [Opposed32](#opposed32) | 3 | [Joint32](proofs/Joint32.lean) |
| [32](papers/Research-32.md) | [Threshold32](#threshold32) | 4 | [Joint32](proofs/Joint32.lean) |
| [33](papers/Research-33.md) | [Cracks33](#cracks33) | 3 | [Even31](proofs/Even31.lean) |
| [33](papers/Research-33.md) | [Group33](#group33) | 11 | [Select33](proofs/Select33.lean) |
| [33](papers/Research-33.md) | [Image33](#image33) | 2 | [Group33](proofs/Group33.lean), [Even31](proofs/Even31.lean) |
| [33](papers/Research-33.md) | [Select33](#select33) | 3 | — |
| [34](papers/Research-34.md) | [Blocks34](#blocks34) | 2 | [Prior34](proofs/Prior34.lean) |
| [34](papers/Research-34.md) | [Cost34](#cost34) | 4 | — |
| [34](papers/Research-34.md) | [Gap34](#gap34) | 3 | [Even31](proofs/Even31.lean) |
| [34](papers/Research-34.md) | [Prior34](#prior34) | 4 | [Group33](proofs/Group33.lean) |
| [35](papers/Research-35.md) | [Cut35](#cut35) | 7 | — |
| [35](papers/Research-35.md) | [Ring35](#ring35) | 4 | [Gap34](proofs/Gap34.lean) |
| [36](papers/Research-36.md) | [Common36](#common36) | 4 | — |
| [36](papers/Research-36.md) | [Critical36](#critical36) | 8 | [Even31](proofs/Even31.lean) |
| [37](papers/Research-37.md) | [Bridge37](#bridge37) | 6 | [Even31](proofs/Even31.lean) |
| [37](papers/Research-37.md) | [Budget37](#budget37) | 4 | — |
| [37](papers/Research-37.md) | [First37](#first37) | 4 | — |
| [37](papers/Research-37.md) | [Seven37](#seven37) | 4 | [First37](proofs/First37.lean) |
| [38](papers/Research-38.md) | [Common38](#common38) | 4 | [First37](proofs/First37.lean) |
| [38](papers/Research-38.md) | [Ledger38](#ledger38) | 2 | [First37](proofs/First37.lean) |
| [38](papers/Research-38.md) | [Width38](#width38) | 3 | [Common38](proofs/Common38.lean) |
| [39](papers/Research-39.md) | [Loop39](#loop39) | 5 | — |
| [40](papers/Research-40.md) | [Cover40](#cover40) | 9 | — |
| [41](papers/Research-41.md) | [Shell41](#shell41) | 7 | [Cover40](proofs/Cover40.lean) |
| [42](papers/Research-42.md) | [Surface42](#surface42) | 8 | [Cover40](proofs/Cover40.lean) |
| [43](papers/Research-43.md) | [Projection43](#projection43) | 12 | — |
| [44](papers/Research-44.md) | [Summary44](#summary44) | 10 | — |
| [45](papers/Research-45.md) | [Coupled45](#coupled45) | 11 | — |
| [46](papers/Research-46.md) | [Safe46](#safe46) | 8 | — |
| [47](papers/Research-47.md) | [Exchange47](#exchange47) | 18 | — |
| [48](papers/Research-48.md) | [Basis48](#basis48) | 9 | — |
| [49](papers/Research-49.md) | [Atlas49](#atlas49) | 8 | — |
| [50](papers/Research-50.md) | [Trim50](#trim50) | 10 | — |
| [51](papers/Research-51.md) | [Jets51](#jets51) | 11 | — |
| [52](papers/Research-52.md) | [Clearance52](#clearance52) | 10 | — |
| [53](papers/Research-53.md) | [Atlas53](#atlas53) | 10 | — |
| [54](papers/Research-54.md) | [Repair54](#repair54) | 7 | — |
| [55](papers/Research-55.md) | [Round55](#round55) | 3 | — |
| [56](papers/Research-56.md) | [Round56](#round56) | 3 | — |
| [57](papers/Research-57.md) | [Round57](#round57) | 3 | — |
| [58](papers/Research-58.md) | [Round58](#round58) | 3 | — |
| [59](papers/Research-59.md) | [Round59](#round59) | 4 | — |
| [60](papers/Research-60.md) | [Round60](#round60) | 6 | — |
| [61](papers/Research-61.md) | [Round61](#round61) | 7 | — |
| [62](papers/Research-62.md) | [Round62](#round62) | 6 | — |
| [63](papers/Research-63.md) | [Round63](#round63) | 6 | — |
| [64](papers/Research-64.md) | [Round64](#round64) | 9 | — |
| [65](papers/Research-65.md) | [Round65](#round65) | 9 | — |

## Recovery

[Source](proofs/Recovery.lean) · [R2 manuscript](papers/Research-02.md)

- [`Recovery.scalar_iff`](proofs/Recovery.lean#L32)
- [`Recovery.conversion_split`](proofs/Recovery.lean#L55)
- [`Recovery.postprocess`](proofs/Recovery.lean#L71)
- [`Recovery.overlap`](proofs/Recovery.lean#L88)
- [`Recovery.optimal_iff`](proofs/Recovery.lean#L107)
- [`Recovery.cover_iff`](proofs/Recovery.lean#L121)
- [`Recovery.budget_iff`](proofs/Recovery.lean#L137)
- [`Recovery.Plate.bump_bounds`](proofs/Recovery.lean#L177)
- [`Recovery.Plate.weights`](proofs/Recovery.lean#L186)
- [`Recovery.Plate.rational_bounds`](proofs/Recovery.lean#L194)
- [`Recovery.Plate.mesh_bounds`](proofs/Recovery.lean#L212)
- [`Recovery.Plate.mesh_mid`](proofs/Recovery.lean#L226)
- [`Recovery.Plate.true_minimum`](proofs/Recovery.lean#L233)
- [`Recovery.Plate.same_export`](proofs/Recovery.lean#L252)
- [`Recovery.Plate.conversion_bias`](proofs/Recovery.lean#L274)
- [`Recovery.Plate.probe_eq`](proofs/Recovery.lean#L299)
- [`Recovery.Plate.test`](proofs/Recovery.lean#L330)
- [`Recovery.Plate.upper`](proofs/Recovery.lean#L355)
- [`Recovery.Plate.witness`](proofs/Recovery.lean#L368)
- [`Recovery.Plate.sharp_table`](proofs/Recovery.lean#L389)
- [`Recovery.Plate.cost_at_10um`](proofs/Recovery.lean#L404)
- [`Recovery.Plate.source_exact`](proofs/Recovery.lean#L411)
- [`Recovery.Plate.rational_only`](proofs/Recovery.lean#L418)
- [`Recovery.Plate.decoder_bound`](proofs/Recovery.lean#L444)
- [`Recovery.Plate.mid_eq`](proofs/Recovery.lean#L469)
- [`Recovery.Plate.in_law`](proofs/Recovery.lean#L475)
- [`Recovery.Plate.hull_law`](proofs/Recovery.lean#L486)
- [`Recovery.Plate.blend_data`](proofs/Recovery.lean#L510)
- [`Recovery.Plate.affine_upper`](proofs/Recovery.lean#L527)
- [`Recovery.Plate.hull_sharp`](proofs/Recovery.lean#L534)
- [`Recovery.Plate.affine_lower`](proofs/Recovery.lean#L557)
- [`Recovery.Zones.detects_iff`](proofs/Recovery.lean#L593)
- [`Recovery.Zones.disjoint_cost`](proofs/Recovery.lean#L612)

## EditMemory

[Source](proofs/EditMemory.lean) · [R3 manuscript](papers/Research-03.md)

- [`EditMemory.card_bundle`](proofs/EditMemory.lean#L76)
- [`EditMemory.read_bundle`](proofs/EditMemory.lean#L90)
- [`EditMemory.run_bundle`](proofs/EditMemory.lean#L114)
- [`EditMemory.implement`](proofs/EditMemory.lean#L122)
- [`EditMemory.forward`](proofs/EditMemory.lean#L144)
- [`EditMemory.fit_live`](proofs/EditMemory.lean#L149)
- [`EditMemory.near_live`](proofs/EditMemory.lean#L154)
- [`EditMemory.unique_live`](proofs/EditMemory.lean#L161)
- [`EditMemory.mem_mask`](proofs/EditMemory.lean#L173)
- [`EditMemory.mask_start`](proofs/EditMemory.lean#L178)
- [`EditMemory.mask_grows`](proofs/EditMemory.lean#L183)
- [`EditMemory.fill`](proofs/EditMemory.lean#L192)
- [`EditMemory.padded`](proofs/EditMemory.lean#L212)
- [`EditMemory.mask_ok`](proofs/EditMemory.lean#L217)
- [`EditMemory.mem_tops`](proofs/EditMemory.lean#L241)
- [`EditMemory.dominated`](proofs/EditMemory.lean#L247)
- [`EditMemory.tops_cover`](proofs/EditMemory.lean#L259)
- [`EditMemory.realize`](proofs/EditMemory.lean#L268)
- [`EditMemory.necessary`](proofs/EditMemory.lean#L279)
- [`EditMemory.exact_budget`](proofs/EditMemory.lean#L307)
- [`EditMemory.coarsens_trans`](proofs/EditMemory.lean#L326)
- [`EditMemory.budget_mono`](proofs/EditMemory.lean#L335)
- [`EditMemory.some_budget`](proofs/EditMemory.lean#L352)
- [`EditMemory.pow_bound`](proofs/EditMemory.lean#L374)
- [`EditMemory.known_tag`](proofs/EditMemory.lean#L386)
- [`EditMemory.erased_tag`](proofs/EditMemory.lean#L427)
- [`EditMemory.Examples.two_costs`](proofs/EditMemory.lean#L466)
- [`EditMemory.Examples.ridge_bound`](proofs/EditMemory.lean#L493)
- [`EditMemory.Examples.ridge_nodes`](proofs/EditMemory.lean#L500)
- [`EditMemory.Examples.shape_sep`](proofs/EditMemory.lean#L515)
- [`EditMemory.Examples.shape_ok`](proofs/EditMemory.lean#L522)
- [`EditMemory.Examples.shape_costs`](proofs/EditMemory.lean#L534)
- [`EditMemory.Examples.count_sep`](proofs/EditMemory.lean#L544)
- [`EditMemory.Examples.count_ok`](proofs/EditMemory.lean#L551)
- [`EditMemory.Examples.count_costs`](proofs/EditMemory.lean#L557)
- [`EditMemory.Examples.sync_not_joint`](proofs/EditMemory.lean#L568)
- [`EditMemory.Examples.sync_costs`](proofs/EditMemory.lean#L575)
- [`EditMemory.Examples.count_tight`](proofs/EditMemory.lean#L600)
- [`EditMemory.Examples.inspection`](proofs/EditMemory.lean#L609)
- [`EditMemory.batch_iff`](proofs/EditMemory.lean#L624)
- [`EditMemory.pipeline`](proofs/EditMemory.lean#L643)
- [`EditMemory.after_weaker`](proofs/EditMemory.lean#L654)
- [`EditMemory.exact_invariant`](proofs/EditMemory.lean#L662)
- [`EditMemory.telescope`](proofs/EditMemory.lean#L668)
- [`EditMemory.Reversible.track_block`](proofs/EditMemory.lean#L709)
- [`EditMemory.Reversible.block_small`](proofs/EditMemory.lean#L714)
- [`EditMemory.Reversible.moves`](proofs/EditMemory.lean#L720)
- [`EditMemory.Reversible.bigger`](proofs/EditMemory.lean#L728)
- [`EditMemory.Reversible.top_image`](proofs/EditMemory.lean#L747)
- [`EditMemory.Reversible.reduce`](proofs/EditMemory.lean#L766)
- [`EditMemory.Reversible.build`](proofs/EditMemory.lean#L783)
- [`EditMemory.Reversible.orbit_budget`](proofs/EditMemory.lean#L809)
- [`EditMemory.Reversible.shift_rev`](proofs/EditMemory.lean#L828)
- [`EditMemory.Reversible.shift_all`](proofs/EditMemory.lean#L832)
- [`EditMemory.Reversible.translation_limit`](proofs/EditMemory.lean#L867)
- [`EditMemory.Reversible.clipped_limit`](proofs/EditMemory.lean#L892)

## ReviewB

[Source](proofs/ReviewB.lean) · [R4 manuscript](papers/Research-04.md)

- [`ReviewB.undo_word`](proofs/ReviewB.lean#L18)
- [`ReviewB.im_append`](proofs/ReviewB.lean#L31)
- [`ReviewB.min_pad`](proofs/ReviewB.lean#L35)
- [`ReviewB.perm_image`](proofs/ReviewB.lean#L48)
- [`ReviewB.reverse_test`](proofs/ReviewB.lean#L60)
- [`ReviewB.exact_step`](proofs/ReviewB.lean#L83)
- [`ReviewB.rank_reduce`](proofs/ReviewB.lean#L114)
- [`ReviewB.by_rank`](proofs/ReviewB.lean#L135)

## Constrained

[Source](proofs/Constrained.lean) · [R4 manuscript](papers/Research-04.md)

- [`Coupled.left_iff`](proofs/Constrained.lean#L39)
- [`Coupled.right_iff`](proofs/Constrained.lean#L40)
- [`Coupled.slots`](proofs/Constrained.lean#L46)
- [`Coupled.has_slot`](proofs/Constrained.lean#L64)
- [`Coupled.start_slot`](proofs/Constrained.lean#L76)
- [`Coupled.next_slot`](proofs/Constrained.lean#L86)
- [`Coupled.decode_ok`](proofs/Constrained.lean#L115)
- [`Coupled.construct`](proofs/Constrained.lean#L132)
- [`Coupled.mem_pairs`](proofs/Constrained.lean#L156)
- [`Coupled.extract`](proofs/Constrained.lean#L160)
- [`Coupled.realize`](proofs/Constrained.lean#L176)
- [`Coupled.distinct`](proofs/Constrained.lean#L190)
- [`Coupled.lower`](proofs/Constrained.lean#L207)
- [`Coupled.pair_budget`](proofs/Constrained.lean#L219)
- [`Coupled.refl`](proofs/Constrained.lean#L249)
- [`Coupled.trans`](proofs/Constrained.lean#L252)
- [`Coupled.single`](proofs/Constrained.lean#L258)
- [`Coupled.projected`](proofs/Constrained.lean#L265)
- [`Coupled.projection`](proofs/Constrained.lean#L273)
- [`Coupled.forced_push`](proofs/Constrained.lean#L280)
- [`Coupled.forward_closed`](proofs/Constrained.lean#L287)
- [`Coupled.must_pay`](proofs/Constrained.lean#L295)
- [`Coupled.possible_iff`](proofs/Constrained.lean#L301)
- [`Coupled.cut_good`](proofs/Constrained.lean#L320)
- [`Coupled.cut_strict`](proofs/Constrained.lean#L331)
- [`Coupled.left_charge`](proofs/Constrained.lean#L342)
- [`Coupled.right_charge`](proofs/Constrained.lean#L354)
- [`Coupled.no_extra`](proofs/Constrained.lean#L367)
- [`Coupled.trim_pairs`](proofs/Constrained.lean#L389)
- [`Coupled.indispensable`](proofs/Constrained.lean#L398)
- [`Coupled.thin_normal`](proofs/Constrained.lean#L413)
- [`Coupled.sink`](proofs/Constrained.lean#L449)
- [`Coupled.mem_orbit`](proofs/Constrained.lean#L466)
- [`Coupled.mem_base`](proofs/Constrained.lean#L469)
- [`Coupled.edge_of_optional`](proofs/Constrained.lean#L486)
- [`Coupled.member_part`](proofs/Constrained.lean#L514)
- [`Coupled.normal_packs`](proofs/Constrained.lean#L518)
- [`Coupled.packs_good`](proofs/Constrained.lean#L551)
- [`Coupled.gain_price`](proofs/Constrained.lean#L581)
- [`Coupled.gain_add`](proofs/Constrained.lean#L596)
- [`Coupled.component_projection`](proofs/Constrained.lean#L619)
- [`Coupled.packing_gain`](proofs/Constrained.lean#L641)
- [`Coupled.savings`](proofs/Constrained.lean#L662)
- [`Coupled.matching_budget`](proofs/Constrained.lean#L671)

## OneEdit

[Source](proofs/OneEdit.lean) · [R5 manuscript](papers/Research-05.md)

- [`OneEdit.idempotent`](proofs/OneEdit.lean#L84)
- [`OneEdit.singleton_start`](proofs/OneEdit.lean#L93)
- [`OneEdit.all_live`](proofs/OneEdit.lean#L96)
- [`OneEdit.separated`](proofs/OneEdit.lean#L102)
- [`OneEdit.safe_iff`](proofs/OneEdit.lean#L112)
- [`OneEdit.use_forces_buy`](proofs/OneEdit.lean#L129)
- [`OneEdit.edges_exact`](proofs/OneEdit.lean#L132)
- [`OneEdit.safe_next`](proofs/OneEdit.lean#L138)
- [`OneEdit.edge_depth`](proofs/OneEdit.lean#L159)
- [`OneEdit.left_parent`](proofs/OneEdit.lean#L162)
- [`OneEdit.right_parent`](proofs/OneEdit.lean#L168)
- [`OneEdit.offset_eq`](proofs/OneEdit.lean#L183)
- [`OneEdit.label_bound`](proofs/OneEdit.lean#L210)
- [`OneEdit.private_right`](proofs/OneEdit.lean#L217)
- [`OneEdit.base_tokens`](proofs/OneEdit.lean#L226)
- [`OneEdit.missed_is_single`](proofs/OneEdit.lean#L244)
- [`OneEdit.lower`](proofs/OneEdit.lean#L259)
- [`OneEdit.complete_cover`](proofs/OneEdit.lean#L276)
- [`OneEdit.plan_good`](proofs/OneEdit.lean#L297)
- [`OneEdit.upper`](proofs/OneEdit.lean#L322)
- [`OneEdit.exact_budget`](proofs/OneEdit.lean#L358)
- [`OneEdit.decision`](proofs/OneEdit.lean#L369)
- [`OneEdit.exact_cost`](proofs/OneEdit.lean#L375)
- [`OneEdit.has_min`](proofs/OneEdit.lean#L388)

## GeometryBoundary

[Source](proofs/GeometryBoundary.lean) · [R5 manuscript](papers/Research-05.md)

- [`GeometryBoundary.lands`](proofs/GeometryBoundary.lean#L31)
- [`GeometryBoundary.assembled`](proofs/GeometryBoundary.lean#L36)
- [`GeometryBoundary.distinct_layers`](proofs/GeometryBoundary.lean#L52)
- [`GeometryBoundary.unit_gain`](proofs/GeometryBoundary.lean#L66)
- [`GeometryBoundary.saving`](proofs/GeometryBoundary.lean#L73)
- [`GeometryBoundary.exclusive`](proofs/GeometryBoundary.lean#L82)
- [`GeometryBoundary.split_layers`](proofs/GeometryBoundary.lean#L115)
- [`GeometryBoundary.layer_budget`](proofs/GeometryBoundary.lean#L140)
- [`GeometryBoundary.blend_bound`](proofs/GeometryBoundary.lean#L164)
- [`GeometryBoundary.extrusion_idem`](proofs/GeometryBoundary.lean#L200)
- [`GeometryBoundary.commutes`](proofs/GeometryBoundary.lean#L203)
- [`GeometryBoundary.hits`](proofs/GeometryBoundary.lean#L209)
- [`GeometryBoundary.sep_lift`](proofs/GeometryBoundary.lean#L214)
- [`GeometryBoundary.line_safe`](proofs/GeometryBoundary.lean#L222)
- [`GeometryBoundary.surface_safe`](proofs/GeometryBoundary.lean#L226)
- [`GeometryBoundary.surface_budget`](proofs/GeometryBoundary.lean#L237)
- [`GeometryBoundary.geometry_decision`](proofs/GeometryBoundary.lean#L245)
- [`GeometryBoundary.fixed_forever`](proofs/GeometryBoundary.lean#L261)
- [`GeometryBoundary.spaced`](proofs/GeometryBoundary.lean#L269)
- [`GeometryBoundary.near_between`](proofs/GeometryBoundary.lean#L278)
- [`GeometryBoundary.consecutive`](proofs/GeometryBoundary.lean#L286)

## TwoReadings

[Source](proofs/TwoReadings.lean) · [R6 manuscript](papers/Research-06.md)

- [`TwoReadings.split_close`](proofs/TwoReadings.lean#L23)
- [`TwoReadings.via_point`](proofs/TwoReadings.lean#L38)
- [`TwoReadings.no_cross`](proofs/TwoReadings.lean#L47)
- [`TwoReadings.coincident_isolated`](proofs/TwoReadings.lean#L56)
- [`TwoReadings.diamond`](proofs/TwoReadings.lean#L60)
- [`TwoReadings.grid_exact`](proofs/TwoReadings.lean#L90)
- [`TwoReadings.parity_separation`](proofs/TwoReadings.lean#L115)
- [`TwoReadings.bands_apart`](proofs/TwoReadings.lean#L128)
- [`TwoReadings.within_band`](proofs/TwoReadings.lean#L135)
- [`TwoReadings.lands`](proofs/TwoReadings.lean#L139)
- [`TwoReadings.push_idem`](proofs/TwoReadings.lean#L144)
- [`TwoReadings.push_parity`](proofs/TwoReadings.lean#L147)
- [`TwoReadings.row_upper`](proofs/TwoReadings.lean#L167)
- [`TwoReadings.diag_size`](proofs/TwoReadings.lean#L190)
- [`TwoReadings.diag_match`](proofs/TwoReadings.lean#L197)
- [`TwoReadings.row_exact`](proofs/TwoReadings.lean#L205)
- [`TwoReadings.path_edges`](proofs/TwoReadings.lean#L230)
- [`TwoReadings.grid_neighbours`](proofs/TwoReadings.lean#L236)
- [`TwoReadings.repair`](proofs/TwoReadings.lean#L253)
- [`TwoReadings.count_eq`](proofs/TwoReadings.lean#L267)
- [`TwoReadings.decode`](proofs/TwoReadings.lean#L308)
- [`TwoReadings.encode`](proofs/TwoReadings.lean#L320)
- [`TwoReadings.exact_budget`](proofs/TwoReadings.lean#L337)
- [`TwoReadings.decision`](proofs/TwoReadings.lean#L341)
- [`TwoReadings.comb_edges`](proofs/TwoReadings.lean#L354)
- [`TwoReadings.translate_x`](proofs/TwoReadings.lean#L364)
- [`TwoReadings.folded_compatible`](proofs/TwoReadings.lean#L367)
- [`TwoReadings.affine_interior`](proofs/TwoReadings.lean#L380)
- [`TwoReadings.layer_grid`](proofs/TwoReadings.lean#L387)

## Fibers

[Source](proofs/Fibers.lean) · [R7 manuscript](papers/Research-07.md)

- [`Fibers.lock_subset`](proofs/Fibers.lean#L35)
- [`Fibers.lock_top`](proofs/Fibers.lean#L40)
- [`Fibers.expand_top`](proofs/Fibers.lean#L46)
- [`Fibers.lock_matching`](proofs/Fibers.lean#L52)
- [`Fibers.lock_size`](proofs/Fibers.lean#L65)
- [`Fibers.locked_paid`](proofs/Fibers.lean#L71)
- [`Fibers.lift_matching`](proofs/Fibers.lean#L80)
- [`Fibers.union_match`](proofs/Fibers.lean#L111)
- [`Fibers.gain_match`](proofs/Fibers.lean#L127)
- [`Fibers.erase_free`](proofs/Fibers.lean#L134)
- [`Fibers.clean`](proofs/Fibers.lean#L160)
- [`Fibers.residual_budget`](proofs/Fibers.lean#L193)
- [`Fibers.weighted_budget`](proofs/Fibers.lean#L222)
- [`Fibers.now`](proofs/Fibers.lean#L253)

## TwoPieces

[Source](proofs/TwoPieces.lean) · [R7 manuscript](papers/Research-07.md)

- [`TwoPieces.min_le_max_abs`](proofs/TwoPieces.lean#L25)
- [`TwoPieces.sorted_nonexp`](proofs/TwoPieces.lean#L32)
- [`TwoPieces.clipped_nonexp`](proofs/TwoPieces.lean#L39)
- [`TwoPieces.sort_fixed`](proofs/TwoPieces.lean#L45)
- [`TwoPieces.clip_fixed`](proofs/TwoPieces.lean#L56)
- [`TwoPieces.sort_idem`](proofs/TwoPieces.lean#L67)
- [`TwoPieces.clip_idem`](proofs/TwoPieces.lean#L70)
- [`TwoPieces.sort_single`](proofs/TwoPieces.lean#L73)
- [`TwoPieces.clip_image`](proofs/TwoPieces.lean#L84)
- [`TwoPieces.clip_many`](proofs/TwoPieces.lean#L90)
- [`TwoPieces.contracting`](proofs/TwoPieces.lean#L104)
- [`TwoPieces.task_inj`](proofs/TwoPieces.lean#L110)
- [`TwoPieces.sparse_of_single`](proofs/TwoPieces.lean#L118)
- [`TwoPieces.sort_budget`](proofs/TwoPieces.lean#L128)
- [`TwoPieces.normal_cases`](proofs/TwoPieces.lean#L147)
- [`TwoPieces.outside_injective`](proofs/TwoPieces.lean#L160)

## Reserve

[Source](proofs/Reserve.lean) · [R7 manuscript](papers/Research-07.md)

- [`Reserve.cut_sub`](proofs/Reserve.lean#L25)
- [`Reserve.cut_size`](proofs/Reserve.lean#L28)
- [`Reserve.cut_match`](proofs/Reserve.lean#L40)
- [`Reserve.avoid_both`](proofs/Reserve.lean#L59)
- [`Reserve.losses`](proofs/Reserve.lean#L103)

## InitialTests

[Source](proofs/InitialTests.lean) · [R8 manuscript](papers/Research-08.md)

- [`InitialTests.still_trim`](proofs/InitialTests.lean#L38)
- [`InitialTests.still_sep`](proofs/InitialTests.lean#L46)
- [`InitialTests.noise_product`](proofs/InitialTests.lean#L48)
- [`InitialTests.initial_budget`](proofs/InitialTests.lean#L83)
- [`InitialTests.downward`](proofs/InitialTests.lean#L100)
- [`InitialTests.extract_min`](proofs/InitialTests.lean#L109)
- [`InitialTests.hitting_budget`](proofs/InitialTests.lean#L122)
- [`InitialTests.more_tests`](proofs/InitialTests.lean#L138)
- [`InitialTests.pair_bound`](proofs/InitialTests.lean#L151)
- [`InitialTests.obstruction_bound`](proofs/InitialTests.lean#L156)

## SamplePatch

[Source](proofs/SamplePatch.lean) · [R8 manuscript](papers/Research-08.md)

- [`SamplePatch.bezier`](proofs/SamplePatch.lean#L20)
- [`SamplePatch.corners`](proofs/SamplePatch.lean#L26)
- [`SamplePatch.shape`](proofs/SamplePatch.lean#L30)
- [`SamplePatch.arch`](proofs/SamplePatch.lean#L35)
- [`SamplePatch.longitudinal`](proofs/SamplePatch.lean#L39)
- [`SamplePatch.vertical_edge`](proofs/SamplePatch.lean#L48)
- [`SamplePatch.rail`](proofs/SamplePatch.lean#L72)
- [`SamplePatch.ends`](proofs/SamplePatch.lean#L77)
- [`SamplePatch.probes`](proofs/SamplePatch.lean#L94)
- [`SamplePatch.common_readout`](proofs/SamplePatch.lean#L103)

## TwoLayers

[Source](proofs/TwoLayers.lean) · [R8 manuscript](papers/Research-08.md)

- [`TwoLayers.projection_counts`](proofs/TwoLayers.lean#L13)
- [`TwoLayers.lower`](proofs/TwoLayers.lean#L23)
- [`TwoLayers.perfect`](proofs/TwoLayers.lean#L29)
- [`TwoLayers.hall`](proofs/TwoLayers.lean#L43)
- [`TwoLayers.add_one`](proofs/TwoLayers.lean#L66)
- [`TwoLayers.locked_lower`](proofs/TwoLayers.lean#L98)
- [`TwoLayers.select_gap`](proofs/TwoLayers.lean#L111)
- [`TwoLayers.fill_bound`](proofs/TwoLayers.lean#L125)
- [`TwoLayers.exact_budget`](proofs/TwoLayers.lean#L143)

## MenuOrder

[Source](proofs/MenuOrder.lean) · [R8 manuscript](papers/Research-08.md)

- [`MenuOrder.same_choice`](proofs/MenuOrder.lean#L25)
- [`MenuOrder.separated_prices`](proofs/MenuOrder.lean#L32)
- [`MenuOrder.price_iff`](proofs/MenuOrder.lean#L61)
- [`MenuOrder.interface_iff`](proofs/MenuOrder.lean#L79)

## EditVerdict

[Source](proofs/EditVerdict.lean) · [R9 manuscript](papers/Research-09.md)

- [`EditVerdict.table_iff`](proofs/EditVerdict.lean#L30)
- [`EditVerdict.impossible`](proofs/EditVerdict.lean#L43)
- [`EditVerdict.common_answer`](proofs/EditVerdict.lean#L59)
- [`EditVerdict.lock`](proofs/EditVerdict.lean#L95)
- [`EditVerdict.all_solutions`](proofs/EditVerdict.lean#L100)
- [`EditVerdict.no_margin`](proofs/EditVerdict.lean#L113)
- [`EditVerdict.boundary`](proofs/EditVerdict.lean#L116)

## WindowTable

[Source](proofs/WindowTable.lean) · [R9 manuscript](papers/Research-09.md)

- [`WindowTable.gap`](proofs/WindowTable.lean#L17)
- [`WindowTable.shift`](proofs/WindowTable.lean#L36)
- [`WindowTable.prefix_bound`](proofs/WindowTable.lean#L57)
- [`WindowTable.no_late_crossing`](proofs/WindowTable.lean#L71)
- [`WindowTable.first_gap`](proofs/WindowTable.lean#L98)
- [`WindowTable.rigidity`](proofs/WindowTable.lean#L121)
- [`WindowTable.separated_grid`](proofs/WindowTable.lean#L157)
- [`WindowTable.strict_span`](proofs/WindowTable.lean#L167)
- [`WindowTable.final_width`](proofs/WindowTable.lean#L174)

## StopPatch

[Source](proofs/StopPatch.lean) · [R9 manuscript](papers/Research-09.md)

- [`StopPatch.bezier`](proofs/StopPatch.lean#L15)
- [`StopPatch.corner`](proofs/StopPatch.lean#L21)
- [`StopPatch.stop`](proofs/StopPatch.lean#L25)
- [`StopPatch.read`](proofs/StopPatch.lean#L29)
- [`StopPatch.projection`](proofs/StopPatch.lean#L38)
- [`StopPatch.free_motion`](proofs/StopPatch.lean#L56)
- [`StopPatch.previous_center`](proofs/StopPatch.lean#L62)
- [`StopPatch.indistinguishable`](proofs/StopPatch.lean#L69)

## CriticalTable

[Source](proofs/CriticalTable.lean) · [R9 manuscript](papers/Research-09.md)

- [`CriticalTable.sharp`](proofs/CriticalTable.lean#L18)

## CutShell

[Source](proofs/CutShell.lean) · [R10 manuscript](papers/Research-10.md)

- [`CutShell.actual`](proofs/CutShell.lean#L37)
- [`CutShell.near_le`](proofs/CutShell.lean#L41)
- [`CutShell.coord`](proofs/CutShell.lean#L47)
- [`CutShell.slide`](proofs/CutShell.lean#L52)
- [`CutShell.move`](proofs/CutShell.lean#L66)
- [`CutShell.meridian`](proofs/CutShell.lean#L94)
- [`CutShell.one_way`](proofs/CutShell.lean#L115)
- [`CutShell.at_fixed_command`](proofs/CutShell.lean#L130)

## VisibleCode

[Source](proofs/VisibleCode.lean) · [R10 manuscript](papers/Research-10.md)

- [`VisibleCode.diameter`](proofs/VisibleCode.lean#L17)
- [`VisibleCode.signs`](proofs/VisibleCode.lean#L54)
- [`VisibleCode.endpoints`](proofs/VisibleCode.lean#L58)
- [`VisibleCode.bounded`](proofs/VisibleCode.lean#L66)
- [`VisibleCode.task_metric`](proofs/VisibleCode.lean#L74)
- [`VisibleCode.fixed_probe`](proofs/VisibleCode.lean#L88)
- [`VisibleCode.far`](proofs/VisibleCode.lean#L100)
- [`VisibleCode.attain`](proofs/VisibleCode.lean#L105)
- [`VisibleCode.corners`](proofs/VisibleCode.lean#L115)
- [`VisibleCode.box_budget`](proofs/VisibleCode.lean#L125)

## StaticShell

[Source](proofs/StaticShell.lean) · [R10 manuscript](papers/Research-10.md)

- [`StaticShell.bin`](proofs/StaticShell.lean#L16)
- [`StaticShell.line_budget`](proofs/StaticShell.lean#L31)
- [`StaticShell.regular_record`](proofs/StaticShell.lean#L73)
- [`StaticShell.clipped`](proofs/StaticShell.lean#L84)
- [`StaticShell.realized`](proofs/StaticShell.lean#L101)
- [`StaticShell.exact_budget`](proofs/StaticShell.lean#L113)

## ExportField

[Source](proofs/ExportField.lean) · [R10 manuscript](papers/Research-10.md)

- [`ExportField.hit_twice`](proofs/ExportField.lean#L21)
- [`ExportField.tag_lower`](proofs/ExportField.lean#L29)
- [`ExportField.tag_upper`](proofs/ExportField.lean#L78)

## ProbeDesign

[Source](proofs/ProbeDesign.lean) · [R11 manuscript](papers/Research-11.md)

- [`ProbeDesign.overlap`](proofs/ProbeDesign.lean#L18)
- [`ProbeDesign.criterion`](proofs/ProbeDesign.lean#L31)
- [`ProbeDesign.one_side`](proofs/ProbeDesign.lean#L58)
- [`ProbeDesign.anchored`](proofs/ProbeDesign.lean#L74)
- [`ProbeDesign.window_obstacle`](proofs/ProbeDesign.lean#L81)
- [`ProbeDesign.equality_flank`](proofs/ProbeDesign.lean#L91)

## ShellPlan

[Source](proofs/ShellPlan.lean) · [R11 manuscript](papers/Research-11.md)

- [`ShellPlan.limits`](proofs/ShellPlan.lean#L12)
- [`ShellPlan.valid_all`](proofs/ShellPlan.lean#L22)
- [`ShellPlan.right_side`](proofs/ShellPlan.lean#L30)
- [`ShellPlan.ramps`](proofs/ShellPlan.lean#L38)
- [`ShellPlan.original`](proofs/ShellPlan.lean#L76)
- [`ShellPlan.narrower`](proofs/ShellPlan.lean#L82)
- [`ShellPlan.no_single_command`](proofs/ShellPlan.lean#L91)

## DecisiveProbes

[Source](proofs/DecisiveProbes.lean) · [R11 manuscript](papers/Research-11.md)

- [`DecisiveProbes.necessary`](proofs/DecisiveProbes.lean#L16)
- [`DecisiveProbes.one_landmark`](proofs/DecisiveProbes.lean#L40)
- [`DecisiveProbes.need_two`](proofs/DecisiveProbes.lean#L52)

## ProbeSimulation

[Source](proofs/ProbeSimulation.lean) · [R11 manuscript](papers/Research-11.md)

- [`ProbeSimulation.simulate`](proofs/ProbeSimulation.lean#L14)
- [`ProbeSimulation.fixed`](proofs/ProbeSimulation.lean#L24)
- [`ProbeSimulation.original`](proofs/ProbeSimulation.lean#L33)

## Sweep

[Source](proofs/Sweep.lean) · [R11 manuscript](papers/Research-11.md)

- [`Sweep.slide_height`](proofs/Sweep.lean#L12)
- [`Sweep.directed`](proofs/Sweep.lean#L25)
- [`Sweep.dominance`](proofs/Sweep.lean#L58)
- [`Sweep.symmetric`](proofs/Sweep.lean#L66)
- [`Sweep.collision`](proofs/Sweep.lean#L81)

## MinimaxPair

[Source](proofs/MinimaxPair.lean) · [R11 manuscript](papers/Research-11.md)

- [`MinimaxPair.small`](proofs/MinimaxPair.lean#L20)
- [`MinimaxPair.direct`](proofs/MinimaxPair.lean#L26)
- [`MinimaxPair.start`](proofs/MinimaxPair.lean#L47)
- [`MinimaxPair.sweep`](proofs/MinimaxPair.lean#L60)
- [`MinimaxPair.sorted`](proofs/MinimaxPair.lean#L87)
- [`MinimaxPair.ordered`](proofs/MinimaxPair.lean#L128)
- [`MinimaxPair.any_pair`](proofs/MinimaxPair.lean#L147)
- [`MinimaxPair.lower`](proofs/MinimaxPair.lean#L153)

## GraphProbe

[Source](proofs/GraphProbe.lean) · [R12 manuscript](papers/Research-12.md)

- [`GraphProbe.dsq`](proofs/GraphProbe.lean#L37)
- [`GraphProbe.fsq`](proofs/GraphProbe.lean#L41)
- [`GraphProbe.slope_of_lipschitz`](proofs/GraphProbe.lean#L44)
- [`GraphProbe.ray_distance`](proofs/GraphProbe.lean#L62)
- [`GraphProbe.gain`](proofs/GraphProbe.lean#L77)
- [`GraphProbe.upper`](proofs/GraphProbe.lean#L118)
- [`GraphProbe.gap_lower`](proofs/GraphProbe.lean#L133)

## TiltProbe

[Source](proofs/TiltProbe.lean) · [R12 manuscript](papers/Research-12.md)

- [`TiltProbe.expansion`](proofs/TiltProbe.lean#L15)
- [`TiltProbe.comparison`](proofs/TiltProbe.lean#L20)
- [`TiltProbe.reference`](proofs/TiltProbe.lean#L31)
- [`TiltProbe.footprint`](proofs/TiltProbe.lean#L41)
- [`TiltProbe.null_band`](proofs/TiltProbe.lean#L59)

## SectionBound

[Source](proofs/SectionBound.lean) · [R12 manuscript](papers/Research-12.md)

- [`SectionBound.nominal`](proofs/SectionBound.lean#L12)
- [`SectionBound.task`](proofs/SectionBound.lean#L32)

## HiddenPocket

[Source](proofs/HiddenPocket.lean) · [R12 manuscript](papers/Research-12.md)

- [`HiddenPocket.deep`](proofs/HiddenPocket.lean#L18)
- [`HiddenPocket.rim`](proofs/HiddenPocket.lean#L26)
- [`HiddenPocket.invisible`](proofs/HiddenPocket.lean#L36)
- [`HiddenPocket.witness`](proofs/HiddenPocket.lean#L52)

## HeightBox

[Source](proofs/HeightBox.lean) · [R12 manuscript](papers/Research-12.md)

- [`HeightBox.matching`](proofs/HeightBox.lean#L15)
- [`HeightBox.interval`](proofs/HeightBox.lean#L56)

## AdaptiveRows

[Source](proofs/AdaptiveRows.lean) · [R12 manuscript](papers/Research-12.md)

- [`AdaptiveRows.zero`](proofs/AdaptiveRows.lean#L16)
- [`AdaptiveRows.kernel`](proofs/AdaptiveRows.lean#L22)
- [`AdaptiveRows.scale`](proofs/AdaptiveRows.lean#L77)
- [`AdaptiveRows.adaptive`](proofs/AdaptiveRows.lean#L102)

## BlendKnot

[Source](proofs/BlendKnot.lean) · [R13 manuscript](papers/Research-13.md)

- [`BlendKnot.lip`](proofs/BlendKnot.lean#L29)
- [`BlendKnot.shy`](proofs/BlendKnot.lean#L39)
- [`BlendKnot.bridge`](proofs/BlendKnot.lean#L64)
- [`BlendKnot.mandatory`](proofs/BlendKnot.lean#L114)

## SeamCell

[Source](proofs/SeamCell.lean) · [R13 manuscript](papers/Research-13.md)

- [`SeamCell.capBound`](proofs/SeamCell.lean#L22)
- [`SeamCell.toBand`](proofs/SeamCell.lean#L26)
- [`SeamCell.lead`](proofs/SeamCell.lean#L38)
- [`SeamCell.edge`](proofs/SeamCell.lean#L43)
- [`SeamCell.match_now`](proofs/SeamCell.lean#L52)
- [`SeamCell.high_close`](proofs/SeamCell.lean#L87)
- [`SeamCell.low_far`](proofs/SeamCell.lean#L106)
- [`SeamCell.now`](proofs/SeamCell.lean#L131)
- [`SeamCell.flat`](proofs/SeamCell.lean#L135)
- [`SeamCell.separate`](proofs/SeamCell.lean#L139)

## CellCost

[Source](proofs/CellCost.lean) · [R13 manuscript](papers/Research-13.md)

- [`CellCost.radius`](proofs/CellCost.lean#L13)
- [`CellCost.witness`](proofs/CellCost.lean#L29)
- [`CellCost.transcript`](proofs/CellCost.lean#L49)
- [`CellCost.lower`](proofs/CellCost.lean#L62)

## OffsetBound

[Source](proofs/OffsetBound.lean) · [R13 manuscript](papers/Research-13.md)

- [`OffsetBound.support`](proofs/OffsetBound.lean#L13)
- [`OffsetBound.linearCost`](proofs/OffsetBound.lean#L39)
- [`OffsetBound.diagonal`](proofs/OffsetBound.lean#L51)

## FiveTerrain

[Source](proofs/FiveTerrain.lean) · [R14 manuscript](papers/Research-14.md)

- [`FiveTerrain.atBody`](proofs/FiveTerrain.lean#L27)
- [`FiveTerrain.far`](proofs/FiveTerrain.lean#L34)
- [`FiveTerrain.zero`](proofs/FiveTerrain.lean#L41)
- [`FiveTerrain.distSq`](proofs/FiveTerrain.lean#L46)
- [`FiveTerrain.plane`](proofs/FiveTerrain.lean#L50)
- [`FiveTerrain.cut_lower`](proofs/FiveTerrain.lean#L64)
- [`FiveTerrain.sample`](proofs/FiveTerrain.lean#L75)
- [`FiveTerrain.fan_Q`](proofs/FiveTerrain.lean#L86)
- [`FiveTerrain.trueRadius`](proofs/FiveTerrain.lean#L88)
- [`FiveTerrain.intersection`](proofs/FiveTerrain.lean#L103)
- [`FiveTerrain.falseRejection`](proofs/FiveTerrain.lean#L130)

## FiveGlobal

[Source](proofs/FiveGlobal.lean) · [R14 manuscript](papers/Research-14.md)

- [`FiveGlobal.nested`](proofs/FiveGlobal.lean#L9)
- [`FiveGlobal.match_cut`](proofs/FiveGlobal.lean#L16)
- [`FiveGlobal.tri`](proofs/FiveGlobal.lean#L54)
- [`FiveGlobal.envelope`](proofs/FiveGlobal.lean#L75)
- [`FiveGlobal.all_space`](proofs/FiveGlobal.lean#L92)

## TerrainRange

[Source](proofs/TerrainRange.lean) · [R14 manuscript](papers/Research-14.md)

- [`TerrainRange.transport`](proofs/TerrainRange.lean#L10)
- [`TerrainRange.oneWay`](proofs/TerrainRange.lean#L17)
- [`TerrainRange.allQueries`](proofs/TerrainRange.lean#L30)
- [`TerrainRange.bottleneck`](proofs/TerrainRange.lean#L42)
- [`TerrainRange.profile`](proofs/TerrainRange.lean#L54)

## Bent15

[Source](proofs/Bent15.lean) · [R15 manuscript](papers/Research-15.md)

- [`Bent15.nodal`](proofs/Bent15.lean#L17)
- [`Bent15.range`](proofs/Bent15.lean#L23)
- [`Bent15.pre_delta`](proofs/Bent15.lean#L45)
- [`Bent15.vertical`](proofs/Bent15.lean#L60)
- [`Bent15.common`](proofs/Bent15.lean#L79)
- [`Bent15.fail_high`](proofs/Bent15.lean#L89)
- [`Bent15.pass_low`](proofs/Bent15.lean#L97)
- [`Bent15.opposite`](proofs/Bent15.lean#L142)

## Bore15

[Source](proofs/Bore15.lean) · [R15 manuscript](papers/Research-15.md)

- [`Bore15.complete`](proofs/Bore15.lean#L10)
- [`Bore15.radial`](proofs/Bore15.lean#L17)
- [`Bore15.angular`](proofs/Bore15.lean#L26)
- [`Bore15.tip`](proofs/Bore15.lean#L34)
- [`Bore15.strict_hit`](proofs/Bore15.lean#L44)

## Budget15

[Source](proofs/Budget15.lean) · [R15 manuscript](papers/Research-15.md)

- [`Budget15.replay`](proofs/Budget15.lean#L27)
- [`Budget15.necessary`](proofs/Budget15.lean#L38)
- [`Budget15.peel`](proofs/Budget15.lean#L66)
- [`Budget15.frontier`](proofs/Budget15.lean#L87)

## Decision15

[Source](proofs/Decision15.lean) · [R15 manuscript](papers/Research-15.md)

- [`Decision15.sound`](proofs/Decision15.lean#L21)
- [`Decision15.equal_min`](proofs/Decision15.lean#L45)
- [`Decision15.equal_max`](proofs/Decision15.lean#L47)
- [`Decision15.undecided_example`](proofs/Decision15.lean#L50)
- [`Decision15.child`](proofs/Decision15.lean#L61)

## Axis16

[Source](proofs/Axis16.lean) · [R16 manuscript](papers/Research-16.md)

- [`Axis16.slack`](proofs/Axis16.lean#L12)
- [`Axis16.no_straddle`](proofs/Axis16.lean#L38)
- [`Axis16.projection`](proofs/Axis16.lean#L48)
- [`Axis16.transfer`](proofs/Axis16.lean#L58)

## Frontier16

[Source](proofs/Frontier16.lean) · [R16 manuscript](papers/Research-16.md)

- [`Frontier16.remove`](proofs/Frontier16.lean#L17)
- [`Frontier16.impossible`](proofs/Frontier16.lean#L35)
- [`Frontier16.left_closed`](proofs/Frontier16.lean#L69)

## History16

[Source](proofs/History16.lean) · [R16 manuscript](papers/Research-16.md)

- [`History16.cone_slope`](proofs/History16.lean#L18)
- [`History16.min_slope`](proofs/History16.lean#L23)
- [`History16.reference`](proofs/History16.lean#L32)
- [`History16.witness`](proofs/History16.lean#L41)
- [`History16.compatible_tip`](proofs/History16.lean#L63)
- [`History16.inherited`](proofs/History16.lean#L74)
- [`History16.material_union`](proofs/History16.lean#L79)

## Lattice16

[Source](proofs/Lattice16.lean) · [R16 manuscript](papers/Research-16.md)

- [`Lattice16.meet`](proofs/Lattice16.lean#L11)
- [`Lattice16.between`](proofs/Lattice16.lean#L18)
- [`Lattice16.rebuilt`](proofs/Lattice16.lean#L24)
- [`Lattice16.cap`](proofs/Lattice16.lean#L38)

## Active17

[Source](proofs/Active17.lean) · [R17 manuscript](papers/Research-17.md)

- [`Active17.overlap`](proofs/Active17.lean#L17)
- [`Active17.slide_arc`](proofs/Active17.lean#L23)
- [`Active17.common_first`](proofs/Active17.lean#L58)
- [`Active17.projected`](proofs/Active17.lean#L82)

## Trim17

[Source](proofs/Trim17.lean) · [R17 manuscript](papers/Research-17.md)

- [`Trim17.gain`](proofs/Trim17.lean#L17)
- [`Trim17.radial`](proofs/Trim17.lean#L21)
- [`Trim17.angular`](proofs/Trim17.lean#L32)
- [`Trim17.full_bound`](proofs/Trim17.lean#L39)
- [`Trim17.lift`](proofs/Trim17.lean#L54)
- [`Trim17.slot`](proofs/Trim17.lean#L76)
- [`Trim17.impossible_pair`](proofs/Trim17.lean#L83)

## Pack18

[Source](proofs/Pack18.lean) · [R18 manuscript](papers/Research-18.md)

- [`Pack18.replay`](proofs/Pack18.lean#L27)
- [`Pack18.forced`](proofs/Pack18.lean#L36)
- [`Pack18.one`](proofs/Pack18.lean#L47)
- [`Pack18.two`](proofs/Pack18.lean#L52)
- [`Pack18.disjoint`](proofs/Pack18.lean#L68)
- [`Pack18.center`](proofs/Pack18.lean#L84)
- [`Pack18.upper_reply`](proofs/Pack18.lean#L90)

## Rim18

[Source](proofs/Rim18.lean) · [R18 manuscript](papers/Research-18.md)

- [`Rim18.cancel`](proofs/Rim18.lean#L17)
- [`Rim18.better_left`](proofs/Rim18.lean#L28)
- [`Rim18.rim`](proofs/Rim18.lean#L57)
- [`Rim18.decisive`](proofs/Rim18.lean#L70)

## Safe19

[Source](proofs/Safe19.lean) · [R19 manuscript](papers/Research-19.md)

- [`Safe19.mask_majorant`](proofs/Safe19.lean#L12)
- [`Safe19.upper_cut`](proofs/Safe19.lean#L31)
- [`Safe19.high_survivor`](proofs/Safe19.lean#L38)
- [`Safe19.cheap_survivor`](proofs/Safe19.lean#L51)
- [`Safe19.path_cost`](proofs/Safe19.lean#L57)
- [`Safe19.nonvacuous`](proofs/Safe19.lean#L85)

## Solid20

[Source](proofs/Solid20.lean) · [R20 manuscript](papers/Research-20.md)

- [`Solid20.observation`](proofs/Solid20.lean#L11)
- [`Solid20.homogeneous`](proofs/Solid20.lean#L17)
- [`Solid20.plane`](proofs/Solid20.lean#L23)
- [`Solid20.whole_cell`](proofs/Solid20.lean#L29)
- [`Solid20.subtract_two`](proofs/Solid20.lean#L52)
- [`Solid20.no_vacuity`](proofs/Solid20.lean#L62)
- [`Solid20.joint_gap`](proofs/Solid20.lean#L67)

## Ray21

[Source](proofs/Ray21.lean) · [R21 manuscript](papers/Research-21.md)

- [`Ray21.segment_le`](proofs/Ray21.lean#L11)
- [`Ray21.same_bucket`](proofs/Ray21.lean#L21)
- [`Ray21.clear_tail`](proofs/Ray21.lean#L25)
- [`Ray21.common_escape`](proofs/Ray21.lean#L31)
- [`Ray21.ray_criterion`](proofs/Ray21.lean#L57)
- [`Ray21.finite_separation`](proofs/Ray21.lean#L69)

## Cut22

[Source](proofs/Cut22.lean) · [R22 manuscript](papers/Research-22.md)

- [`Cut22.sharp_cut`](proofs/Cut22.lean#L13)
- [`Cut22.no_right_jump`](proofs/Cut22.lean#L35)
- [`Cut22.indistinguishable`](proofs/Cut22.lean#L43)
- [`Cut22.two_per_group`](proofs/Cut22.lean#L53)
- [`Cut22.promised`](proofs/Cut22.lean#L89)
- [`Cut22.review_zone`](proofs/Cut22.lean#L92)

## Bridge22

[Source](proofs/Bridge22.lean) · [R22 manuscript](papers/Research-22.md)

- [`R22Bridge.review_upper`](proofs/Bridge22.lean#L8)
- [`R22Bridge.review_both`](proofs/Bridge22.lean#L12)
- [`R22Bridge.separate`](proofs/Bridge22.lean#L34)
- [`R22Bridge.path_groups`](proofs/Bridge22.lean#L45)
- [`R22Bridge.path_cut`](proofs/Bridge22.lean#L63)

## Width23

[Source](proofs/Width23.lean) · [R23 manuscript](papers/Research-23.md)

- [`Width23.short_kernel`](proofs/Width23.lean#L61)
- [`Width23.accepting_path`](proofs/Width23.lean#L79)
- [`Width23.dominance`](proofs/Width23.lean#L92)
- [`Width23.sign_escape`](proofs/Width23.lean#L107)
- [`Width23.cube_path`](proofs/Width23.lean#L123)
- [`Width23.diameter_stop`](proofs/Width23.lean#L145)

## Brackets24

[Source](proofs/Brackets24.lean) · [R24 manuscript](papers/Research-24.md)

- [`Brackets24.same_side`](proofs/Brackets24.lean#L13)
- [`Brackets24.interval_split`](proofs/Brackets24.lean#L21)
- [`Brackets24.local_cut`](proofs/Brackets24.lean#L35)
- [`Brackets24.gap_from_nominal`](proofs/Brackets24.lean#L47)
- [`Brackets24.spare_phase`](proofs/Brackets24.lean#L58)
- [`Brackets24.lift_bad`](proofs/Brackets24.lean#L93)
- [`Brackets24.rectangle`](proofs/Brackets24.lean#L102)
- [`Brackets24.tradeoff`](proofs/Brackets24.lean#L112)

## Addresses25

[Source](proofs/Addresses25.lean) · [R25 manuscript](papers/Research-25.md)

- [`Addresses25.between_codes`](proofs/Addresses25.lean#L11)
- [`Addresses25.slice_kill`](proofs/Addresses25.lean#L25)
- [`Addresses25.two_strips`](proofs/Addresses25.lean#L30)
- [`Addresses25.singleton_obstruction`](proofs/Addresses25.lean#L44)
- [`Addresses25.square_lift`](proofs/Addresses25.lean#L53)
- [`Addresses25.chord`](proofs/Addresses25.lean#L56)
- [`Addresses25.pair_axis`](proofs/Addresses25.lean#L63)
- [`Addresses25.square_14`](proofs/Addresses25.lean#L74)

## Signs26

[Source](proofs/Signs26.lean) · [R26 manuscript](papers/Research-26.md)

- [`Signs26.review_cut`](proofs/Signs26.lean#L11)
- [`Signs26.promised_cut`](proofs/Signs26.lean#L26)
- [`Signs26.cross`](proofs/Signs26.lean#L38)
- [`Signs26.binary_side`](proofs/Signs26.lean#L47)
- [`Signs26.boundary_cell`](proofs/Signs26.lean#L53)
- [`Signs26.lattice_side`](proofs/Signs26.lean#L60)
- [`Signs26.next_capacity`](proofs/Signs26.lean#L69)
- [`Signs26.phase`](proofs/Signs26.lean#L73)

## Coupled27

[Source](proofs/Coupled27.lean) · [R27 manuscript](papers/Research-27.md)

- [`Coupled27.sheet`](proofs/Coupled27.lean#L9)
- [`Coupled27.cut_hi`](proofs/Coupled27.lean#L14)
- [`Coupled27.cut_lo`](proofs/Coupled27.lean#L21)
- [`Coupled27.force_bad`](proofs/Coupled27.lean#L29)
- [`Coupled27.force_good`](proofs/Coupled27.lean#L35)
- [`Coupled27.inside`](proofs/Coupled27.lean#L42)
- [`Coupled27.dual_step`](proofs/Coupled27.lean#L56)
- [`Coupled27.null_shift`](proofs/Coupled27.lean#L63)
- [`Coupled27.subfamily`](proofs/Coupled27.lean#L72)
- [`Coupled27.no_switch`](proofs/Coupled27.lean#L83)
- [`Coupled27.simultaneous`](proofs/Coupled27.lean#L96)

## Bands28

[Source](proofs/Bands28.lean) · [R28 manuscript](papers/Research-28.md)

- [`Bands28.invisible_iff`](proofs/Bands28.lean#L9)
- [`Bands28.shared_mask`](proofs/Bands28.lean#L21)
- [`Bands28.normalized`](proofs/Bands28.lean#L27)
- [`Bands28.shared_gap`](proofs/Bands28.lean#L41)
- [`Bands28.certified_fail`](proofs/Bands28.lean#L46)
- [`Bands28.certified_pass`](proofs/Bands28.lean#L52)
- [`Bands28.certified_review`](proofs/Bands28.lean#L58)
- [`Bands28.joint_budget`](proofs/Bands28.lean#L74)
- [`Bands28.support`](proofs/Bands28.lean#L84)
- [`Bands28.between`](proofs/Bands28.lean#L93)
- [`Bands28.pole`](proofs/Bands28.lean#L106)
- [`Bands28.promise_hi`](proofs/Bands28.lean#L117)
- [`Bands28.promise_lo`](proofs/Bands28.lean#L129)

## Equiv29

[Source](proofs/Equiv29.lean) · [R29 manuscript](papers/Research-29.md)

- [`Equiv29.lift_stop`](proofs/Equiv29.lean#L19)
- [`Equiv29.simulate`](proofs/Equiv29.lean#L27)
- [`Equiv29.same_budget`](proofs/Equiv29.lean#L50)
- [`Equiv29.coarse_action`](proofs/Equiv29.lean#L56)
- [`Equiv29.collision`](proofs/Equiv29.lean#L66)
- [`Equiv29.same_support`](proofs/Equiv29.lean#L73)
- [`Equiv29.shared_residual`](proofs/Equiv29.lean#L87)
- [`Equiv29.reuse_guard`](proofs/Equiv29.lean#L92)
- [`Equiv29.normalize_noise`](proofs/Equiv29.lean#L98)
- [`Equiv29.resolution`](proofs/Equiv29.lean#L104)

## Glued30

[Source](proofs/Glued30.lean) · [R30 manuscript](papers/Research-30.md)

- [`Glued30.carry`](proofs/Glued30.lean#L14)
- [`Glued30.compress_sites`](proofs/Glued30.lean#L26)
- [`Glued30.threshold_test`](proofs/Glued30.lean#L35)
- [`Glued30.positive_weight`](proofs/Glued30.lean#L50)
- [`Glued30.clear_cut`](proofs/Glued30.lean#L54)
- [`Glued30.monotone_bump`](proofs/Glued30.lean#L59)
- [`Glued30.joint_bad`](proofs/Glued30.lean#L65)
- [`Glued30.disk_center`](proofs/Glued30.lean#L71)
- [`Glued30.disk_shift`](proofs/Glued30.lean#L74)
- [`Glued30.prefix_right`](proofs/Glued30.lean#L81)

## Bridge31

[Source](proofs/Bridge31.lean) · [R31 manuscript](papers/Research-31.md)

- [`Bridge31.ends`](proofs/Bridge31.lean#L10)
- [`Bridge31.false_tie`](proofs/Bridge31.lean#L14)
- [`Bridge31.constant_pair`](proofs/Bridge31.lean#L22)
- [`Bridge31.counterexample`](proofs/Bridge31.lean#L27)
- [`Bridge31.dpos`](proofs/Bridge31.lean#L40)
- [`Bridge31.difference`](proofs/Bridge31.lean#L45)
- [`Bridge31.coeff_bound`](proofs/Bridge31.lean#L52)
- [`Bridge31.law`](proofs/Bridge31.lean#L58)
- [`Bridge31.two_levels`](proofs/Bridge31.lean#L93)
- [`Bridge31.single_cannot_serve_both`](proofs/Bridge31.lean#L102)
- [`Bridge31.manual_high`](proofs/Bridge31.lean#L120)
- [`Bridge31.manual_low`](proofs/Bridge31.lean#L129)

## Even31

[Source](proofs/Even31.lean) · [R31 manuscript](papers/Research-31.md)

- [`Even31.in_cell`](proofs/Even31.lean#L20)
- [`Even31.edges`](proofs/Even31.lean#L37)
- [`Even31.ordered`](proofs/Even31.lean#L43)
- [`Even31.eval_cell`](proofs/Even31.lean#L55)
- [`Even31.spec`](proofs/Even31.lean#L61)
- [`Even31.mono`](proofs/Even31.lean#L64)
- [`Even31.half`](proofs/Even31.lean#L68)
- [`Even31.cut_even`](proofs/Even31.lean#L77)
- [`Even31.cut_odd`](proofs/Even31.lean#L86)
- [`Even31.residue`](proofs/Even31.lean#L102)
- [`Even31.no_right_edge`](proofs/Even31.lean#L115)
- [`Even31.edge_jump`](proofs/Even31.lean#L120)

## Path31

[Source](proofs/Path31.lean) · [R31 manuscript](papers/Research-31.md)

- [`Path31.deterministic`](proofs/Path31.lean#L19)
- [`Path31.replay`](proofs/Path31.lean#L38)
- [`Path31.one_solves`](proofs/Path31.lean#L55)
- [`Path31.obstruction`](proofs/Path31.lean#L67)
- [`Path31.ordered_test`](proofs/Path31.lean#L83)
- [`Path31.right_local`](proofs/Path31.lean#L118)
- [`Path31.left_local`](proofs/Path31.lean#L133)
- [`Path31.constant_both`](proofs/Path31.lean#L164)
- [`Path31.proposition3`](proofs/Path31.lean#L173)

## Prices31

[Source](proofs/Prices31.lean) · [R31 manuscript](papers/Research-31.md)

- [`Prices31.reverse_two`](proofs/Prices31.lean#L22)
- [`Prices31.two_qual`](proofs/Prices31.lean#L26)
- [`Prices31.qual_height`](proofs/Prices31.lean#L33)
- [`Prices31.two_fixed_impossible`](proofs/Prices31.lean#L39)
- [`Prices31.one_impossible`](proofs/Prices31.lean#L55)
- [`Prices31.adaptive_two`](proofs/Prices31.lean#L66)
- [`Prices31.fixed_three`](proofs/Prices31.lean#L70)

## Robust31

[Source](proofs/Robust31.lean) · [R31 manuscript](papers/Research-31.md)

- [`Robust31.overlap_obstruction`](proofs/Robust31.lean#L13)
- [`Robust31.common_code`](proofs/Robust31.lean#L24)
- [`Robust31.promised`](proofs/Robust31.lean#L33)
- [`Robust31.strict_review`](proofs/Robust31.lean#L42)

## Joint32

[Source](proofs/Joint32.lean) · [R32 manuscript](papers/Research-32.md)

- [`Joint32.same_history`](proofs/Joint32.lean#L16)
- [`Joint32.common_action`](proofs/Joint32.lean#L27)
- [`Joint32.certificates`](proofs/Joint32.lean#L38)
- [`Joint32.local_overlap`](proofs/Joint32.lean#L62)
- [`Joint32.shared_separates`](proofs/Joint32.lean#L74)
- [`Joint32.arbitrary_depth`](proofs/Joint32.lean#L90)

## Opposed32

[Source](proofs/Opposed32.lean) · [R32 manuscript](papers/Research-32.md)

- [`Opposed32.noSkip_of_image`](proofs/Opposed32.lean#L19)
- [`Opposed32.interpolate`](proofs/Opposed32.lean#L40)
- [`Opposed32.endpoints`](proofs/Opposed32.lean#L64)

## Threshold32

[Source](proofs/Threshold32.lean) · [R32 manuscript](papers/Research-32.md)

- [`Threshold32.two_lower`](proofs/Threshold32.lean#L9)
- [`Threshold32.radius`](proofs/Threshold32.lean#L23)
- [`Threshold32.closed_hit`](proofs/Threshold32.lean#L35)
- [`Threshold32.micro`](proofs/Threshold32.lean#L39)

## Cracks33

[Source](proofs/Cracks33.lean) · [R33 manuscript](papers/Research-33.md)

- [`Cracks33.zero`](proofs/Cracks33.lean#L5)
- [`Cracks33.strip`](proofs/Cracks33.lean#L17)
- [`Cracks33.triple`](proofs/Cracks33.lean#L40)

## Group33

[Source](proofs/Group33.lean) · [R33 manuscript](papers/Research-33.md)

- [`Group33.ends`](proofs/Group33.lean#L17)
- [`Group33.unique_loss`](proofs/Group33.lean#L35)
- [`Group33.diagonal`](proofs/Group33.lean#L48)
- [`Group33.path_order`](proofs/Group33.lean#L57)
- [`Group33.box_order`](proofs/Group33.lean#L68)
- [`Group33.bracket`](proofs/Group33.lean#L105)
- [`Group33.to_blocks`](proofs/Group33.lean#L158)
- [`Group33.sandwich`](proofs/Group33.lean#L171)
- [`Group33.interpolate`](proofs/Group33.lean#L198)
- [`Group33.ordered_decoder`](proofs/Group33.lean#L206)
- [`Group33.endpoints`](proofs/Group33.lean#L224)

## Image33

[Source](proofs/Image33.lean) · [R33 manuscript](papers/Research-33.md)

- [`Image33.exact_band`](proofs/Image33.lean#L13)
- [`Image33.continuous_band`](proofs/Image33.lean#L29)

## Select33

[Source](proofs/Select33.lean) · [R33 manuscript](papers/Research-33.md)

- [`Select33.mid_mono`](proofs/Select33.lean#L17)
- [`Select33.choose_open`](proofs/Select33.lean#L25)
- [`Select33.joint`](proofs/Select33.lean#L64)

## Blocks34

[Source](proofs/Blocks34.lean) · [R34 manuscript](papers/Research-34.md)

- [`Blocks34.isolate`](proofs/Blocks34.lean#L18)
- [`Blocks34.swap_block`](proofs/Blocks34.lean#L33)

## Cost34

[Source](proofs/Cost34.lean) · [R34 manuscript](papers/Research-34.md)

- [`Cost34.no_two`](proofs/Cost34.lean#L7)
- [`Cost34.hard`](proofs/Cost34.lean#L18)
- [`Cost34.review`](proofs/Cost34.lean#L24)
- [`Cost34.clash`](proofs/Cost34.lean#L33)

## Gap34

[Source](proofs/Gap34.lean) · [R34 manuscript](papers/Research-34.md)

- [`Gap34.zero`](proofs/Gap34.lean#L5)
- [`Gap34.middle`](proofs/Gap34.lean#L18)
- [`Gap34.sharp`](proofs/Gap34.lean#L24)

## Prior34

[Source](proofs/Prior34.lean) · [R34 manuscript](papers/Research-34.md)

- [`Prior34.legal`](proofs/Prior34.lean#L22)
- [`Prior34.sandwichT`](proofs/Prior34.lean#L43)
- [`Prior34.interval`](proofs/Prior34.lean#L87)
- [`Prior34.endpointsT`](proofs/Prior34.lean#L95)

## Cut35

[Source](proofs/Cut35.lean) · [R35 manuscript](papers/Research-35.md)

- [`Cut35.collision`](proofs/Cut35.lean#L14)
- [`Cut35.peak`](proofs/Cut35.lean#L19)
- [`Cut35.vertex_iff`](proofs/Cut35.lean#L48)
- [`Cut35.of_nogap`](proofs/Cut35.lean#L64)
- [`Cut35.endpoints`](proofs/Cut35.lean#L72)
- [`Cut35.strict_add`](proofs/Cut35.lean#L79)
- [`Cut35.strict_scale`](proofs/Cut35.lean#L86)

## Ring35

[Source](proofs/Ring35.lean) · [R35 manuscript](papers/Research-35.md)

- [`Ring35.sharp`](proofs/Ring35.lean#L7)
- [`Ring35.puncture`](proofs/Ring35.lean#L32)
- [`Ring35.keep_strict`](proofs/Ring35.lean#L37)
- [`Ring35.gap_origin`](proofs/Ring35.lean#L40)

## Common36

[Source](proofs/Common36.lean) · [R36 manuscript](papers/Research-36.md)

- [`Common36.shared`](proofs/Common36.lean#L9)
- [`Common36.project`](proofs/Common36.lean#L29)
- [`Common36.prefix_safe`](proofs/Common36.lean#L42)
- [`Common36.recoverHole`](proofs/Common36.lean#L49)

## Critical36

[Source](proofs/Critical36.lean) · [R36 manuscript](papers/Research-36.md)

- [`Critical36.one`](proofs/Critical36.lean#L10)
- [`Critical36.zero`](proofs/Critical36.lean#L24)
- [`Critical36.high100`](proofs/Critical36.lean#L43)
- [`Critical36.endpoint100`](proofs/Critical36.lean#L46)
- [`Critical36.all100`](proofs/Critical36.lean#L54)
- [`Critical36.high111`](proofs/Critical36.lean#L66)
- [`Critical36.slit111`](proofs/Critical36.lean#L74)
- [`Critical36.dualsign`](proofs/Critical36.lean#L86)

## Bridge37

[Source](proofs/Bridge37.lean) · [R37 manuscript](papers/Research-37.md)

- [`Bridge37.sum_sides`](proofs/Bridge37.lean#L9)
- [`Bridge37.same_zero`](proofs/Bridge37.lean#L25)
- [`Bridge37.narrow_digit`](proofs/Bridge37.lean#L29)
- [`Bridge37.at_cut`](proofs/Bridge37.lean#L45)
- [`Bridge37.new_alias`](proofs/Bridge37.lean#L55)
- [`Bridge37.knot_open`](proofs/Bridge37.lean#L61)

## Budget37

[Source](proofs/Budget37.lean) · [R37 manuscript](papers/Research-37.md)

- [`Budget37.lower`](proofs/Budget37.lean#L24)
- [`Budget37.tails`](proofs/Budget37.lean#L38)
- [`Budget37.ambiguous`](proofs/Budget37.lean#L48)
- [`Budget37.quotient`](proofs/Budget37.lean#L57)

## First37

[Source](proofs/First37.lean) · [R37 manuscript](papers/Research-37.md)

- [`First37.replay`](proofs/First37.lean#L22)
- [`First37.leafProof`](proofs/First37.lean#L33)
- [`First37.fork`](proofs/First37.lean#L38)
- [`First37.obstruction`](proofs/First37.lean#L62)

## Seven37

[Source](proofs/Seven37.lean) · [R37 manuscript](papers/Research-37.md)

- [`Seven37.need`](proofs/Seven37.lean#L30)
- [`Seven37.cpath`](proofs/Seven37.lean#L40)
- [`Seven37.apath`](proofs/Seven37.lean#L59)
- [`Seven37.seven`](proofs/Seven37.lean#L74)

## Common38

[Source](proofs/Common38.lean) · [R38 manuscript](papers/Research-38.md)

- [`Common38.necessity`](proofs/Common38.lean#L17)
- [`Common38.construct`](proofs/Common38.lean#L42)
- [`Common38.equivalence`](proofs/Common38.lean#L85)
- [`Common38.keep`](proofs/Common38.lean#L101)

## Ledger38

[Source](proofs/Ledger38.lean) · [R38 manuscript](papers/Research-38.md)

- [`Ledger38.joint`](proofs/Ledger38.lean#L12)
- [`Ledger38.adaptive`](proofs/Ledger38.lean#L23)

## Width38

[Source](proofs/Width38.lean) · [R38 manuscript](papers/Research-38.md)

- [`Width38.pivot`](proofs/Width38.lean#L10)
- [`Width38.bound`](proofs/Width38.lean#L40)
- [`Width38.small_groups`](proofs/Width38.lean#L76)

## Loop39

[Source](proofs/Loop39.lean) · [R39 manuscript](papers/Research-39.md)

- [`Loop39.finiteSites`](proofs/Loop39.lean#L10)
- [`Loop39.triangle`](proofs/Loop39.lean#L23)
- [`Loop39.correctionColumns`](proofs/Loop39.lean#L50)
- [`Loop39.eventWitness`](proofs/Loop39.lean#L71)
- [`Loop39.sandwich`](proofs/Loop39.lean#L86)

## Cover40

[Source](proofs/Cover40.lean) · [R40 manuscript](papers/Research-40.md)

- [`Cover40.replay`](proofs/Cover40.lean#L15)
- [`Cover40.forced`](proofs/Cover40.lean#L25)
- [`Cover40.noiseValid`](proofs/Cover40.lean#L41)
- [`Cover40.hidden`](proofs/Cover40.lean#L46)
- [`Cover40.detected`](proofs/Cover40.lean#L69)
- [`Cover40.pricePath`](proofs/Cover40.lean#L76)
- [`Cover40.strictCut`](proofs/Cover40.lean#L90)
- [`Cover40.contractGap`](proofs/Cover40.lean#L103)
- [`Cover40.cheaper`](proofs/Cover40.lean#L124)

## Shell41

[Source](proofs/Shell41.lean) · [R41 manuscript](papers/Research-41.md)

- [`Shell41.needCover`](proofs/Shell41.lean#L12)
- [`Shell41.enough`](proofs/Shell41.lean#L37)
- [`Shell41.radius`](proofs/Shell41.lean#L47)
- [`Shell41.sameNumber`](proofs/Shell41.lean#L54)
- [`Shell41.midpoint`](proofs/Shell41.lean#L65)
- [`Shell41.secondDiff`](proofs/Shell41.lean#L68)
- [`Shell41.sortedCodes`](proofs/Shell41.lean#L74)

## Surface42

[Source](proofs/Surface42.lean) · [R42 manuscript](papers/Research-42.md)

- [`Surface42.manySites`](proofs/Surface42.lean#L9)
- [`Surface42.adaptiveLower`](proofs/Surface42.lean#L39)
- [`Surface42.invisibleSubspace`](proofs/Surface42.lean#L51)
- [`Surface42.normingExcludes`](proofs/Surface42.lean#L64)
- [`Surface42.sameBin`](proofs/Surface42.lean#L81)
- [`Surface42.goodCode`](proofs/Surface42.lean#L89)
- [`Surface42.coverCode`](proofs/Surface42.lean#L94)
- [`Surface42.radialStep`](proofs/Surface42.lean#L101)

## Projection43

[Source](proofs/Projection43.lean) · [R43 manuscript](papers/Research-43.md)

- [`Projection43.sameWeight`](proofs/Projection43.lean#L12)
- [`Projection43.universalReuse`](proofs/Projection43.lean#L22)
- [`Projection43.endpoints`](proofs/Projection43.lean#L41)
- [`Projection43.forcedSite`](proofs/Projection43.lean#L63)
- [`Projection43.gateMix`](proofs/Projection43.lean#L75)
- [`Projection43.strictDual`](proofs/Projection43.lean#L80)
- [`Projection43.oneBit`](proofs/Projection43.lean#L85)
- [`Projection43.chainWeight`](proofs/Projection43.lean#L91)
- [`Projection43.openWeight`](proofs/Projection43.lean#L100)
- [`Projection43.twoBatchObstruction`](proofs/Projection43.lean#L106)
- [`Projection43.dagLower`](proofs/Projection43.lean#L127)
- [`Projection43.vectorStep`](proofs/Projection43.lean#L141)

## Summary44

[Source](proofs/Summary44.lean) · [R44 manuscript](papers/Research-44.md)

- [`Summary44.completeSquare`](proofs/Summary44.lean#L11)
- [`Summary44.ratio`](proofs/Summary44.lean#L18)
- [`Summary44.openDisk`](proofs/Summary44.lean#L24)
- [`Summary44.stripCrossing`](proofs/Summary44.lean#L29)
- [`Summary44.strictMix`](proofs/Summary44.lean#L34)
- [`Summary44.affineHull`](proofs/Summary44.lean#L50)
- [`Summary44.exactCuts`](proofs/Summary44.lean#L64)
- [`Summary44.repair`](proofs/Summary44.lean#L94)
- [`Summary44.triple`](proofs/Summary44.lean#L104)
- [`Summary44.prefixMerge`](proofs/Summary44.lean#L112)

## Coupled45

[Source](proofs/Coupled45.lean) · [R45 manuscript](papers/Research-45.md)

- [`Coupled45.heightCap`](proofs/Coupled45.lean#L11)
- [`Coupled45.slope`](proofs/Coupled45.lean#L21)
- [`Coupled45.tilt`](proofs/Coupled45.lean#L31)
- [`Coupled45.supported`](proofs/Coupled45.lean#L39)
- [`Coupled45.exposes`](proofs/Coupled45.lean#L50)
- [`Coupled45.sharedPole`](proofs/Coupled45.lean#L61)
- [`Coupled45.dualTransfer`](proofs/Coupled45.lean#L70)
- [`Coupled45.quadLower`](proofs/Coupled45.lean#L75)
- [`Coupled45.tangent4`](proofs/Coupled45.lean#L81)
- [`Coupled45.orderLoss`](proofs/Coupled45.lean#L86)
- [`Coupled45.commonCode`](proofs/Coupled45.lean#L89)

## Safe46

[Source](proofs/Safe46.lean) · [R46 manuscript](papers/Research-46.md)

- [`Safe46.selector`](proofs/Safe46.lean#L11)
- [`Safe46.refine`](proofs/Safe46.lean#L20)
- [`Safe46.shrink`](proofs/Safe46.lean#L37)
- [`Safe46.gapIdentity`](proofs/Safe46.lean#L46)
- [`Safe46.costGap`](proofs/Safe46.lean#L54)
- [`Safe46.slopeMaximum`](proofs/Safe46.lean#L65)
- [`Safe46.align`](proofs/Safe46.lean#L72)
- [`Safe46.strictCut`](proofs/Safe46.lean#L79)

## Exchange47

[Source](proofs/Exchange47.lean) · [R47 manuscript](papers/Research-47.md)

- [`Exchange47.fixed`](proofs/Exchange47.lean#L41)
- [`Exchange47.pad`](proofs/Exchange47.lean#L52)
- [`Exchange47.exchange`](proofs/Exchange47.lean#L61)
- [`Exchange47.adaptiveToFixed`](proofs/Exchange47.lean#L80)
- [`Exchange47.fixedToAdaptive`](proofs/Exchange47.lean#L90)
- [`Exchange47.allBudgets`](proofs/Exchange47.lean#L97)
- [`Exchange47.childLabels`](proofs/Exchange47.lean#L110)
- [`Exchange47.chord`](proofs/Exchange47.lean#L120)
- [`Exchange47.rises`](proofs/Exchange47.lean#L126)
- [`Exchange47.obstruction`](proofs/Exchange47.lean#L132)
- [`Exchange47.band`](proofs/Exchange47.lean#L144)
- [`Exchange47.residualProduct`](proofs/Exchange47.lean#L167)
- [`Exchange47.blockBill`](proofs/Exchange47.lean#L175)
- [`Exchange47.cleanBand`](proofs/Exchange47.lean#L180)
- [`Exchange47.rayBound`](proofs/Exchange47.lean#L195)
- [`Exchange47.readsGrow`](proofs/Exchange47.lean#L214)
- [`Exchange47.sameTrace`](proofs/Exchange47.lean#L222)
- [`Exchange47.pathLower`](proofs/Exchange47.lean#L237)

## Basis48

[Source](proofs/Basis48.lean) · [R48 manuscript](papers/Research-48.md)

- [`Basis48.midpoint`](proofs/Basis48.lean#L14)
- [`Basis48.oneImpossible`](proofs/Basis48.lean#L23)
- [`Basis48.reverseTwo`](proofs/Basis48.lean#L37)
- [`Basis48.noise`](proofs/Basis48.lean#L43)
- [`Basis48.exchange`](proofs/Basis48.lean#L53)
- [`Basis48.choose`](proofs/Basis48.lean#L74)
- [`Basis48.decomp`](proofs/Basis48.lean#L90)
- [`Basis48.replaceAll`](proofs/Basis48.lean#L103)
- [`Basis48.kernelPool`](proofs/Basis48.lean#L135)

## Atlas49

[Source](proofs/Atlas49.lean) · [R49 manuscript](papers/Research-49.md)

- [`Atlas49.convexUpper`](proofs/Atlas49.lean#L13)
- [`Atlas49.positiveRatio`](proofs/Atlas49.lean#L20)
- [`Atlas49.variance`](proofs/Atlas49.lean#L30)
- [`Atlas49.covariance`](proofs/Atlas49.lean#L46)
- [`Atlas49.jetBound`](proofs/Atlas49.lean#L63)
- [`Atlas49.commonSlope`](proofs/Atlas49.lean#L74)
- [`Atlas49.separation`](proofs/Atlas49.lean#L84)
- [`Atlas49.conicContact`](proofs/Atlas49.lean#L91)

## Trim50

[Source](proofs/Trim50.lean) · [R50 manuscript](papers/Research-50.md)

- [`Trim50.weightedChord`](proofs/Trim50.lean#L13)
- [`Trim50.arcFraction`](proofs/Trim50.lean#L23)
- [`Trim50.nonuniform`](proofs/Trim50.lean#L37)
- [`Trim50.ratioSecant`](proofs/Trim50.lean#L49)
- [`Trim50.ratioGap`](proofs/Trim50.lean#L58)
- [`Trim50.totalBudget`](proofs/Trim50.lean#L62)
- [`Trim50.blend`](proofs/Trim50.lean#L66)
- [`Trim50.nonempty`](proofs/Trim50.lean#L84)
- [`Trim50.necessary`](proofs/Trim50.lean#L90)
- [`Trim50.exactCount`](proofs/Trim50.lean#L99)

## Jets51

[Source](proofs/Jets51.lean) · [R51 manuscript](papers/Research-51.md)

- [`Jets51.splitResidual`](proofs/Jets51.lean#L9)
- [`Jets51.sharedDerivative`](proofs/Jets51.lean#L13)
- [`Jets51.traceTest`](proofs/Jets51.lean#L18)
- [`Jets51.pullback`](proofs/Jets51.lean#L24)
- [`Jets51.orientation`](proofs/Jets51.lean#L30)
- [`Jets51.normalQuotient`](proofs/Jets51.lean#L36)
- [`Jets51.compose2`](proofs/Jets51.lean#L43)
- [`Jets51.typedGap`](proofs/Jets51.lean#L51)
- [`Jets51.noCommonBox`](proofs/Jets51.lean#L57)
- [`Jets51.halfOpenGap`](proofs/Jets51.lean#L63)
- [`Jets51.mixedBlind`](proofs/Jets51.lean#L69)

## Clearance52

[Source](proofs/Clearance52.lean) · [R52 manuscript](papers/Research-52.md)

- [`Clearance52.radial`](proofs/Clearance52.lean#L9)
- [`Clearance52.projected`](proofs/Clearance52.lean#L13)
- [`Clearance52.nonneighbor`](proofs/Clearance52.lean#L16)
- [`Clearance52.displacedPair`](proofs/Clearance52.lean#L26)
- [`Clearance52.edgeBand`](proofs/Clearance52.lean#L30)
- [`Clearance52.graphLift`](proofs/Clearance52.lean#L42)
- [`Clearance52.ambient`](proofs/Clearance52.lean#L45)
- [`Clearance52.correctedRow`](proofs/Clearance52.lean#L51)
- [`Clearance52.zeroReport`](proofs/Clearance52.lean#L55)
- [`Clearance52.mirandaBox`](proofs/Clearance52.lean#L57)

## Atlas53

[Source](proofs/Atlas53.lean) · [R53 manuscript](papers/Research-53.md)

- [`Atlas53.orientedDrop`](proofs/Atlas53.lean#L8)
- [`Atlas53.tubeArc`](proofs/Atlas53.lean#L12)
- [`Atlas53.bridge`](proofs/Atlas53.lean#L16)
- [`Atlas53.radialStep`](proofs/Atlas53.lean#L28)
- [`Atlas53.blendCross`](proofs/Atlas53.lean#L32)
- [`Atlas53.quotientBound`](proofs/Atlas53.lean#L36)
- [`Atlas53.forcedRow`](proofs/Atlas53.lean#L42)
- [`Atlas53.twoLevel`](proofs/Atlas53.lean#L45)
- [`Atlas53.splitDistance`](proofs/Atlas53.lean#L51)
- [`Atlas53.distanceTransfer`](proofs/Atlas53.lean#L59)

## Repair54

[Source](proofs/Repair54.lean) · [R54 manuscript](papers/Research-54.md)

- [`Repair54.station`](proofs/Repair54.lean#L9)
- [`Repair54.radial`](proofs/Repair54.lean#L17)
- [`Repair54.mix`](proofs/Repair54.lean#L22)
- [`Repair54.splitSide`](proofs/Repair54.lean#L28)
- [`Repair54.twoSources`](proofs/Repair54.lean#L32)
- [`Repair54.cut`](proofs/Repair54.lean#L36)
- [`Repair54.telescope`](proofs/Repair54.lean#L44)

## Round55

[Source](proofs/Round55.lean) · [R55 manuscript](papers/Research-55.md)

- [`Round55.reach`](proofs/Round55.lean#L7)
- [`Round55.cost`](proofs/Round55.lean#L9)
- [`Round55.margin`](proofs/Round55.lean#L12)

## Round56

[Source](proofs/Round56.lean) · [R56 manuscript](papers/Research-56.md)

- [`Round56.four`](proofs/Round56.lean#L7)
- [`Round56.locked`](proofs/Round56.lean#L10)
- [`Round56.telescope`](proofs/Round56.lean#L13)

## Round57

[Source](proofs/Round57.lean) · [R57 manuscript](papers/Research-57.md)

- [`Round57.sideErr`](proofs/Round57.lean#L7)
- [`Round57.propagate`](proofs/Round57.lean#L9)
- [`Round57.certificate`](proofs/Round57.lean#L12)

## Round58

[Source](proofs/Round58.lean) · [R58 manuscript](papers/Research-58.md)

- [`Round58.exposed`](proofs/Round58.lean#L7)
- [`Round58.strictLoss`](proofs/Round58.lean#L9)
- [`Round58.gap`](proofs/Round58.lean#L11)

## Round59

[Source](proofs/Round59.lean) · [R59 manuscript](papers/Research-59.md)

- [`Round59.opposite`](proofs/Round59.lean#L7)
- [`Round59.grid`](proofs/Round59.lean#L9)
- [`Round59.noise`](proofs/Round59.lean#L11)
- [`Round59.site`](proofs/Round59.lean#L13)

## Round60

[Source](proofs/Round60.lean) · [R60 manuscript](papers/Research-60.md)

- [`Round60.combine`](proofs/Round60.lean#L7)
- [`Round60.same`](proofs/Round60.lean#L10)
- [`Round60.flip`](proofs/Round60.lean#L13)
- [`Round60.separate`](proofs/Round60.lean#L15)
- [`Round60.angular`](proofs/Round60.lean#L17)
- [`Round60.depth`](proofs/Round60.lean#L19)

## Round61

[Source](proofs/Round61.lean) · [R61 manuscript](papers/Research-61.md)

- [`Round61.mass`](proofs/Round61.lean#L8)
- [`Round61.gap_identity`](proofs/Round61.lean#L11)
- [`Round61.gap_nonnegative`](proofs/Round61.lean#L15)
- [`Round61.gap_violation`](proofs/Round61.lean#L24)
- [`Round61.two_strips`](proofs/Round61.lean#L33)
- [`Round61.midpoint`](proofs/Round61.lean#L35)
- [`Round61.centered`](proofs/Round61.lean#L37)

## Round62

[Source](proofs/Round62.lean) · [R62 manuscript](papers/Research-62.md)

- [`Round62.forward`](proofs/Round62.lean#L10)
- [`Round62.backward`](proofs/Round62.lean#L15)
- [`Round62.cross`](proofs/Round62.lean#L20)
- [`Round62.splice`](proofs/Round62.lean#L29)
- [`Round62.controls`](proofs/Round62.lean#L49)
- [`Round62.tail`](proofs/Round62.lean#L53)

## Round63

[Source](proofs/Round63.lean) · [R63 manuscript](papers/Research-63.md)

- [`Round63.exactGap`](proofs/Round63.lean#L10)
- [`Round63.span`](proofs/Round63.lean#L16)
- [`Round63.refSOS`](proofs/Round63.lean#L29)
- [`Round63.coarseFloor`](proofs/Round63.lean#L35)
- [`Round63.twoGaps`](proofs/Round63.lean#L42)
- [`Round63.stencilExtreme`](proofs/Round63.lean#L49)

## Round64

[Source](proofs/Round64.lean) · [R64 manuscript](papers/Research-64.md)

- [`Round64.liftMoment`](proofs/Round64.lean#L11)
- [`Round64.endpointSign`](proofs/Round64.lean#L25)
- [`Round64.centroid`](proofs/Round64.lean#L38)
- [`Round64.shiftedBox`](proofs/Round64.lean#L49)
- [`Round64.weightedBound`](proofs/Round64.lean#L60)
- [`Round64.cutoff`](proofs/Round64.lean#L66)
- [`Round64.centralLower`](proofs/Round64.lean#L75)
- [`Round64.ratioBound`](proofs/Round64.lean#L84)
- [`Round64.rayleigh`](proofs/Round64.lean#L89)

## Round65

[Source](proofs/Round65.lean) · [R65 manuscript](papers/Research-65.md)

- [`Round65.hermite`](proofs/Round65.lean#L11)
- [`Round65.slope`](proofs/Round65.lean#L19)
- [`Round65.strictGrowth`](proofs/Round65.lean#L24)
- [`Round65.outer`](proofs/Round65.lean#L30)
- [`Round65.multiplier`](proofs/Round65.lean#L37)
- [`Round65.absorb`](proofs/Round65.lean#L43)
- [`Round65.telescope`](proofs/Round65.lean#L49)
- [`Round65.period`](proofs/Round65.lean#L58)
- [`Round65.conflict`](proofs/Round65.lean#L70)
