# Team operating model

**Human and agent operating norms, not code-enforced scheduling.** The objective is useful throughput and clear ownership, not keeping an agent busy for its own sake.

## Responsibilities

- Owner sets goals, scope, priorities, access and release decisions.
- Coordinator routes work and reports meaningful milestones and genuine decisions.
- Ops keeps the work board current, chases blocked handoffs, and ensures independent lanes have useful next steps.
- Architect helps keep shared definitions, interfaces and technical decisions coherent.
- Workers execute bounded, disjoint assignments. A designated Integrator holds sole repository write custody for each target branch or artifact.

Ops and Architect are lightweight functions, not extra approval tiers. They can contribute independent work as capacity permits. No one invents a new approval gate or duplicates a writer.

## Five-field board

| Owner | Deliverable / exact scope | State | Evidence | Next action / blocker |
| --- | --- | --- | --- | --- |
| One responsible role | One bounded artifact or decision | Running, complete, blocked, or not run | Exact result, source or receipt reference | Concrete next measurable step or genuine dependency |

Maintain at most seven active slots, including the coordinator; use available slots only for genuinely independent work. Split read-only reviews and separate-file tasks where helpful. One writer per artifact; no simultaneous edits to the same file, build, branch, queue, or runtime. Reviewers read separate copies. Handoff only after the prior writer's effects are reconciled.

QA and release blockers have first claim on resources. Research uses independent capacity and must not disturb a live run. Do not manufacture idle work, duplicate tests, or start a second build. After two rounds without externally verified progress, pivot to a materially different authorized approach or stop with the exact blocker. A blocked or finished lane releases its slot.

Report on real milestones, new failures, custody blockers, or decisions, not a stream of repetitive status. Keep accepted evidence and failed attempts visible; silence is not success. A user should not have to chase ordinary handoffs.
