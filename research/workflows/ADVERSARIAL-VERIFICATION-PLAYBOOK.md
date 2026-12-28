# Adversarial verification playbook

**Operating guidance, not an enforcement claim.** Research is separate from shipped applications. A written checklist does not make a controller, a proof assistant, or a deployment system enforce it.

## The four-gate research loop

1. **Freeze the question.** State the exact objects, rules, assumptions, caps, failure precedence, non-goals and version boundaries. Preserve existing sealed versions. Missing, conflicting, or stale evidence is UNKNOWN/HOLD, not approval or wrongdoing.
2. **Try to break it.** Build a small executable model of the actual rule. Seek non-vacuity, counterexamples, boundary cases, duplicate/replay behavior, malformed inputs, and deliberately weakened rules. Record expected and observed results. A finite search can refute a universal claim; a clean finite search does not prove it.
3. **Prove the frozen core.** In Lean 4.37.1, derive the desired statement from explicit definitions and assumptions, not a supplied conclusion or opaque Boolean label. Compile the exact source, reject sorryAx, print named axioms, and run importing semantic false controls. A false control must fail for the intended false mathematical claim; syntax, import, or dependency failures are not credit.
4. **Mirror and replay.** Once the first statement is stable, independently check its counterpart in Agda 2.9.0 with --safe, no postulates, and genuine semantic controls. Preserve raw outputs, exact command/exit status, toolchain identity, and a SHA-256 manifest. Distinguish allowed standard axioms from unsupported assumptions.

## Independent adversarial review

Use three or four independent model reviews where useful, each anchored to the same pinned source and evidence. Ask reviewers to challenge definitions, search for counterexamples, inspect dead fields and silent defaults, test scope differences, and check primary literature. Do not substitute consensus for proof. Reconcile disagreements by exact source, independently reproduced results, or an explicitly unresolved finding. Independent native compiler replay is distinct from static reading and producer tests. Reviewers do not change the sole writer's artifact.

## Evidence labels

- **PROVED:** exact theorem compiled under the named toolchain and disclosed assumptions. It does not certify a runtime, a security system, or deployment.
- **NOT_PROVED:** a paper argument, uncompiled source, incomplete proof, or unsupported generalization.
- **NOT_RUN:** a test or checker was not executed. Proposed controls do not count as results.
- **PASS/FAIL:** an actual test outcome for its exact artifact and context.
- **UNKNOWN/HOLD:** evidence is missing, stale, contradictory, or insufficient.
- **NOT_IMPLEMENTED:** a design or experiment has not become a running feature.

Never pad theorem counts, silently weaken a test, or erase failing evidence. Keep successors separate from drafts; log exact failing assertions and changes. Obtain independent human subject-matter review before a scientific novelty claim or real-world security adoption.
