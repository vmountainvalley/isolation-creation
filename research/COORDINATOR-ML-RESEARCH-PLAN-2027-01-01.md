# Isolation Creation / Pactweft — small typed decision model research plan
**Date:** 2027-01-01 · **Author:** V · **Status:** experimental plan; initial setup, synthetic-data pilot and exploratory training complete; no independently verified qualified trained model, blind score or production adoption yet.

## Research question
Can a specialized small decision model help an engineering coordinator route eligible tasks, recognize real blockers, select recovery actions and reduce unnecessary escalation, with less cost and latency than a general-purpose language model?

A decision model selects among structured choices, binary questions and ordered rubrics; it does not need to generate an essay for routine routing. Deterministic authority, signature, custody, exact identity, budget and access checks remain outside model judgment. The model proposes among eligible actions, never grants itself authority.

## Candidate order
1. Start with a ModernBERT-base 150M-class encoder using the [Open Jev typed-decision engine](https://github.com/intikhab49/open-jev-typed-decision-engine) architecture. Source Apache-2.0, upstream encoder [ModernBERT-base](https://huggingface.co/answerdotai/ModernBERT-base) Apache-2.0.
2. Compare [Jebadiah 4B v2](https://huggingface.co/frontier-infra/jebadiah-4b-v2) and [Jebadiah 9B v2](https://huggingface.co/frontier-infra/jebadiah-9b-v2) in subsequent stages. Both model cards identify Apache-2.0 weights. Pin the exact revisions, software and training configuration.

The 150M candidate is a local open implementation, not the hosted TypeSafe Jev service.

## Original synthetic curriculum
Generate structured synthetic fleet states with explicit eligible workers, files, dependencies, authorization boundaries, provider availability, return state, task identity and actual evidence. Label using deterministic routing and recovery ground truth where possible. Group by scenario family before rendering variants; keep training, validation, calibration and held-out families distinct. Include easy, medium and hard structural scenarios; include legitimate routine progress, deceptive near-misses, unavailable providers, stale artifacts, uncertain prior effects and genuine owner-only decisions.

A preliminary generator produced 60,000 distinct synthetic states, 30 structural template families and four typed questions per state (240,000 labels). Current split: 42,000 states training, 6,000 validation, 6,000 calibration and 6,000 held-out states across three families. These are synthetic correlated questions per state, not 240,000 independent observations. Labels and distribution require independent quality checks; held-out by the author is not independently blind. No dataset contents, personal records or credentials are published in this plan.

Sort and deduplicate, audit labels against the finalized workflow, check shortcuts and leakage, and use representative staged subsets to establish a learning curve. Start easy, add structurally harder cases, and stop when predeclared quality and resource criteria are achieved. Do not train indefinitely or assume more data always improves a model.

## Training and evaluation
- Compare against an untrained candidate, simple lexical baseline, deterministic workflow baseline and larger candidates on comparable inputs.
- Measure accuracy by decision type, scenario family and difficulty; consequential false acceptance, unnecessary escalation/hold, incorrect duplication, calibration, latency and memory.
- Train and select using development data only. Keep calibration separate. Freeze checkpoint identity and scoring criteria before independent fresh blind evaluation. Separate blind case custody and scoring from the trainer. Report candidate-specific limitations, not universal claims.
- A real local MPS optimization-step smoke test on the 149M-parameter encoder (three typed questions, one update; finite gradients and changed scoring head) completed on Apple Silicon. This verifies the pipeline, not model quality; no checkpoint adopted.
- Exploratory 150M result: a 72-world easy-to-hard pilot (24 each tier, 36 optimizer steps, last two encoder layers and scoring head) evaluated only on 36 validation worlds / 144 typed questions. The random-head baseline was 19/144 (13.2%); the selected pilot checkpoint was 72/144 (50.0%), easy 33/48, medium 21/48, hard 18/48. The preliminary generator exposes a shortcut in medium and hard dispatch questions. The number of choices reveals whether an eligible assignment exists. Correct this before drawing conclusions about routing ability. This small provisional synthetic validation sample is not a blind test or sufficient for adoption. The first run aborted on an invalid MPS memory watermark combination; corrected configuration completed. No final blind score yet.
- After actual training, obtain a separate independent ML technical critique. Fix material defects and retest affected scope; stop when the predeclared bar is satisfied. Keep unpublished model and data material separate from workflow-only reviews.
- If the 150M candidate meets the required bar, it may be sufficient for the relevant decisions. Larger models are comparisons, not presumed improvements.

## Deployment boundary
Evaluate in observation-only mode first. Exact runtime eligibility and authority validation must remain deterministic. A confidence number cannot prove an action is authorized or that a result was independently verified. Provide a tested deterministic fallback and reversible adoption. No automatic inference authorization, external spending, production deployment, or claimed scientific breakthrough follows from this plan.
