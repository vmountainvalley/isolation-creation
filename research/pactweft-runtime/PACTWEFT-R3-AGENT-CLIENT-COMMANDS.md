# Pactweft R3 — client command and receipt reference

These are research examples, NOT_RUN, drawn from the official documentation
below. Check installed client version and exact help first; flags and formats
change. Use a fresh approved isolated checkout and a single admitted occurrence.
Never use a permission bypass, secret export, private conversation scraping,
automatic fallback to another client, or an unapproved network/provider call.
Where a client flag does not enforce read-only behavior by itself, require an
independently verified read-only sandbox/tool policy. Coordinator dispatch and
provider execution are outside the local R3 CLI.

| Client | Version/help and bounded example | Receipt and accounting |
|---|---|---|
| Codex CLI | codex --version; codex exec --help | codex exec --json --sandbox read-only "Review the fictional note without changing files." |
| Claude Code | claude --version; claude --help | claude -p --output-format json --permission-mode plan --tools "Read" --disallowedTools "mcp__*" "Read the fictional review note." |
| Gemini CLI | gemini --version; gemini --help | gemini -p "Review the fictional note; no writes." --approval-mode plan --sandbox --output-format json |
| Antigravity CLI | agy --version; agy --help | agy -p "Review the fictional note; no writes." --mode plan --sandbox --output-format json --print-timeout 10m |
| OpenCode | opencode --version; opencode run --help | opencode run --agent plan --format json "Review the fictional note without modifying files." |
| Hermes Agent | hermes --version; hermes chat --help | hermes chat -q "Review the fictional note; no tools or writes." --oneshot --format stream-json |

Claude plan/tools flags alone do not establish MCP isolation; verify effective
policy. OpenCode plan may write plan files; require separately enforced read-only
scope. Hermes only after verified approvals.single_query_mode: deny and
independently scoped tool/environment policy; do not use the direct -z form
which can authorize flagged commands. Antigravity GUI/Desktop is not
automatically equivalent to its CLI; where CLI unsupported, submit exact
screened actual source/evidence and mark provider counts NOT_AVAILABLE.

Official references:
- Codex CLI: https://learn.chatgpt.com/docs/developer-commands?surface=cli
  and https://developers.openai.com/blog/eval-skills
- Claude CLI: https://code.claude.com/docs/en/cli-reference
  and https://code.claude.com/docs/en/agent-sdk/cost-tracking
- Gemini CLI: https://geminicli.com/docs/cli/headless/ and
  https://geminicli.com/docs/cli/cli-reference/
- Antigravity CLI: https://antigravity.google/docs/cli/headless/ and
  https://antigravity.google/docs/cli/reference/
- OpenCode: https://opencode.ai/docs/cli/commands/ and https://opencode.ai/docs/agents/
- Hermes: https://hermesagent.com/docs/reference/cli-commands and
  https://hermesagent.com/docs/user-guide/security

## Exact occurrence evidence

Bind actual source/event/deliverable bytes and return code to the admitted
occurrence, context and method. Capture only the approved execution in fresh
exclusive output files. Preserve stdout/stderr exact byte hashes, native
session ID where reported, executable/tool version, actual terminal result,
input/prompt hash and independent checker evidence. Do not use a model's own
JSON confidence or exit 0 as a proof. A failed or interrupted invocation does
not automatically refund a charged proposal or permit a second effect.

Reported usage fields, when available:
- Codex JSONL terminal turn.completed.usage: input_tokens,
  cached_input_tokens, output_tokens. Cache input is not counted twice.
- Claude JSON result usage, total_cost_usd, modelUsage if present. Main-loop
  usage and cumulative resumed session/modelUsage are different scopes; no
  summing cumulative sessions, estimate is not billed amount.
- Gemini JSON stats or stream terminal result model stats; version-specific
  fields only where actual documented semantics are known.
- Antigravity terminal usage input_tokens/output_tokens/thinking_tokens/
  cache_read_tokens/total_tokens where supplied, cumulative sessions not added
  together; quota output is not per-task token evidence.
- OpenCode NDJSON: no assumed stable token schema; validate actual observed
  version-specific fields or NOT_AVAILABLE. Session export --sanitize is
  version-dependent and not proof no private content remains.
- Hermes terminal stream-json result: tokens.input/output/total/cache_read/
  cache_write where documented and actually emitted, complete result plus
  process exit agreement; replay gaps must be explicit.

The R3 adapter accepts exact canonical role/attempt/context-bound evidence.
Provider-reported counts are distinct from proposal charges and from estimated
money. Missing, partial, ambiguous or conflicting results stay UNKNOWN or
NOT_AVAILABLE, never zero; do not infer token savings from compact frames.
