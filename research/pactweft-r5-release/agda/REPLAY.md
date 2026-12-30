# Wave 10 R2: R12 proof-only closure soundness repair

Candidate source / NOT_RUN for exact staged R2. Immutable Wave 10 R1 parent 66d66f3f0fa2ed3a2a535091e8ffbe8c84eb6ebb. Native R1 compiler HOLD; owner reports the exact order relation conversion correction passed a disposable local replay. No independent staged R2 receipt yet. Immutable Agda R2 parent 5bb1f5363057b2f15d53f74e9717faa3d193da2a. R12 text-only audit matched supplied prior 245 Lean axiom checks, 18 semantic controls per stack and no drift; the six mutation diffs were not supplied, so mutation contents were not independently confirmed. Do not present these as new candidate receipts.

The R12 claim correction is executable mathematics: ClosureSound is a universal external implication from ClosureSignatures (distinct signer roster, weight strictly above F, exact verified canonical typed log tuple) to actual real completeness and uniqueness, fixed over all candidate logs of this policy and occurrence. Local authenticated closed acceptance does not take a caller-selected realComplete relation. closed_release_real_complete / closedReleaseRealComplete apply the actual accepted signer evidence to the fixed external assumption. aDone_boundary_both_held / aDoneBoundaryBothHeld now require that external assumption and the real complete both log; deleting signature acceptance removes the needed premise. closed_release_real_verdict derives verdict soundness for the real complete log. The honest-signer bound is proved from bad weight at most F and signer weight above F, and an explicit honest signer closure-soundness premise yields quorum soundness. No claim real signature verification, honest signers, actual log completeness, or canonical encoding proven. Symbolic fixture checks all typed policy and identity fields; not actual trust infrastructure. ScopeUnique is a named external premise for fixed policy/domain/observation ID/bytes, with instance uniqueness theorems; real distinct-slot encoding is external. ReadyFrom checks reachable included lower-view certificates but not actual chronological vote timing. Prior lock uses earlier commit votes only; exact R4 equivalence remains unknown pending R4 rule text. No runtime/test track edits or public/authority mutation. Runtime R12 landed-push EFFECT_UNKNOWN, missing transition mutation, and exit-code logging remain separate.

Agda 2.9.0: isolated worktree; agda --safe --without-K -i . C1J6AuthBoundaryMirror.agda, 8 positives exit 0, zero warnings/metas/postulates. All three pinned core files byte-identical; --without-K mandatory by CLI. Verify SHA256SUMS pre/post. Every negative file is byte-identical to the parent; exact expected source lines and semantic text retained below. Verify actual compiler diagnostics and mutation diff bytes. R12 supplied prior results are not proof of current candidate execution.

## Expected negative-control diagnostics (source line and semantic mismatch, not observed R2 logs)

| File | Expected failing line | Expected diagnostic |
|---|---:|---|
| FalseWave4CCompromisedKeyCredited.agda | 11 | [UnequalTerms]: false != true custody |
| FalseWave4CForgedSignatureAccepted.agda | 11 | [UnequalTerms]: false != true verification |
| FalseWave4CMismatchedKeyPinAccepted.agda | 11 | [UnequalTerms]: 12 != 11 pin |
| FalseWave4CUnverifiedVoteAttributed.agda | 11 | [UnequalTerms]: payload value mismatch |
| FalseWave4HeldOtherOccurrence.agda | 12 | [UnequalTerms]: 1 != 2 occurrence |
| FalseWave4HeldUnknownEffects.agda | 12 | [UnequalTerms]: false != true effects |
| FalseWave4LockChangedCitation.agda | 12 | [UnequalTerms]: nothing != just (pair 2 1) |
| FalseWave4PartialContainsSecondCommit.agda | 14 | [UnequalTerms]: false != true verdict |
| FalseWave5TagActorMismatch.agda | 6 | [UnequalTerms]: tag actor mismatch |
| FalseWave5TagDomainMismatch.agda | 6 | [UnequalTerms]: tag domain mismatch |
| FalseWave5WrongActor.agda | 11 | [UnequalTerms]: false != true verification |
| FalseWave5WrongDomain.agda | 11 | [UnequalTerms]: false != true verification |
| FalseWave6BareCertRelease.agda | 19 or 22 | [UnequalTerms]: commit-vote membership expects prepare-only list |
| FalseWave6InventedPriorLock.agda | 12 | [UnequalTerms]: invented lock value 99 |
| FalseWave7StalePriorLock.agda | 12 | [UnequalTerms]: view 2 cannot be bounded by 1 |
| FalseWave7StrayUnbackedCommit.agda | 18 | [UnequalTerms]: 0 != 1 value at identical view |
| FalseWave8MissingCitation.agda | 14 | [UnequalTerms]: nothing != just (pair 3 2) |
| FalseWave8UnbackedCitation.agda | 17 | [UnequalTerms]: certificate membership requires nonempty preps but preps empty |

## Mutation acceptance

In isolated disposable projected gates, remove exactly the Valid field and its corresponding supplied proof argument; the vote-clause control must compile. Remove exactly CommitVotesBacked and its supplied argument; the stray commit control must compile. Remove exactly the prepared certificate membership requirement in MatchingPrep/C.backing, with its constructor argument/projected dependent fixture omitted, and FalseWave8UnbackedCitation must compile with actual PrepValid, reachability, inclusion and strict view bounds preserved. Never count malformed mutation, parser failure, false side lemma or missing import as a killed mutant. Record actual source/manifest SHA256, commit ID, compiler version, observed line and diagnostic, pre/post hashes and exits. No staged native replay or mutation acceptance claimed yet.
