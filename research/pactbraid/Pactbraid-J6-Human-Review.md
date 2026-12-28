# Pactbraid J6 | Brief for independent mathematical review
**27 December 2026 · For a human distributed-systems researcher · Draft for independent human review · Not a release claim**

## What we ask — a yes or no on each is enough

1. Is Exhibit A admissible under the rules quoted below? If so, J6-A fails as worded.
2. Should the cross-view rule be stated against a participant's earlier commit, as published slashing conditions are, and not its current lock? If so, does minimising over round number suffice, where R4 §9 minimises over certificate formation order?
3. If so, is J6-A already known up to weights (Snap-and-Chat Thm. 5; Bitcoin Staking K.2)?
4. Is J6-B already answered by known negative results (Bitcoin Staking Thms. K.1, K.2), and is the J6-B candidate below worth proving?
5. R4 requires an explicit initial boundary and leaves the initial-lock case open. Is an empty start an acceptable extra premise?

## Setting and claims
Pactbraid asks what incompatible records establish when offline, voluntarily cooperating communities reconnect, without treating missing information as wrongdoing. This is abstract finite-history mathematics, not operational consensus or app qualification.

**Model.** Roster R of distinct positions, weights w: R→ℕ, total W, threshold Q, tolerance F, 2Q > W + F. F is a comparison threshold, not a fault assumption. Each view has a prepare and a commit phase. A certificate has one phase, view and value, and distinct members of weight ≥ Q.

**Local conditions (R4 §2, verbatim).** "single value per view/phase; nondecreasing local view; lock provenance and nondecreasing lock view; same-view lock consistency or separately accounted incompatible prepared certificates; commit's exact lock/value/view and prior prepared-certificate observation; for a different-value higher-view prepare relative to its actual prior lock, a value-bound prepared justification that is both causally earlier and strictly between the lock view and target view."

**J6-A (candidate, R4 §3).** In every finite complete attributed history, two commit certificates with unequal values imply positions of total weight > F, each with affirmative evidence of failing a stated condition. No fault bound is assumed; "complete" is stipulated, not observed.

**J6-B (question).** Let O(H) be what survives of history H. Which evidence predicates hold in every admissible history with the same O? Missing records are UNKNOWN; "admissible" is not yet defined. *Candidate, unproved:* if it means any history extending O, evidence that needs only records to exist is established exactly when O contains it, and evidence that needs a record to be absent never is.

## What is machine-checked
**Baseline.** All formal work is AI-assisted and machine-checked in Lean 4.37.1 and Agda 2.9.0 under `--safe`. Two AI-run replays (x86-64, arm64) are reported to reproduce it. No human has reviewed any statement; no Lean↔Agda equivalence is claimed.

- **Weighted overlap.** μ(A), μ(B) ≥ Q and W + F < 2Q give μ(A∩B) > F.
- **Conditional bridge.** If also A∩B ⊆ V and every member of V has E, then every member of A∩B has E and μ(V) > F. E is an arbitrary predicate; coverage is assumed, not derived.
- **Same-scope case.** Two certificates for different values in one exclusive scope give signers of weight > F, each with two conflicting records: the equal-view branch, not yet tied to J6.

**Open.** No vote, view, lock, certificate or violation is defined in Lean or Agda, so the cross-view case and all of J6-B are unproved. **J6-A / J6-B: NOT_PROVED / NOT_RUN; novelty undetermined.**

## Exhibit A — unverified analytical exhibit
Hand-built by an AI reviewer and script-checked for bookkeeping only. Not machine-checked in Lean or Agda; not an adopted counterexample or repair. Four positions of weight 1; Q = 3, F = 1.

1. P1, P2, P3 prepare v in view 1, lock (v,1) and commit. Commit certificate for v.
2. P4 prepares v′ in view 2. P2, locked on (v,1), does the same with nothing to cite, which fails the cross-view condition.
3. P1, P2, P4 prepare v in view 3, forming prepared certificate (v,3). P3 observes it and locks on it.
4. P3 prepares v′ in view 2. Its lock view is 3, so the higher-view rule does not apply; its vote views run 1, 2 and its lock views 1, 3.
5. A prepared certificate (v′,2) forms from P2, P3, P4.
6. P1, P2, P4 prepare v′ in view 5; P1 and P2, still locked on (v,1), cite (v′,2). All three lock and commit. Commit certificate for v′.

Result: conflicting commits, and only P2 fails a listed condition (weight 1 = F, not > F). Under a commit-relative condition P3 also fails (weight 2 > F).

## Literature
- Neu, Tas, Tse, [Snap-and-Chat Protocols: System Aspects](https://arxiv.org/html/2010.10447v1), §3; App. A (Def. 3, Lemmas 3–4, Thm. 5): HotStuff accountable safety, commit-relative condition. Closest to J6-A.
- Dong et al., [Bitcoin Staking](https://arxiv.org/html/2408.01896v5), App. K.2–K.5: identification (K.2); no transferable amnesia proof (Thms. K.1, K.2); repair (K.5). Closest to J6-B.
- Sheng et al., [BFT Protocol Forensics](https://doi.org/10.1145/3460120.3484566), Def. 3.2, §5: identification depends on vote contents.
- [Tendermint Ivy proofs](https://docs.tendermint.com/master/spec/ivy-proofs/): accountability and no-framing as separate checked properties.
- Haeberlen et al., [PeerReview](https://haeberlen.cis.upenn.edu/papers/peerreview-sosp2007.pdf) (SOSP 2007): separates proven-faulty from merely suspected nodes.
- Gheerbrant, Libkin, Sirangelo, [When is Naïve Evaluation Possible?](https://doi.org/10.1145/2463664.2463674) (PODS 2013): certain answers under open-world semantics.

**Limits.** These are questions, not rule amendments. Source: R4 §§2–4, 6, 9 and theory note §§2–4, 8 in the J6 research package. No human review, external submission or app release is implied. See [README.md](README.md) and [STATUS-INDEX.md](STATUS-INDEX.md).
