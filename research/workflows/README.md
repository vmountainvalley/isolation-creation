# Research Operating Workflows

> **Operating guidance only — not code-enforced automation or release qualification.** Written procedures describe how human owners and AI agents coordinate, verify, and promote research artifacts; they do not substitute for runtime enforcement, independent compiler replay, security audits, or human review.

## Documents in This Folder

| Document | What it covers |
| --- | --- |
| [**Adversarial Verification Playbook**](ADVERSARIAL-VERIFICATION-PLAYBOOK.md) | The four-gate research loop (freeze question → try to break it → prove in Lean 4.37.1 → mirror in `--safe` Agda 2.9.0), independent multi-model review, and strict evidence labels (`PROVED`, `NOT_PROVED`, `NOT_RUN`, `PASS`/`FAIL`, `UNKNOWN`/`HOLD`, `NOT_IMPLEMENTED`) |
| [**Gate and Staging Workflow**](GATE-AND-STAGING-WORKFLOW.md) | Gate 1 (offline merged candidate), Gate 2 (isolated local readback), separate authorization for live wiring, artifact screening/custody, and the private-staging-to-public airlock |
| [**Team Operating Model**](TEAM-OPERATING-MODEL.md) | Lightweight human + AI role boundaries (Owner, Coordinator, Ops, Architect, Workers/Sole Integrator), five-field status board, concurrency cap, one-writer custody, and stagnation stop rules |
| [`SHA256SUMS`](SHA256SUMS) | Exact 1-to-1 SHA-256 manifest for all files in this directory (`shasum -a 256 -c SHA256SUMS`) |

---

[← Back to Repository Home](../../README.md) · [← Pactweft & Pactbraid Research](../pactbraid/README.md)
