# Jev 150M · living experiment log, January 1, 2027

Status **exploratory local development; no production or independent blind qualification**. Research question: can a small document-reading, tool-selection model make correct structured decisions efficiently? This is not an attempt to memorize encyclopedic knowledge, and no model prediction can grant authority to execute real tools.

## Results through 18:52 Eastern

| Experiment | Observed outcome |
|---|---|
| Scratch dense encoder | 148,596,736 parameters including masked-language head; random initialization and newly trained 16,384-entry BPE. 1,354,358 observed training tokens, 201,185 masked; 1,000 continuation updates. Small source-specific held-out masked losses fell. |
| Typed document pilot | 101/400 to 158/400, pass 1, 80 development worlds. |
| Larger typed document continuation | 4,200 updates, 300 held-out-domain development worlds (five decisions each). Pass 2: 555/1,500 to 797/1,500; tool choice 82/300, verdict 85/300, still weak. |
| Inkling-inspired middle vs last loop | Same 120 updates and 60 development worlds, same starting weights and 6,120 training layer visits. Middle pass 3: 106/300; last pass 3: 96/300. Both score poorly. |
| Paired 72-world development check | Middle pass 1/2/3 118/360 each. Last pass 1: 132/360, pass 3: 130/360 (10 corrections, 12 reversals). Median inference latency about 39 ms to 74 ms. Extra passes did not improve this panel. |
| Non-loop near-equal-compute control | 226 updates, 6,102 layer visits. 133/360 on paired dev, but **32/36 false eligibility** on noneligible worlds; at 120 updates, 126/360 and 5/36 false eligibility. Aggregate accuracy conceals severe regression. |
| Sparse MoE pilot | Six of 27 layers partitioned into four experts, top two selected per real token. Matched-total 148,313,089 parameters, 120 updates; 115/300 on the 60-world dev panel. Measured elapsed 38.09 s; not directly a speedup over ordinary dense (different compute). Full paired evaluation pending. |

These development panels are not independent blind evaluations. No claim of generalization or model qualification. See [aggregates](RESULTS.json) and [paired loop results](PAIRED-DEV-REPORT.json). The 150M scratch foundation uses original fundamentals and licensed public sources: [Cosmopedia 100k](https://huggingface.co/datasets/HuggingFaceTB/cosmopedia-100k), [TinyStories](https://huggingface.co/datasets/roneneldan/TinyStories). Source license requirements remain applicable; no raw source texts redistributed here. A numeric-answer shortcut in document curriculum R2 was identified, retained as a failed version, and removed in R3. R3 comprises 8,000 paired synthetic groups (16,000 worlds, 80,000 decisions), local separate-implementation audit zero errors. This is not an independent review.

## Research procedure

[WHYISWHY loop plan](WHYISWHY-LOOP-PLAN.md) documents the Inkling-inspired design, counterfactuals and Pact experiment lineage. [Technology screen](TECHNOLOGY-SCREEN.md) compares 12 families, from dense and sparse routing through hybrid models, retrieval, tool use and low-bit deployment. Test separately and combine only evidenced improvements. Compare both equal-token and equal-resource budgets, score corrections and regressions, and freeze the eventual independent evaluation set before model selection. No blind examples or actual tool permissions are distributed.

## Reproduce the structural controls

Python with PyTorch and Transformers (the partition test needs ModernBERT). From this directory, run:
```
python test_middle_loop.py
python test_sparse_mlp.py
python test_partitioned_glu.py
```
These are tiny local CPU controls, not model-quality tests. The reference code uses original implementations inspired by public literature, not Inkling weights or a reproduction of Inkling 2 Mini's architecture. The training recipes and exact data/checkpoint artifacts are retained; this public package is an initial aggregate/source-control publication, not yet a complete from-scratch reproduction bundle. No weights are distributed.

All experiments retain the failed or incomplete observations. The next meaningful milestones are better document/tool and verdict training, matched sparse/dense comparisons and independent blind assessment. Report genuine progress and negative findings hourly.
