# Pactweft R4.3 - how our research team is organized

**Status at 2026-12-29 02:37 UTC:** a fresh internal R4.3 TEST_ONLY coordinator with 9/9 existing worker readiness acknowledgments; six cloud and three native device workers. The prior ledgers were archived instead of imported. At enrollment: 0/40 proposals, 0 active tasks; seven permitted lanes. This is a working internal research pilot, not production authorization or cryptographic identity for every participant.

```mermaid
flowchart TD
  O["Owner: research goals, budget, release decisions"] --> D["Dot: sole coordinator and private ledger writer"]
  D --> P["Pactreason: admission, bounded inquiry and stop rules"]
  P --> G["Pactbraid: scoped custody and assignment"]
  G --> C["Cloud workers: Architect, Crypto, Ops, QA, Math-A, Math-B"]
  G --> S["Native Studio: macOS independent replay"]
  G --> W["Native Windows: x86_64 independent replay"]
  G --> M["Native Mini: independent QA"]
  C --> B["Builder gateway: exact artifact and worker observation"]
  S --> R["Replayer gateway: separate check and observation"]
  W --> R
  M --> R
  C --> R
  B --> T["Pacttally: scoped bilateral receipts and closure"]
  R --> T
  T --> D
  D --> A["Private staging: versioned artifacts and evidence"]
  A --> F["Independent Studio publisher: approved sealed public research"]
  F --> L["Public GitHub and project library"]
```

## Responsibilities

| Component | Responsibility |
|---|---|
| Owner | Defines useful research; controls spending, external effects and publication scope. |
| Dot | Single coordinator: admits tasks, binds one writer per deliverable, retains exact Git anchor, reconciles receipts. |
| Architect | Architecture and integration design. |
| Crypto | Formal and cryptographic review and adversarial tests. |
| Ops | Scheduling, custody, reconciliation and operations. |
| QA | Independent executable QA and readback. |
| Math-A and Math-B | Independent mathematical research, proof/evidence and epoch work. |
| Studio native worker | Independent macOS replay and research publication under an explicitly authorized allowlist. |
| Windows native worker | Native Windows verification and replay. |
| Mini native worker | Separate native QA/replay, preserving the released app. |

There are nine enrolled worker labels, not nine simultaneous jobs. Up to seven active tasks under the current policy, constrained by available workers, scope, family cap and budget. A seventh permitted research lane is not an additional named worker. Two distinct disposable signed-Git role keys represent the builder and replayer **gateways**, not nine independently authenticated people or provider accounts. Different worker observations are bound to their actual roles and exact artifacts; the separate gateway recheck and signed receipt do not automatically prove the content or external identity.

## What happens in one cycle

1. Coordinator records the exact goal, expected artifact and checker, root/config, occurrence, budget and distinct assigned builder/replayer.
2. Pactreason charges admission before work and parks stagnant or insufficiently evidenced lanes, rather than asserting a false conclusion.
3. Pactbraid records responsibility and flags incompatible evidence; one authorized writer, no silent replacement.
4. The builder produces the candidate. The separate replayer checks the same bytes and context. Pacttally deduplicates exact receipts and only closes the admitted scope when prerequisites match.
5. Dot retains the signed Git journal and a separate anchor. Staging remains private; only independently reviewed, approved release artifacts are promoted. A missing receipt is HOLD or UNKNOWN, not a success. Records are not currency.

A real internal cloud task was completed in a separate bounded pilot before the team reset: one admitted task, separate builder and replayer checks, signed role acknowledgments, and FINAL_EXECUTABLE_PASS for its scoped checker. This does not prove arbitrary research claims or real provider identity. The current nine readiness receipts verified the pinned R4.3 runtime and matched the current authority. Four cloud workers used the coordinator's independently read-back pointer plus their own local pin checks; two cloud workers and three native workers independently fetched the pinned authority through their existing routes. These are standby readiness observations, not nine completed tasks. Actual provider token use remains NOT_AVAILABLE and savings NOT_MEASURED.

## Replicate this in your own cloud

Start with [R4.3 Cloud Quickstart](PACTWEFT-R4.3-CLOUD-QUICKSTART-PROMPT.md) and the [copy-paste starter](PACTWEFT-R4.3-DOT-STARTER-PROMPT.md). Use a new private workspace and your own fresh local test ledger. Do not join our internal team or import our records. Start with one builder and a separate replayer; expand only to available genuinely independent workers. The public preview is TEST_ONLY, requires supported tools, and does not grant production authority.
