# Lean declarations by round

308 names across 18 modules. Links point to the theorem statements. The last column gives the direct local imports at module level. See the [axiom ledger](evidence/axioms.jsonl) for the full per-name dependencies on axioms. R1 has no dedicated Lean module.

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
