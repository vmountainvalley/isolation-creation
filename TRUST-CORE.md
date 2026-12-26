# Isolation Creation Trust Core

**Proposed architecture and research goals. Not a claim that these capabilities are implemented or qualified.**

Trust Core is the proposed foundation that lets Isolation Creation grow without treating a new feature as automatic authority. It is intended to help people understand what they can trust, why, and what happens when evidence is incomplete.

**Post-quantum migration is a design requirement.** Evaluate standardized NIST ML-KEM (FIPS 203), ML-DSA (FIPS 204) and SLH-DSA (FIPS 205), with algorithm agility. Actual PQC implementation, hybrid interoperability and real-device qualification are NOT ESTABLISHED.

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

## Independent builder path

The goal is for independent builders to understand the same trust questions without relying on a founding station, a founding federation, a central account or a project-operated authority. Begin on one computer, separate user-owned data from public learning material, and prefer portable formats and independently checkable evidence. Ordinary backup and recovery practice should use invented data before relying on it for personal information.

Use the [independent Trust Core builder guide](TRUST-CORE-BUILDER.md) to frame the architecture and review questions. Identify assumptions, established standards and platform mechanisms, provenance, separation of permissions, lifecycle and recovery boundaries, and what each source of evidence can and cannot establish. Start with the simplest adequate design; do not invent new cryptography or infer operational authority from mathematical examples.

Builders should be free to choose their own trust relationships or remain offline. A device identity, software publisher, trusted record, or recovery copy is evidence for specific purposes only, not a universal credential or binding group decision. Sharing and connected functionality stay optional and separately qualified. This is a design and evidence path, not a qualified implementation, a live service setup guide or a release.

## Current boundary

The private practice preview does not encrypt notebook contents. Trust Core is not an implemented, independently reviewed or production-qualified security architecture in this repository. No key material, security tooling or operational configurations are published here.

Pactbraid is separate mathematical research. Its published arithmetic propositions do not establish real-world security, authenticity, historical completeness, current authority, consensus or recovery behavior. Advisory-only V1 remains the current scope. Independent professional and human review, concrete implementation evidence and real-device qualification are still required.

For the broader ambition, see [the project overview](PROJECT.md).
