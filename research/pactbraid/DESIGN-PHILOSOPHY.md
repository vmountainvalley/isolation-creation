# Pactbraid Design Philosophy & How to Build Protocols (Simple, Strict, Fail-Closed)

## Why We Built This Way — Vibe-Verifying

I learned by doing. I use modern AI tools to challenge an idea, not to tell me it's genius. I put their work in front of proof checkers (Lean 4.37.1 and `--safe` Agda 2.9.0) and exhaustive checks over explicitly bounded model cases. The tools have to answer to evidence, not to each other.

Don't just vibe-code. **Vibe-verify.** When a rule gets too clever, simplify it and make the boundaries strict. Try to break it with tens or hundreds of thousands of well-defined cases before proving it. Ask independent AIs to look for dead fields, silent fallbacks and counterexamples. Let the compilers be the unforgiving referee. A green bounded check is a reason to keep studying, not a proof of every possible case.

AI agreement is not human expert review. Checked model mathematics is not deployed software. Missing evidence is UNKNOWN; unproved claims stay NOT_PROVED. Shipping the v0.1 app is separate from this research. That's the standard we're trying to hold ourselves to.

**Standing research engineering playbook.** These are design and review rules, not proof that any protocol works. They do not change sealed research or authorize a release.

## Part 1 — Core principles

1. **Strict everywhere, no silent fallbacks.** A missing field, schedule, unconfirmed flag, exceeded limit or ambiguous input means HOLD / UNKNOWN. Never quietly turn it into false, zero or a sample value. Only explicitly supplied sample data may use sample values.
2. **Start strict; loosen only in a new version.** Keep v1 small and strict. Later convenience belongs in an explicitly versioned type (such as v2), with its own review. Never sneak an exception into v1; tightening a rule after people rely on it can break compatibility or trust.
3. **Missing evidence is UNKNOWN.** Offline communities can lose messages. Missing receipts are neither approval nor proof of wrongdoing. Do not accuse an honest participant or guess what happened.
4. **Never weaken a test to turn green.** Fix confirmed software bugs or demonstrably stale expectations, not truthful copy or meaningful assertions. For each fix, record the exact failure, what changed and the actual retest.
5. **Honesty over hype.** A checked mathematical model is not a running production system. Label open claims NOT_PROVED / NOT_RUN. Count real statements and evidence accurately; do not inflate results.

## Part 2 — Build protocol research step by step

1. **Gate 1 — Write the border first.** In one page, state what the feature must never do, its hard limits and versioned type names. Define exact objects, whole-number quantities and caps. No floats, unlimited input lists or hidden defaults. Spell out precedence (for example, NOT APPLICABLE → UNKNOWN / HOLD → MATCH / MISMATCH).
2. **Gate 2 — Check the rules before proving them.** Use a small executable mathematical model with many bounded, fictional edge cases: duplicates, mismatched periods, ambiguous records, missing information, overflow and restored-state assumptions. Audit the checker itself for hidden defaults. Fix ambiguities or counterexamples and rerun within the explicit model scope; record limits rather than pretending bounded tests prove every case.
3. **Gate 3 — Prove the frozen core in Lean 4.37.1 first.** Keep the actual mathematical statements compact, without filler. No `sorryAx`; print the axioms of each named statement. Include false propositions importing the real model that must be rejected for the mathematical reason, not a broken import or typo.
4. **Gate 4 — Mirror and package only after Lean locks.** Independently check the same frozen statements in `--safe` Agda 2.9.0. Verify semantic false controls (expected rejection exit 42 in the pinned Agda setup; record the actual exit and reason). Label language-specific gaps. Preserve deterministic pass/reject/UNKNOWN vectors where applicable, full raw checker logs, a SHA256SUMS manifest and a privacy scan. Do not invent missing receipts.
5. **Adversarial multi-AI review.** Ask three to four independent models to challenge the exact same rules, sources and receipts, search for counterexamples and check original literature. Independently replay Lean and Agda from scratch in separate available environments. Reconcile every disagreement using evidence; label unrun checks and missing custody. AI agreement is not human expert acceptance.
6. **Seek independent human review.** Before claiming novelty or real-world security, give a qualified human researcher a self-contained one- to two-page brief with exact rules and confirm-or-deny questions. Do not hand them an unexplained thousand-file archive.
7. **Keep research separate from shipping apps.** Unfinished research must not hold up unrelated application releases. A protocol can enter production only after its mathematics, implementation and relevant live QA are separately verified. Protect existing app QA while research proceeds.

**Rule of thumb:** when we cannot establish something, say UNKNOWN. When we cannot prove it, say NOT_PROVED. When we did not run it, say NOT_RUN.
