# Fixture provenance and transformations

## Synthetic rounds

R15–19 use mathematical examples. R20–22 combine a public N-series panel with mathematical constructions. The ring examples and alternative sources are constructed. They are not observations of manufactured parts. N15 refers to a face in the N-series panel, not research round 15.

## N-series sample

The geometry inputs derive from [Autodesk Research, Zero-To-CAD-1m, pinned revision](https://huggingface.co/datasets/ADSKAILab/Zero-To-CAD-1m/tree/09dbd1805a5e73a2757f380b93042b8089cd4f3f). See the [dataset paper](https://arxiv.org/abs/2604.24479) and the accompanying [Apache License 2.0 text](Apache-2.0.txt). This attribution applies to the upstream geometry. It does not assign a repository-wide license.

The selected validation shard is index 08 in zero-based filename order. The upstream preprocessing screened 454 files, selected one face per root and retained 16 variable-weight and four constant-weight cases. The 120 tasks vary tolerance and encoding depth on the same 20 faces. Three have strict trim loops and 17 use the documented closure assumptions. Treat those tasks as related examples.

Changes include extraction of positive-weight NURBS surfaces, unit and parameter normalization, periodic index handling, trim and connector records, rational representation of finite coordinates, lattice coding, weight quantization, address filtering and derivation of local Bernstein tables. The release includes derived geometry records, measurement transcripts, mathematical counterexamples and costs. No raw STEP shard, original modeling code, model weights, or private designs are distributed. [Public-20.json.gz](Public-20.json.gz) is the starting point for the portable geometry checks. Case identifiers bind a record to a fixed encoding.

## Reproduction boundary

The serialized integer-message counts in R20 and R21 were calibrated against [Qwen2.5-Coder-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct/blob/c03e6d358207e414f1eca0bb1891e29f1db0e242/tokenizer.json). Tokenizer files are not redistributed. R22 uses explicit mathematical tariffs and bit depths. R23 counts queries on two N15 encodings, excluding the given true weights and the original 289 exact positions. Its stored histories are constructive mathematical examples from the same public geometry. No additional source models were acquired.

Use the [audit guide](../AUDIT.md) for offline replay. Raw STEP extraction, generation of arbitrary new source replies, and optional source-side re-encoding in the historical scripts require a separate preprocessing environment. The default checks start from the stored records and need no network. Files named Witness, Obstacles, Evidence, Extra, Ledger, Invoice, Truth, Sealed or similar may contain outcomes or counterexamples. Keep them out of any proposed online policy.

## R24–30

R24 and the N15 examples in R25 use the same public N-series geometry described above. The alternative sources, instrument responses and subsequent chart-design and shell experiments are mathematical constructions. R26–30 include synthetic fixtures, transcripts, controls and original frozen archives for reproducibility. They contain no new raw STEP files. Rounds 29 and 30 deliberately reuse earlier synthetic code and fixtures inside isolated snapshots. Run each round with its own declared inputs.
