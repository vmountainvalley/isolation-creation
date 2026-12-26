# Isolation Creation Trust Core

**Proposed architecture and research goals. Not a claim that these capabilities are implemented or qualified.**

Trust Core is the proposed foundation that lets Isolation Creation grow without treating a new feature as automatic authority. It is intended to help people understand what they can trust, why, and what happens when evidence is incomplete.

## Five distinct kinds of trust

| Question | Design objective |
|---|---|
| Identity: who is this? | Recognize a person, device or publisher under an explicitly established trust relationship. |
| Confidentiality: who may read this? | Personal information stays local by default, and sharing is an intentional choice. |
| Authenticity: where did this come from? | Software, learning materials and recovery resources should be independently verifiable as coming from their declared source. |
| Authorization: what may they do? | Capabilities require clear, narrowly bounded permissions, including revocation and changes in trust. |
| Governance: what has the group decided? | Informational decisions remain separate from identity, publishing, permissions and any future qualified binding decision. |

A publisher is not automatically a group owner. A device identity is not automatically permission to see personal documents. A recommendation is not a decision. A backup is not proof of current authority.

## The long-term goals

- Preserve personal data under user control, with understandable privacy and recovery choices.
- Support trustworthy provenance of educational content, application updates and recovery resources, especially when a person is offline.
- Make trust explicit, voluntary, understandable and revocable; independently organized communities should be free to remain independent or withdraw.
- Prefer established, reviewed standards and platform mechanisms rather than inventing new cryptography.
- Make algorithm changes and recovery independently reviewable, with honest documentation about what evidence cannot establish.
- Keep advanced capabilities off until separately qualified, without making beginners manage advanced details.

A decade from now, a person should ideally be able to carry educational and recovery material into an isolated community and independently judge its origin and integrity. That is an ambition, not a demonstrated guarantee. Currentness and revocation have particular limits without trustworthy timely information.

## Current boundary

The private practice preview does not encrypt notebook contents. Trust Core is not an implemented, independently reviewed or production-qualified security architecture in this repository. No key material, security tooling or operational configurations are published here.

Pactbraid is separate mathematical research. Its published arithmetic propositions do not establish real-world security, authenticity, historical completeness, current authority, consensus or recovery behavior. Advisory-only V1 remains the current scope. Independent professional and human review, concrete implementation evidence and real-device qualification are still required.

For the broader ambition, see [the project overview](PROJECT.md).
