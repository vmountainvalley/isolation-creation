# Isolation Creation — chat-first contributor workflow

Revision 1 • December 26, 2026 • Public knowledge and research contributions only.

Anyone can help with a small, verifiable contribution. A free AI account, a paid AI account, a local model, or no AI at all are all welcome. Use your own account and normal plan limits; never share provider credentials, API keys or account access. We do not pool credits, automatically dispatch chats, or require paid subscriptions.

## New here? Fix one sentence

Find one unclear sentence in a public guide. Write a clearer one. Open [issue 1](https://github.com/vmountainvalley/isolation-creation/issues/1), scroll to the bottom and add a comment with the page name, the old sentence, your clearer sentence, and whether you used AI. This is a complete contribution; no version number, pull request, AI account or task claim required. The following workflow is for larger contributions.

## 1. One shared source of truth

The public library and the GitHub contributor backlog are the gateway. Every contributor starts from the same published baseline, not someone else's model conversation.

- Public library: https://isolation-creation-library.diib.chatgpt.site
- Contributor backlog: https://github.com/vmountainvalley/isolation-creation/issues/1
- Frozen mathematical research baseline: commit `596649187b0e37da4d113fb1c02d469773f9bfb3`; research ZIP SHA-256 `eacd17aa343069d251a755817c21e638809a692b10d64a3b7e577e654e00b4bd`.
- Historical civilian knowledge public review preview: withdrawn from active public download; archive SHA-256 `b3c00f662cd0c43fbc33d8978215df212e2ad9b541c05a13198bbe79609950e4`. 17 original civilian educational and source-text files plus three manifest/guide files, public review only. Their original licenses remain noted individually; no blanket license expansion. Do not translate, adapt or redistribute rights-limited records.
- New licensed learning edition: `Isolation-Creation-Original-Learning-22-CC-BY-SA-4.0.zip` SHA-256 `6e6d1dee22171f5dd51165afd9b7dfde335eaf6ec789cd7a12b05a7783cdcd13`, exactly 22 original learning/reading records, CC BY-SA 4.0 only to the extent applicable rights can be granted. Other materials are held apart from the separate 56-record edition below.
- [56-record learning edition 1](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Learning-56-Edition1-CC-BY-SA-4.0.zip), 13,092 bytes, SHA-256 `e66d2870f4806348d20d206f282faa4a0a3baef1fc4c003145de70057598fb60`. The 56 new project-original/invented educational practice records in five exact content files are separate from the unchanged 22-record edition (78 records across two editions). CC BY-SA 4.0 applies only to the extent applicable project-grantable rights exist; historical restrictions and provenance remain documented, no broader rights or human educator/product qualification claimed. [Exact file list](https://isolation-creation-library.diib.chatgpt.site/Isolation-Creation-Learning-56-Edition1-File-List.md), 2,414 bytes, SHA-256 `bd010b573d94d8f44fcc5d5f79ef45f0961ed46f5818eb6682556ed3108e5ec4`.

For current documentation and UX, use the actual current GitHub main commit or the identified public preview version. Check the current public repository revision when you start. The frozen research archive is for replay, not the moving documentation branch. Check the public library for the current baseline before you start. Keep the exact commit, archive name, and hash with each contribution. If a later baseline appears, your prior result remains useful but is marked STALE REVIEW until someone checks whether the changes affect it. Never silently edit a previously verified submission to match the new version.

## 2. Choose and claim one task

Read the public backlog. Choose a small task you understand (one article, one translation, one region, one theorem, one documentation claim, or one observed UX issue). Comment on issue #1 with:

```
Claim: [lane/task] — [file, topic, language or region]
Baseline: [commit or archive SHA]
Expected output: [one short Markdown result]
```

Do not claim more than you can finish. Check for an active claim first or choose a different example; duplicate independent review is useful only when identified as such. The Coordinator tracks ownership and resolves collisions. If you cannot continue, update your claim so someone else can take over. No personal details are required.

## 3. Make your chat do one useful job

1. Open your own regular ChatGPT, Claude, Gemini, other AI assistant or local model. Free accounts are welcome. Paste the public file or the relevant excerpt into the chat; where uploads work, attach the individual original public file. Extract a ZIP first and attach only what the task needs. Never assume the model opened a link or read the archive.
2. Choose a copy-ready task prompt on the public library or in CONTRIBUTOR-CHAT-PROMPTS.md. Replace the placeholders with your claimed task and pinned baseline.
3. Let the model draft or review the material. Ask it to identify source citations and unknowns. If the model cannot access a source, supply the source yourself or label it unavailable. Do not share personal files, private Space content, credentials or unreviewed operational material with any model.
4. Read and check the output; you are the contributor, not the model. Verify important claims against original sources, local language knowledge or exact mathematical statements. Disclose AI assistance; an AI's agreement is not independent human validation.
5. Copy the result as Markdown. Submit via an issue or a focused pull request if your change concerns the repository's published documentation. If you only have email, use the public contact route and include the same template. You do not need to connect AI provider accounts.

### Provider choices

- ChatGPT Free supports everyday chats, web research, file uploads and data analysis subject to usage limits. Its shared Space Pages require an eligible Plus, Pro, Business or Enterprise account with Space access, not Free. Public GitHub and the public library remain open to Free contributors.
- Claude Free supports individual chats and personal projects; organization project sharing requires an appropriate Team/Enterprise account. Start with ordinary chat; a personal project is optional.
- Gemini offers file analysis where available, with plan and account limits; individual text chat is sufficient.
- Other AI applications or offline models work with the same text and Markdown process. If a tool cannot open files, paste only the relevant section and use manual source checking. No provider integration is necessary.

Official capability references: [ChatGPT Free](https://help.openai.com/en/articles/9275245-chatgpt-free-tier-faq), [ChatGPT Space](https://help.openai.com/en/articles/20001549-getting-started-with-space-in-chatgpt), [Claude Projects](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects), [Claude file uploads](https://support.claude.com/en/articles/8241126-upload-files-to-claude), [Gemini file uploads](https://support.google.com/gemini/answer/14903178). Availability and limits may change; small plain-text tasks are the common fallback.

## 4. Submission template (copy this exactly)

```markdown
# Contribution: [short meaningful title]
- Lane/task:
- Backlog issue or related issue:
- Baseline commit or archive name and SHA-256:
- Exact article/file/section:
- Language/region (if relevant):
- Model/provider used (or none); AI assistance disclosed:
- Human review I performed:

## Proposed change or result
[Original text, factual correction, reference list, or precise mathematical critique. For an edit, include exact replacement text and identify the original passage.]

## Evidence
- Source title / official URL / date checked:
- What I personally checked:
- What I did not check (NOT_RUN / UNKNOWN):
- License or permission for new material:
- Assumptions, uncertainty, and limits:

## Further review needed
[One concrete next check or question, or "none identified".]
```

Do not paste an entire private conversation, provider login, long copyrighted material or raw unverified AI transcript as the contribution. Prefer the concise result and sources. If credit is desired, include a public handle and permission to list it; no personal identity proof is required for ordinary public tasks.

## 5. Review and maintain sync

- **Proposed:** the contributor submits a bounded artifact with source version and evidence.
- **Needs revision:** a reviewer identifies a specific gap, incorrect citation, unclear language, stale baseline or missing rights. Return one actionable correction, not an endless rewrite loop.
- **Reviewed:** a human reviewer examines the proposal. A second model family may help spot discrepancies, but does not substitute for the human on language, content rights, formal mathematics, privacy or release-critical claims.
- **Accepted for integration:** the maintainer/integrator accepts only the relevant reviewed change. If the original baseline changed, compare affected files and repeat only necessary checks. Do not treat general agreement as proof.
- **Published:** a new exact public revision and manifest are posted after the approved update. Record the contribution and optional credit; keep prior revisions readable. A public proposal or code/example change does not qualify a production feature.

Coordinator (Operations) manages the single public backlog, prevents duplicates, routes reviews and records gaps. Workers contribute small pieces. Independent QA or domain experts review evidence, not just whether a model sounds certain. The Integrator is the authorized writer for accepted repository changes; the Owner retains final decisions. This is the public counterpart of the existing private workflow, not a second independent software-production system. Public knowledge contributions do not automatically enter the private app build.

Maintain one dated public baseline and a small change log, with exact file hashes and source references. Public contributors can submit from any AI provider at any time. No real-time chat synchronization: the artifact, claim, review and revision are the synchronization points.

## 6. Participation and future organization

The founder plans a contributor sub-organization inside the founding Isolation Creation station/federation at launch. It is a proposed future structure, not an active group today. Participation is open to all useful, safe and checkable contributions, with invitation-by-request for the private Space. Eligibility depends on the recipient's ChatGPT plan and account; allow ordinary GitHub/email submission for everyone else. No automatic federation ownership, votes, Trust Core permissions, release/signing authority, credential access or deployment access.

People with suitable non-production devices or technical expertise may volunteer for future scoped crypto and platform qualification. Provide only a device model, OS version, capabilities claimed by its official documentation and availability for separately approved non-production tests; do not send serial numbers, sensitive data or private/production keys. No device is presumed qualified and no purchase is required.

## 7. What we need first

1. Locally reviewed language packs, especially Nigeria's Hausa, Igbo and Yoruba; all languages and regional knowledge welcome.
2. Country/region reference inventory and fact/source/rights checks; do not claim every region is covered.
3. Accessible original offline lessons and beginner explanations.
4. Technical reviewers for architecture, platform assumptions, recovery, usability and exact test evidence.
5. Applied cryptography, distributed-systems and formal-methods experts for the public 26-statement research, conceptual limitations and review questions.
6. Document, provenance and accessibility review across the remaining roadmap.

We are preparing original civilian knowledge and public mathematical research. The private practice app, production Trust Core, binding voting, connected services and actual financial systems remain unqualified or held. Do not conduct live attacks or operate third-party/hazardous systems to contribute. Work within the public scope and separate authorized review/testing processes.
