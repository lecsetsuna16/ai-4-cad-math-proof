# Lean declarations by round

433 names across 41 modules. Links point to the theorem statements. The last column gives the direct local imports at module level. See the [axiom ledger](evidence/axioms.jsonl) for the full per-name dependencies on axioms. R1 has no dedicated Lean module.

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
