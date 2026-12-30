# Wave 10 R2: R12 proof-only closure soundness repair

Candidate source / NOT_RUN for exact staged R2. Immutable Wave 10 R1 parent 66d66f3f0fa2ed3a2a535091e8ffbe8c84eb6ebb. Native R1 compiler HOLD; owner reports the exact membership case split correction passed a disposable local replay. No independent staged R2 receipt yet. Immutable Lean R1 parent 5204bb3ccca670a93ff04400edb79f834db95e28. R12 text-only audit matched supplied prior 245 Lean axiom checks, 18 semantic controls per stack and no drift; the six mutation diffs were not supplied, so mutation contents were not independently confirmed. Do not present these as new candidate receipts.

The R12 claim correction is executable mathematics: ClosureSound is a universal external implication from ClosureSignatures (distinct signer roster, weight strictly above F, exact verified canonical typed log tuple) to actual real completeness and uniqueness, fixed over all candidate logs of this policy and occurrence. Local authenticated closed acceptance does not take a caller-selected realComplete relation. closed_release_real_complete / closedReleaseRealComplete apply the actual accepted signer evidence to the fixed external assumption. aDone_boundary_both_held / aDoneBoundaryBothHeld now require that external assumption and the real complete both log; deleting signature acceptance removes the needed premise. closed_release_real_verdict derives verdict soundness for the real complete log. The honest-signer bound is proved from bad weight at most F and signer weight above F, and an explicit honest signer closure-soundness premise yields quorum soundness. No claim real signature verification, honest signers, actual log completeness, or canonical encoding proven. Symbolic fixture checks all typed policy and identity fields; not actual trust infrastructure. ScopeUnique is a named external premise for fixed policy/domain/observation ID/bytes, with instance uniqueness theorems; real distinct-slot encoding is external. ReadyFrom checks reachable included lower-view certificates but not actual chronological vote timing. Prior lock uses earlier commit votes only; exact R4 equivalence remains unknown pending R4 rule text. No runtime/test track edits or public/authority mutation. Runtime R12 landed-push EFFECT_UNKNOWN, missing transition mutation, and exit-code logging remain separate.

Lean 4.37.1: isolated worktree; LEAN_PATH=. Build C1, ConditionalNoFraming, C1Trace, C1NoFramingBridge, C1J6Wave2, C1J6PartialLock, C1J6AuthBoundary in order using lean -DwarningAsError=true -o Module.olean Module.lean, exit 0 and zero warnings/sorryAx. Print all theorem axioms. Verify SHA256SUMS pre/post. Every negative file is byte-identical to the parent; exact expected source lines and semantic text retained below. Verify actual compiler diagnostics and mutation diff bytes. R12 supplied prior results are not proof of current candidate execution.

## Expected negative-control diagnostics (source line and semantic mismatch, not observed R2 logs)

| File | Expected failing line | Expected diagnostic |
|---|---:|---|
| FalseHeldOtherOccurrence.lean | 5 | decide rejected (false): occurrence 1 ≠ receipt 2 |
| FalseHeldUnknownEffects.lean | 5 | decide rejected (false): effectsSettled=false |
| FalseLockChangedCitation.lean | 6 | decide rejected (false): missing literal citation |
| FalsePartialContainsSecondCommit.lean | 12 | decide rejected (false): false verdict contradicts reachable conflict |
| FalseWave4BCompromisedKeyCredited.lean | 3 | decide rejected (false): custody=false |
| FalseWave4BForgedSignatureAccepted.lean | 3 | decide rejected (false): verifier rejects signature token |
| FalseWave4BMismatchedKeyPinAccepted.lean | 3 | decide rejected (false): key pin 12 ≠ 11 |
| FalseWave4BUnverifiedVoteAttributed.lean | 3 | decide rejected (false): payload mismatch |
| FalseWave5TagActorMismatch.lean | 3 | decide rejected (false): tag actor mismatch |
| FalseWave5TagDomainMismatch.lean | 3 | decide rejected (false): tag domain mismatch |
| FalseWave5WrongActor.lean | 3 | decide rejected (false): wrong requested actor rejected by verifier |
| FalseWave5WrongDomain.lean | 3 | decide rejected (false): wrong requested domain rejected by verifier |
| FalseWave6BareCertRelease.lean | 13 or 16 | decide rejected (false): commit-vote membership missing; genuine prepared backing present |
| FalseWave6InventedPriorLock.lean | 8 | decide rejected (false): invented lock value 99 |
| FalseWave7StalePriorLock.lean | 13 | decide rejected (false): maximum earlier lock view 2 exceeds 1 |
| FalseWave7StrayUnbackedCommit.lean | 9 | decide rejected (false): certificate value 0 ≠ stray commit value 1 at same view |
| FalseWave8MissingCitation.lean | 6 | decide rejected (false): missing citation vs some (3,2) |
| FalseWave8UnbackedCitation.lean | 6 | decide rejected (false): certificate membership in empty preps; real PrepValid proof succeeds |

## Mutation acceptance

In isolated disposable projected gates, remove exactly the Valid field and its corresponding supplied proof argument; the vote-clause control must compile. Remove exactly CommitVotesBacked and its supplied argument; the stray commit control must compile. Remove exactly the prepared certificate membership requirement in MatchingPrep/C.backing, with its constructor argument/projected dependent fixture omitted, and FalseWave8UnbackedCitation must compile with actual PrepValid, reachability, inclusion and strict view bounds preserved. Never count malformed mutation, parser failure, false side lemma or missing import as a killed mutant. Record actual source/manifest SHA256, commit ID, compiler version, observed line and diagnostic, pre/post hashes and exits. No staged native replay or mutation acceptance claimed yet.
