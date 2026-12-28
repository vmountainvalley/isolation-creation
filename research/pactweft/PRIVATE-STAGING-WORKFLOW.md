# Why We Use a Private Staging Repo Across Multiple AI Model Families

When one AI writes code and pushes directly to a public repository, three things can go wrong:

- Private paths, machine names and secrets can end up in Git history, even if you remove them from a later commit.
- Unverified drafts can look like finished work.
- The same model family reviews its own work, potentially missing the same mistakes.

A private staging repository gives you a place to catch these problems before publishing.

## Use staging as an airlock

Put a private repository between your AI tools and the public project. It becomes a shared handoff point for three functions: builder, coordinator/architect, and independent auditor/replayer. Where practical, use different model families for building and independent verification.

Instead of dragging ZIP files out of scratch folders, hand the next model a commit SHA and a `SHA256SUMS` manifest. Everyone can inspect the exact same bytes. Unscreened drafts stay private.

Private does not mean safe for secrets: keep credentials out of Git entirely.

## The four-step loop

1. **Build on staging.** Assign one writer to the artifact. It writes the code, runs the ordinary tests and deliberate failure or mutation controls, saves the results, and pushes only to a private branch.
2. **Replay independently.** Give a different model family the exact commit SHA. It verifies hashes, scans for private information, reviews the code line by line, and independently reruns the relevant tests and proof checkers. Include optimized Python (`-O`) where applicable and semantic false controls that fail for the intended reason, not because an import or syntax is broken. Require zero hits in the defined privacy scan. A producer's `PASS` is not an independent result.
3. **Fix on staging.** Resolve real blockers in a successor commit, such as `R2`. Preserve previous evidence and repeat the failed checks against the exact corrected revision. Never weaken a real assertion to turn a test green. Don't publish first and try to clean up public history afterward.
4. **Promote explicitly.** A human authorizes publication only after independent `PASS` on the applicable checks, a clean privacy scan, and accurate `NOT_PROVED` / `NOT_RUN` labels for unfinished work. Copy only the verified revision to the public repository. A research `PASS` does not automatically authorize a production release.

## Keep it fast

- **One writer per artifact.** Parallelize independent files, separate deliverables and read-only audits. Don't have several agents editing the same thing.
- **Distinguish rules from enforcement.** A written team workflow is an operating agreement. A code-enforced gate is something the runtime actually checks. Don't confuse the two.

## The honest limit

Independent model review and private staging can catch real bugs, unsupported claims and accidental disclosures. They do not replace human peer review, security audits or production testing.

The goal is simple: **build privately, challenge independently, and publish only what you can substantiate.**
