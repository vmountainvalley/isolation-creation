# P26 civilian source preview — readable review packet

This is a read-only presentation of the exact screened 16-file source-review packet for Wi-Fi education, recovery practice, fictional device practice and privacy learning. It is not a buildable application or product release. Independent source/static reviews do not qualify native compilation, GUI, actual networking, real-data recovery, devices, AI inspection, security or permissions. Native and GUI remain NOT_RUN for these new lanes. Scope and rights notices in the enclosed README apply; no additional license or authority is granted.

[Download exact original 16-member ZIP](Isolation-Creation-P26-Civilian-Source-Preview.zip) (22,486 bytes; SHA-256 `83e4fb786e0340346e7bd759e9d4a3148f8d0ce6002c75ab36eb041791c63913`). This Markdown is a readable rendering; the ZIP preserves original file names, relative paths and bytes. Manifest SHA-256 `18846567372ee34890ac9cdc17840b2992258708e2ec7411e241624ee1ad936f`.

## README.md

SHA-256: `8281301ba7498de257d4f554e599bf00bec5ee92b631f3226aafa7a29138bcc2`

````markdown
# Isolation Creation — P26 civilian practice source preview

**Review only. Not a release, installer or runnable complete app.** Four separate original SwiftUI source candidates demonstrate small, local, fictional learning interfaces. Source-level and portable static checks do not qualify native Swift compilation, actual product GUI, accessibility or any external functionality. The original candidate bytes are preserved; this package deliberately omits private working documentation, external mockups and raw evidence not selected for disclosure.

## Source review map

| Folder | Proposed entry point | Current evidence |
|---|---|---|
| `wifi-learning/` | `CivilianWiFiLearningView()` with model source | Producer and independent 15/15 portable static checks passed. Standalone Swift model harness has 155 planned checks, NOT_RUN. |
| `recovery-practice/` | `CivilianRecoveryPracticeView()` | Producer and independent 14/14 portable static checks passed. |
| `veilweir-practice/` | `CivilianPrivacyLearningView()` | Independent 11/11 static checks passed. Six Swift XCTest cases are specifications, NOT_RUN. |
| `device-practice/` | `CivilianDevicePracticeView()` | R2 corrected empty default selection and explicit choice; producer and independent 11/11 portable static checks passed. |

Each view is a separate source candidate, not four qualified packs. There is no integrated/native app executable in this preview. No new pack IDs; the roadmap is 106 planned, 0 qualified. Do not add an independent test harness with its own entry point to an application target. Review static source and tests in their own folders. Actual native compile, GUI, keyboard, VoiceOver, user testing and product release are NOT_RUN in this package. Other historical evidence belongs to its exact earlier artifact, not these files.

## What is intentionally absent

No live networking, device discovery/pairing, trust/permission grants, credentials, traffic collection, real file export, installation image, boot or recovery, model discovery/installation/inference, provider connection, external sending, real user records, account changes or operational workflows. The examples are invented. No encryption, retention, restoration, security, privacy or diagnostic guarantee is established. No source/asset from external mockup packages is included. No screenshots, private identifiers, binaries or runnable automation adapters.

The [design frontier](UX-FRONTIER.md) describes the screened UI requirements and review questions, not raw mockup contents or accepted runtime behavior. `SHA256SUMS` identifies the exact files in this preview. A digest checks equality to stated bytes, not authorship, licensing, freshness or production qualification.

## Scope of license

Original project source and test code in this package: Apache License 2.0, to the extent the project is authorized to grant applicable rights. Original documentation created for this preview: CC BY-SA 4.0, subject to the existing project attribution and rights limits. No broader licensing claim over previously held material, third-party sources, visual mockups, or public-domain/unprotectable elements. Refer to the repository's existing license and provenance notices. Veilweir is a working name, not a cleared trademark. The source preview is not a product endorsement or release approval.
````

## SHA256SUMS

SHA-256: `18846567372ee34890ac9cdc17840b2992258708e2ec7411e241624ee1ad936f`

````text
8281301ba7498de257d4f554e599bf00bec5ee92b631f3226aafa7a29138bcc2  README.md
f24608aa8b564cb1dba5b8cedc0edab912d277cfc6f7a26c84540259cbe5890c  UX-FRONTIER.md
ac3705db9f09cd218d2b391093f70aa19285bb8f9c97556167dd2e465aafdc1c  device-practice/CivilianDevicePracticeView.swift
d9dea5acaeed4e9fc5f2fa55e042862b6f10dbefef2b598dd160336d64ab9ad2  device-practice/STATIC-RESULT.txt
9cf20a8862f55a6e036b2a5c9ba1bec863a52a72a7e14a08b783466a14c69023  device-practice/check_source.py
c1ff95ea5cb982f751f4fe2740f886a2b9f42eb2e7195423c17a7e719a63c4b1  recovery-practice/CivilianRecoveryPracticeView.swift
8b1825bb50191c3b688920552460571f878a2cbf77f60e49b408b6791e6a56a8  recovery-practice/TEST-RESULT.txt
f7138a0d887f4760bb63f33cb338524f29dbc4723f43b88b7aab39c059a99a91  recovery-practice/test_static.py
917c74f5a5f11f7b0f5e76851a6bf4220704b1acee08808aacd30b48bc65752c  veilweir-practice/CivilianPrivacyLearningView.swift
28ff5419e1ca14461f5383d8a3b9b3bec25e2aead88abd966cabf5e227324a82  veilweir-practice/STATE-TESTS.swift
e4e56ec636d22b533f7be58624d1a6fb604358ddb73cb93b3cb32e57977b2c9d  wifi-learning/CivilianWiFiLearning.swift
e56d4e41f029726b862206d6439dd8660a34e1ceb51e515ab1bb87b6d91e2a4b  wifi-learning/CivilianWiFiLearningModel.swift
1ac4f5e140888e6bc46d99fcb8f091503b6a7e4b11205076f73197b77f8371b2  wifi-learning/ModelChecks.swift
b36e44ee70cd05f42958be8e6e184bc02e86642ffa8eadf0c2902a297a0e728b  wifi-learning/STATIC-RESULT.txt
0ae9c9cacf13888966eba13461f41f6f306331e3b94bce4c01e9b458636742f8  wifi-learning/static_checks.py
````

## UX-FRONTIER.md

SHA-256: `f24608aa8b564cb1dba5b8cedc0edab912d277cfc6f7a26c84540259cbe5890c`

````markdown
# Civilian design frontier: what is being reviewed

This is an original, condensed description of proposed user-interface requirements. It does not reproduce the external mockup archive, artwork or scripts. The public source preview shows only four small fictional practice areas. Everything else below is a planned learning or review pattern, not a working feature.

## Catalog and proposed visual scope

The planned catalog has 106 unique entries in 15 topical categories. The reviewed design metadata matched the canonical ID, original title, tier and roadmap status for all 106 entries. Tier counts: Easy 18, Medium 23, Hard 65. Roadmap labels: 37 V1 plan, 1 V1 partial, 2 locked, 66 later. Zero packs are qualified. A roadmap label is not permission, qualification or current availability.

A separate visual design inventory documented 271 screen/state rows in nine proposed areas: device practice (36), recovery kit practice (25), conceptual lab plan (26), Wi-Fi and logical separation (19), Wi-Fi learning/troubleshooting (69), lab learning (35), fictional report review (11), Veilweir (39), and fictional model-selector examples (11). These are static design counts, not 271 tested screens. No external design files or operational procedures are included in this preview.

## The beginner experience

One visible question or choice at a time. Clear entry, local-only status, plain-language result, unavailable/error/help/back/retry, and explicit finish. No consequential preselection. Text status must not rely on color; controls should have understandable labels, keyboard/focus and assistive-technology behavior, readable layout at enlarged text and a generous touch target. Back should preserve the documented local context when appropriate. Current practice items use fixed invented data, not real records; disclose that protection and retention are unqualified. Proposed visual states are not proof that these behaviors work natively.

| Area | Current design target and boundaries |
|---|---|
| Wi-Fi learning | Five ordinary fictional symptoms, one question per example, unknown remains unknown, possible causes are not diagnoses. Device compatibility, bands and logical separation are concepts only. No actual network, device data or configuration. |
| Device practice | Invented session-only list and local practice checklist. A practice approval is not device trust, pairing, connectivity or permission. Local removal is not remote revocation. |
| Recovery practice | Fictional contents manifest; saved/copy-checked/restored must remain distinct. A sample checksum match is not publisher identity, licensing, currentness or recovery assurance. Real images, export and restoration unavailable. |
| Veilweir privacy practice | Working name pending comprehensive clearance. Invented model/sample choices, None is possible, no auto-inspection, no fallback or send. Text may remain in the session until discarded; no secure-erasure, log or cache guarantee. Advisory examples not safety verdicts. External-provider scenarios are unavailable. |
| Remaining conceptual lessons | Read-only explanations, imagined examples, no real topology, authorization, governance or service operations. No model, network or operational capabilities are enabled. |

Preserve truthful catalog labels: locked means unavailable pending independent qualification and any expressly permitted approval; proposed private cloud backup does not establish confidentiality, recovery or service compatibility; proposed document translation does not establish supported formats, rights, languages or quality. No feature grants binding voting, financial execution, trust or release authority.

## Independent review request

Review the exact source, current limits, copy consistency, beginner navigation and maintainability. Distinguish issues found statically from unknown runtime behavior. Identify specific file and control, explain the defect and suggest a minimal civilian-safe correction. Do not execute anything, infer live functionality or reproduce excluded operational instructions. A genuine source-level review is useful even if native evidence is still missing.
````

## device-practice/CivilianDevicePracticeView.swift

SHA-256: `ac3705db9f09cd218d2b391093f70aa19285bb8f9c97556167dd2e465aafdc1c`

````swift
import SwiftUI

/// A fictional, session-only device planning lesson. It does not inspect this Mac
/// or any external device and cannot connect, pair, trust, or grant permissions.
struct CivilianDevicePracticeView: View {
    private enum Category: String, CaseIterable, Identifiable {
        case computer = "Computer"
        case tablet = "Tablet"
        case phone = "Phone"
        case other = "Other learning device"

        var id: String { rawValue }

        var sampleRole: String {
            switch self {
            case .computer: return "Learning workstation"
            case .tablet: return "Reading and notes"
            case .phone: return "Pocket reference"
            case .other: return "Practice inventory"
            }
        }
    }

    private enum PracticeState {
        case pending
        case approved
        case paused

        var title: String {
            switch self {
            case .pending: return "Pending practice review"
            case .approved: return "Practice approval recorded"
            case .paused: return "Practice paused"
            }
        }

        var explanation: String {
            switch self {
            case .pending: return "The invented entry has not completed the practice checklist."
            case .approved: return "You completed this fictional checklist. No real device is approved."
            case .paused: return "This fictional entry is paused. No real device state has changed."
            }
        }
    }

    private struct PracticeCard: Identifiable {
        let id: Int
        let category: Category
        let label: String
        let role: String
        var state: PracticeState = .pending
    }

    @State private var category: Category? = nil
    @State private var cards: [PracticeCard] = []
    @State private var nextNumber = 1
    @State private var selectedID: Int?
    @State private var lastMessage = "Choose a fictional device category to start."
    @State private var confirmRemoval = false
    @State private var removalID: Int?

    private let maximumCards = 6
    private var selection: PracticeCard? {
        cards.first { $0.id == selectedID }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("Practice: Add my device")
                .font(.title2.bold())
                .accessibilityAddTraits(.isHeader)
                .accessibilityIdentifier("civilian-device-practice.title")
            Text("Use invented examples only. Nothing here discovers, connects to, pairs, trusts, or changes permissions on a real device. This session is not saved.")
                .font(.body)

            GroupBox("1. Choose an invented device") {
                VStack(alignment: .leading, spacing: 10) {
                    Picker("Device category", selection: $category) {
                        Text("Choose a category").tag(nil as Category?)
                        ForEach(Category.allCases) { item in
                            Text(item.rawValue).tag(Optional(item))
                        }
                    }
                    .accessibilityIdentifier("civilian-device-practice.category")
                    Button("Add fictional card") { addCard() }
                        .disabled(category == nil || cards.count >= maximumCards)
                        .accessibilityIdentifier("civilian-device-practice.add")
                    if cards.count >= maximumCards {
                        Text("Six sample cards are enough for this lesson. Remove one to add another.")
                            .font(.body)
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }

            GroupBox("2. Review an invented card") {
                VStack(alignment: .leading, spacing: 8) {
                    if cards.isEmpty {
                        Text("No fictional cards yet.")
                    } else {
                        ForEach(cards) { card in
                            Button {
                                selectedID = card.id
                                lastMessage = "Showing \(card.label)."
                            } label: {
                                VStack(alignment: .leading, spacing: 3) {
                                    Text(card.label).font(.headline)
                                    Text("\(card.category.rawValue) · \(card.state.title)")
                                        .font(.body)
                                    if selectedID == card.id {
                                        Text("Selected").font(.body.bold())
                                    }
                                }
                                .frame(maxWidth: .infinity, alignment: .leading)
                            }
                            .buttonStyle(.bordered)
                            .accessibilityIdentifier("civilian-device-practice.card.\(card.id)")
                        }
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }

            if let card = selection {
                GroupBox("3. Practice checklist: \(card.label)") {
                    VStack(alignment: .leading, spacing: 10) {
                        Text("Suggested role: \(card.role)")
                        Text("Compatibility: not checked")
                        Text("Pairing: unpaired")
                        Text(card.state.title).font(.headline)
                            .accessibilityIdentifier("civilian-device-practice.state")
                        Text(card.state.explanation)
                        Text("In a real inventory, you would verify ownership or permission, compatibility and support from documented evidence before taking any action. Here you only record that you read these steps.")
                        if card.state == .pending {
                            Button("Record practice approval") { changeState(to: .approved) }
                                .accessibilityIdentifier("civilian-device-practice.approve")
                        }
                        if card.state != .paused {
                            Button("Pause fictional card") { changeState(to: .paused) }
                                .accessibilityIdentifier("civilian-device-practice.pause")
                        } else {
                            Button("Resume practice review") { changeState(to: .pending) }
                                .accessibilityIdentifier("civilian-device-practice.resume")
                        }
                        Button("Remove fictional card", role: .destructive) {
                            removalID = card.id
                            confirmRemoval = true
                        }
                        .accessibilityIdentifier("civilian-device-practice.remove")
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                }
            }

            Text(lastMessage)
                .font(.body)
                .accessibilityIdentifier("civilian-device-practice.feedback")
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding()
        .confirmationDialog("Remove this fictional card?", isPresented: $confirmRemoval, titleVisibility: .visible) {
            Button("Remove sample", role: .destructive) { removeConfirmedCard() }
            Button("Keep sample", role: .cancel) { removalID = nil }
        } message: {
            Text("This removes only the selected invented card from this lesson.")
        }
    }

    private func addCard() {
        guard let category, cards.count < maximumCards else { return }
        let id = nextNumber
        nextNumber += 1
        let card = PracticeCard(id: id, category: category,
                                label: "Sample device \(id)", role: category.sampleRole)
        cards.append(card)
        selectedID = id
        lastMessage = "Added \(card.label). It is fictional and unpaired."
    }

    private func changeState(to state: PracticeState) {
        guard let id = selectedID,
              let index = cards.firstIndex(where: { $0.id == id }) else { return }
        let previous = cards[index].state
        switch (previous, state) {
        case (.pending, .approved), (.pending, .paused), (.approved, .paused), (.paused, .pending):
            cards[index].state = state
            lastMessage = state.explanation
        default:
            return
        }
    }

    private func removeConfirmedCard() {
        defer { removalID = nil }
        guard let id = removalID,
              let index = cards.firstIndex(where: { $0.id == id }) else { return }
        let label = cards[index].label
        cards.remove(at: index)
        if selectedID == id { selectedID = nil }
        lastMessage = "Removed \(label) from this invented list only."
    }
}
````

## device-practice/STATIC-RESULT.txt

SHA-256: `d9dea5acaeed4e9fc5f2fa55e042862b6f10dbefef2b598dd160336d64ab9ad2`

````text
test_accessibility_control_identifiers (__main__.SourceContract.test_accessibility_control_identifiers) ... ok
test_bounded_local_state (__main__.SourceContract.test_bounded_local_state) ... ok
test_confirmation_target_is_stable (__main__.SourceContract.test_confirmation_target_is_stable) ... ok
test_fictional_identity (__main__.SourceContract.test_fictional_identity) ... ok
test_no_category_default_and_guard (__main__.SourceContract.test_no_category_default_and_guard) ... ok
test_no_external_or_persistence_surface (__main__.SourceContract.test_no_external_or_persistence_surface) ... ok
test_non_claiming_copy (__main__.SourceContract.test_non_claiming_copy) ... ok
test_only_swiftui (__main__.SourceContract.test_only_swiftui) ... ok
test_remove_local_only (__main__.SourceContract.test_remove_local_only) ... ok
test_state_transitions_explicit (__main__.SourceContract.test_state_transitions_explicit) ... ok
test_zero_argument_view (__main__.SourceContract.test_zero_argument_view) ... ok

----------------------------------------------------------------------
Ran 11 tests in 0.001s

OK
````

## device-practice/check_source.py

SHA-256: `9cf20a8862f55a6e036b2a5c9ba1bec863a52a72a7e14a08b783466a14c69023`

````python
"""Portable static contract and scope checks; not native SwiftUI or product QA."""
from pathlib import Path
import unittest, re
S = Path(__file__).with_name("CivilianDevicePracticeView.swift").read_text()
class SourceContract(unittest.TestCase):
    def test_zero_argument_view(self):
        self.assertIn("struct CivilianDevicePracticeView: View", S)
        self.assertNotRegex(S, r"\binit\s*\(")
    def test_only_swiftui(self):
        self.assertEqual(re.findall(r"^import ([^\n]+)",S,re.M),["SwiftUI"])
    def test_fictional_identity(self):
        self.assertIn('label: "Sample device \\(id)"', S)
        self.assertNotIn("TextField(",S)
    def test_bounded_local_state(self):
        self.assertIn("private let maximumCards = 6",S)
        self.assertIn("guard let category, cards.count < maximumCards",S)
        self.assertIn("@State private var cards",S)
    def test_no_category_default_and_guard(self):
        self.assertIn("@State private var category: Category? = nil",S)
        self.assertIn('Text("Choose a category").tag(nil as Category?)',S)
        self.assertIn(".tag(Optional(item))",S)
        self.assertIn(".disabled(category == nil || cards.count >= maximumCards)",S)
        self.assertIn("guard let category, cards.count < maximumCards",S)
    def test_confirmation_target_is_stable(self):
        self.assertIn("removalID = card.id",S)
        self.assertIn("guard let id = removalID,",S)
        self.assertIn("defer { removalID = nil }",S)
        self.assertIn("if selectedID == id { selectedID = nil }",S)
    def test_non_claiming_copy(self):
        for phrase in ("Fictional card","Practice approval recorded","Compatibility: not checked","Pairing: unpaired","No real device is approved.","This session is not saved."):
            self.assertIn(phrase.lower(),S.lower())
        self.assertNotRegex(S,r'Text\("(?:Connected|Trusted|Permissions granted)"')
    def test_state_transitions_explicit(self):
        for phrase in ("(.pending, .approved)","(.pending, .paused)","(.approved, .paused)","(.paused, .pending)"):
            self.assertIn(phrase,S)
    def test_remove_local_only(self):
        self.assertIn("confirmationDialog",S)
        self.assertIn("cards.remove(at: index)",S)
        self.assertIn("selectedID = nil",S)
        self.assertIn('from this invented list only.',S)
    def test_no_external_or_persistence_surface(self):
        for token in ("URLSession","Network.framework","CoreBluetooth","NWConnection","Process(","FileManager","UserDefaults","@AppStorage","@SceneStorage","NSWorkspace","Keychain","Security.framework","openURL","WebKit"):
            self.assertNotIn(token,S)
    def test_accessibility_control_identifiers(self):
        for control in ("title","category","add","state","approve","pause","resume","remove","feedback"):
            self.assertIn('civilian-device-practice.'+control,S)
if __name__ == "__main__": unittest.main(verbosity=2)
````

## recovery-practice/CivilianRecoveryPracticeView.swift

SHA-256: `c1ff95ea5cb982f751f4fe2740f886a2b9f42eb2e7195423c17a7e719a63c4b1`

````swift
import SwiftUI
import Foundation

/// A fictional lesson. It does not read, write, copy or restore a file.
struct CivilianRecoveryPracticeView: View {
    private enum Platform: String, CaseIterable, Identifiable {
        case mac = "macOS (Apple silicon)"
        case windows = "Windows (x64)"
        case linuxArm = "Linux (ARM64)"
        case linuxX64 = "Linux (x64)"
        var id: Self { self }
    }

    private enum Component: String, CaseIterable, Identifiable {
        case welcome = "Welcome card"
        case notes = "Practice notes"
        var id: Self { self }

        var exampleSize: Int {
            switch self {
            case .welcome: return 54
            case .notes: return 70
            }
        }
    }

    private enum Stage {
        case choose, preview, example
    }

    @State private var platform: Platform? = nil
    @State private var selected: Set<Component> = []
    @State private var stage: Stage = .choose

    private var ready: Bool { platform != nil && !selected.isEmpty }

    private var chosen: [Component] {
        Component.allCases.filter { selected.contains($0) }
    }

    private func choose(_ component: Component, enabled: Bool) {
        if enabled {
            selected.insert(component)
        } else {
            selected.remove(component)
        }
        stage = .choose
    }

    private func reset() {
        platform = nil
        selected = []
        stage = .choose
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                Text("Recovery kit practice")
                    .font(.title2.weight(.semibold))
                    .accessibilityAddTraits(.isHeader)

                Text("Learn how a small recovery kit is described and checked before saving anything. This is an invented example, not a recovery image.")
                    .fixedSize(horizontal: false, vertical: true)

                Text("Practice only · unavailable")
                    .font(.headline)
                Text("No real files, devices, copies, encryption, installation, boot or restoration. Nothing is saved from this exercise.")
                    .fixedSize(horizontal: false, vertical: true)

                GroupBox("1. Choose a platform") {
                    Picker("Example platform", selection: $platform) {
                        Text("None selected").tag(Optional<Platform>.none)
                        ForEach(Platform.allCases) { option in
                            Text(option.rawValue).tag(Optional(option))
                        }
                    }
                    .onChange(of: platform) { _ in stage = .choose }
                    .accessibilityHint("This changes only the imagined kit.")
                }

                GroupBox("2. Choose fictional contents") {
                    VStack(alignment: .leading, spacing: 8) {
                        ForEach(Component.allCases) { component in
                            Toggle(component.rawValue, isOn: Binding(
                                get: { selected.contains(component) },
                                set: { choose(component, enabled: $0) }
                            ))
                            .accessibilityHint("Adds only an invented example to the preview.")
                        }
                        if selected.isEmpty {
                            Text("No example contents selected.")
                                .foregroundStyle(.secondary)
                        }
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                }

                Button {
                    if ready { stage = .preview }
                } label: {
                    Text("Review sample manifest")
                        .frame(minHeight: 44)
                }
                .buttonStyle(.borderedProminent)
                .disabled(!ready)
                .accessibilityHint("Shows the planned contents without creating a file.")

                if !ready {
                    Text("Choose a platform and at least one fictional item to continue.")
                        .foregroundStyle(.secondary)
                }

                if stage != .choose, let platform {
                    manifestSection(platform)
                }

                if stage == .example {
                    exampleSection
                }

                Button {
                    reset()
                } label: {
                    Text("Start over")
                        .frame(minHeight: 44)
                }
                .accessibilityHint("Clears only the in-memory practice selections.")

                DisclosureGroup("What a real recovery kit would need") {
                    VStack(alignment: .leading, spacing: 8) {
                        Text("An authorized source, exact versions and hashes, admitted rights, destination confirmation, a verified copy, and a separate restoration test.")
                        Text("The real recovery image, installation and restore workflows are not qualified. This screen gives no proof of recovery or protection.")
                    }
                    .fixedSize(horizontal: false, vertical: true)
                    .padding(.top, 6)
                }
            }
            .frame(maxWidth: 720, alignment: .leading)
            .padding()
            .frame(maxWidth: .infinity, alignment: .center)
        }
    }

    private func manifestSection(_ platform: Platform) -> some View {
        GroupBox("3. Fictional manifest preview") {
            VStack(alignment: .leading, spacing: 10) {
                Text("Platform: \(platform.rawValue)")
                Text("Version: 1.0 (example)")
                Text("Rights: invented fixture only")
                Text("Qualification: synthetic example only")
                ForEach(chosen) { component in
                    Text("\(component.rawValue) — \(component.exampleSize) example bytes")
                }
                Text("Hash: not calculated in this screen")
                Text("Destination: none (no file will be made)")
                Text("Restore: NOT_RUN")
                    .fontWeight(.semibold)
                Button {
                    if ready && stage == .preview { stage = .example }
                } label: {
                    Text("Show copy-check example")
                        .frame(minHeight: 44)
                }
                .disabled(stage != .preview)
                .accessibilityHint("Shows an explanation only, not a real copy or verification.")
            }
            .fixedSize(horizontal: false, vertical: true)
            .frame(maxWidth: .infinity, alignment: .leading)
        }
    }

    private var exampleSection: some View {
        GroupBox("4. Illustrative copy check") {
            VStack(alignment: .leading, spacing: 8) {
                Text("Example only · NOT_RUN")
                    .font(.headline)
                Text("A genuine check would compare the entire copied kit to the approved original. A mismatch, missing item or existing destination should stop the export.")
                Text("Nothing was copied or checked here. No file, image, backup or restoration was created.")
                    .fixedSize(horizontal: false, vertical: true)
                Button {
                    stage = .preview
                } label: {
                    Text("Back to manifest")
                        .frame(minHeight: 44)
                }
            }
            .fixedSize(horizontal: false, vertical: true)
            .frame(maxWidth: .infinity, alignment: .leading)
        }
    }
}
````

## recovery-practice/TEST-RESULT.txt

SHA-256: `8b1825bb50191c3b688920552460571f878a2cbf77f60e49b408b6791e6a56a8`

````text
test_beginner_accessibility_structure (test_static.StaticContract.test_beginner_accessibility_structure) ... ok
test_bounded_platforms (test_static.StaticContract.test_bounded_platforms) ... ok
test_clarity (test_static.StaticContract.test_clarity) ... ok
test_example_not_real (test_static.StaticContract.test_example_not_real) ... ok
test_explicit_empty_default (test_static.StaticContract.test_explicit_empty_default) ... ok
test_guard_preview (test_static.StaticContract.test_guard_preview) ... ok
test_imports (test_static.StaticContract.test_imports) ... ok
test_manifest_limits (test_static.StaticContract.test_manifest_limits) ... ok
test_no_file_or_system_execution (test_static.StaticContract.test_no_file_or_system_execution) ... ok
test_no_script_or_embedded_web (test_static.StaticContract.test_no_script_or_embedded_web) ... ok
test_only_two_content_examples (test_static.StaticContract.test_only_two_content_examples) ... ok
test_reset_only_memory (test_static.StaticContract.test_reset_only_memory) ... ok
test_stale_preview_cleared (test_static.StaticContract.test_stale_preview_cleared) ... ok
test_standalone_view (test_static.StaticContract.test_standalone_view) ... ok

----------------------------------------------------------------------
Ran 14 tests in 0.003s

OK
````

## recovery-practice/test_static.py

SHA-256: `f7138a0d887f4760bb63f33cb338524f29dbc4723f43b88b7aab39c059a99a91`

````python
"""Static source contract only; does not execute Swift or GUI."""
from pathlib import Path
import unittest

S = Path(__file__).with_name("CivilianRecoveryPracticeView.swift").read_text()

class StaticContract(unittest.TestCase):
    def test_standalone_view(self): self.assertIn("struct CivilianRecoveryPracticeView: View", S)
    def test_imports(self): self.assertEqual([s for s in S.splitlines() if s.startswith("import ")], ["import SwiftUI","import Foundation"])
    def test_no_file_or_system_execution(self):
        for token in ["FileManager", "NSOpenPanel", "NSSavePanel", "URLSession", "Process(", "NSTask", "NSWorkspace", "NSPasteboard", "UserDefaults", "Data(", ".write(", ".read(", "Keychain", "Security.framework", "IOKit", "Virtualization"]:
            with self.subTest(token=token): self.assertNotIn(token,S)
    def test_no_script_or_embedded_web(self): self.assertNotIn("WebKit",S); self.assertNotIn("JavaScript",S)
    def test_explicit_empty_default(self):
        self.assertIn("platform: Platform? = nil",S); self.assertIn("selected: Set<Component> = []",S)
        self.assertIn('Text("None selected")',S)
    def test_guard_preview(self):
        self.assertIn("platform != nil && !selected.isEmpty",S); self.assertIn(".disabled(!ready)",S)
        self.assertIn("if ready { stage = .preview }",S)
    def test_stale_preview_cleared(self):
        self.assertIn(".onChange(of: platform) { _ in stage = .choose }",S)
        self.assertIn("selected.remove(component)",S); self.assertIn("stage = .choose",S)
    def test_reset_only_memory(self):
        self.assertIn("platform = nil",S); self.assertIn("selected = []",S)
        self.assertIn("Clears only the in-memory practice selections.",S)
    def test_manifest_limits(self):
        for label in ["Fictional manifest preview","Rights: invented fixture only","Qualification: synthetic example only","Hash: not calculated in this screen","Destination: none (no file will be made)","Restore: NOT_RUN"]:
            self.assertIn(label,S)
    def test_example_not_real(self):
        self.assertIn("Example only · NOT_RUN",S); self.assertIn("Nothing was copied or checked here.",S)
        self.assertIn("if ready && stage == .preview { stage = .example }",S)
    def test_clarity(self):
        self.assertIn("Practice only · unavailable",S); self.assertIn("not a recovery image",S)
        self.assertIn("Nothing is saved from this exercise.",S)
    def test_beginner_accessibility_structure(self):
        self.assertIn(".accessibilityAddTraits(.isHeader)",S); self.assertGreaterEqual(S.count(".accessibilityHint("),4)
        self.assertGreaterEqual(S.count(".frame(minHeight: 44)"),4)
        self.assertIn("ScrollView",S)
    def test_bounded_platforms(self):
        self.assertIn('case mac = "macOS (Apple silicon)"',S); self.assertIn('case windows = "Windows (x64)"',S)
        self.assertIn('case linuxArm = "Linux (ARM64)"',S); self.assertIn('case linuxX64 = "Linux (x64)"',S)
    def test_only_two_content_examples(self):
        self.assertIn('case welcome = "Welcome card"',S); self.assertIn('case notes = "Practice notes"',S)

if __name__ == "__main__": unittest.main()
````

## veilweir-practice/CivilianPrivacyLearningView.swift

SHA-256: `917c74f5a5f11f7b0f5e76851a6bf4220704b1acee08808aacd30b48bc65752c`

````swift
import SwiftUI
import Foundation

enum PrivacyPracticeModel: String, CaseIterable, Identifiable {
    case none = "None"
    case birch = "Birch Compact (invented)"
    case cedar = "Cedar Local (invented)"
    var id: String { rawValue }
    var isExample: Bool { self != .none }
}

enum PrivacyPracticeText: String, CaseIterable, Identifiable {
    case note = "Sample note: Please summarize a fictional garden plan."
    case question = "Sample question: Explain how a fictional library catalog works."
    var id: String { rawValue }
}

struct PrivacyPracticeState: Equatable {
    enum Result: Equatable { case notChecked, fictionalExample }
    private(set) var model: PrivacyPracticeModel?
    private(set) var sample: PrivacyPracticeText?
    private(set) var result: Result = .notChecked

    mutating func chooseModel(_ next: PrivacyPracticeModel) {
        model = next
        result = .notChecked
    }
    mutating func chooseSample(_ next: PrivacyPracticeText) {
        sample = next
        result = .notChecked
    }
    @discardableResult mutating func showFictionalExample() -> Bool {
        guard let model, model.isExample, sample != nil else { return false }
        result = .fictionalExample
        return true
    }
    mutating func discard() {
        sample = nil
        result = .notChecked
    }
    mutating func reset() {
        model = nil
        discard()
    }
}

struct CivilianPrivacyLearningView: View {
    @State private var practice = PrivacyPracticeState()

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                Text("Veilweir — privacy practice")
                    .font(.title2).bold()
                Text("Working name; clearance pending. Fictional demonstration only. No model is discovered, installed or run. No online send, tool access, or real-data use. Not qualified.")
                    .accessibilityIdentifier("privacy.practice.warning")
                Text("Use only the fixed invented samples. This practice does not promise encryption, secure deletion, or protection of operating-system logs or caches.")
                GroupBox("1. Choose an invented model") {
                    VStack(alignment: .leading, spacing: 8) {
                        Text(practice.model.map { "Selected: \($0.rawValue)" } ?? "No model selected.")
                            .accessibilityIdentifier("privacy.practice.selection")
                        ForEach(PrivacyPracticeModel.allCases) { model in
                            Button(model.rawValue) { practice.chooseModel(model) }
                                .accessibilityIdentifier("privacy.practice.model.\(model == .none ? "none" : model == .birch ? "birch" : "cedar")")
                        }
                        Text("Example names and compatibility are fictional. No recommendation, performance measurement, license check or fallback is implied.")
                        Text("A matching digest is only a match to the stated reference, not proof of publisher authenticity, licensing, or currentness.")
                    }.frame(maxWidth: .infinity, alignment: .leading)
                }
                GroupBox("2. Choose a fixed sample") {
                    VStack(alignment: .leading, spacing: 8) {
                        ForEach(PrivacyPracticeText.allCases) { sample in
                            Button(sample.rawValue) { practice.chooseSample(sample) }
                        }
                        Text(practice.sample?.rawValue ?? "No sample chosen.")
                            .accessibilityIdentifier("privacy.practice.sample")
                        Button("Show fictional inspection example") {
                            practice.showFictionalExample()
                        }
                        .disabled(practice.model?.isExample != true || practice.sample == nil)
                        .accessibilityIdentifier("privacy.practice.example")
                        if practice.result == .fictionalExample {
                            Text("Invented advisory example: consider whether the text needs private details. No model was run; this is not a safety verdict.")
                                .accessibilityIdentifier("privacy.practice.result")
                        } else {
                            Text("Not checked. No model inspection.")
                                .accessibilityIdentifier("privacy.practice.result")
                        }
                        Text("Selected sample remains in this view until discarded. No automatic send. The fixed sample is not a real prompt or private information.")
                    }.frame(maxWidth: .infinity, alignment: .leading)
                }
                GroupBox("3. Finish locally") {
                    VStack(alignment: .leading, spacing: 8) {
                        Button("Discard selected sample") { practice.discard() }
                            .disabled(practice.sample == nil)
                            .accessibilityIdentifier("privacy.practice.discard")
                        Button("Reset practice") { practice.reset() }
                        Text("Discard clears the selection in this view; it is not a secure-erasure or retention guarantee.")
                    }.frame(maxWidth: .infinity, alignment: .leading)
                }
                GroupBox("4. Future online review — unavailable") {
                    VStack(alignment: .leading, spacing: 8) {
                        Text("Local Only. A future separately qualified workflow would need an explicit recipient, exact outgoing text, actual current terms and a newly confirmed one-text choice. Cancellation and delivery uncertainty would need clear reporting. Invented terms or costs are never evidence of consent.")
                        Button("Send online — unavailable") {}.disabled(true)
                            .accessibilityIdentifier("privacy.practice.send.unavailable")
                    }.frame(maxWidth: .infinity, alignment: .leading)
                }
            }.padding().frame(maxWidth: .infinity, alignment: .leading)
        }
    }
}
````

## veilweir-practice/STATE-TESTS.swift

SHA-256: `28ff5419e1ca14461f5383d8a3b9b3bec25e2aead88abd966cabf5e227324a82`

````swift
// Native XCTest specification for a target that includes CivilianPrivacyLearningView.swift.
// Not run here: no Swift compiler or SwiftUI on this computer.
import XCTest

final class PrivacyPracticeStateTests: XCTestCase {
    func testInitialStateHasNoSelection() {
        let state = PrivacyPracticeState()
        XCTAssertNil(state.model); XCTAssertNil(state.sample)
        XCTAssertEqual(state.result, .notChecked)
    }
    func testNoneCannotInspect() {
        var state = PrivacyPracticeState()
        state.chooseModel(.none); state.chooseSample(.note)
        XCTAssertFalse(state.showFictionalExample())
        XCTAssertEqual(state.result, .notChecked)
    }
    func testRequiresBothSelections() {
        var state = PrivacyPracticeState()
        state.chooseModel(.birch)
        XCTAssertFalse(state.showFictionalExample())
        state.reset(); state.chooseSample(.question)
        XCTAssertFalse(state.showFictionalExample())
    }
    func testExampleIsInvalidatedByModelChange() {
        var state = PrivacyPracticeState()
        state.chooseModel(.birch); state.chooseSample(.note)
        XCTAssertTrue(state.showFictionalExample())
        XCTAssertEqual(state.result, .fictionalExample)
        state.chooseModel(.cedar)
        XCTAssertEqual(state.result, .notChecked)
    }
    func testExampleIsInvalidatedBySampleChange() {
        var state = PrivacyPracticeState()
        state.chooseModel(.birch); state.chooseSample(.note)
        XCTAssertTrue(state.showFictionalExample())
        state.chooseSample(.question)
        XCTAssertEqual(state.result, .notChecked)
    }
    func testDiscardAndReset() {
        var state = PrivacyPracticeState()
        state.chooseModel(.cedar); state.chooseSample(.question)
        XCTAssertTrue(state.showFictionalExample())
        state.discard()
        XCTAssertNil(state.sample); XCTAssertEqual(state.result, .notChecked)
        XCTAssertEqual(state.model, .cedar)
        state.reset(); XCTAssertNil(state.model)
    }
}
````

## wifi-learning/CivilianWiFiLearning.swift

SHA-256: `e4e56ec636d22b533f7be58624d1a6fb604358ddb73cb93b3cb32e57977b2c9d`

````swift
import SwiftUI

/// Read-only fictional learning. Nothing here looks at, tests or changes actual networks.
struct CivilianWiFiLearningView: View {
    @State private var state = CivilianWiFiLearningState()

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                Text("Wi-Fi troubleshooting").font(.title).accessibilityAddTraits(.isHeader)
                Text("Learning preview · Not qualified").font(.headline)
                Text("Invented examples only. No real device or network is checked or changed. This app does not encrypt practice data.")
                    .accessibilityIdentifier("wifi.practice.notice")
                Group {
                    switch state.screen {
                    case .start: startPage
                    case .question: questionPage
                    case .result: resultPage
                    case .concepts: conceptsPage
                    case .help: helpPage
                    }
                }
                if state.screen != .start {
                    action("Back", id: "wifi.back") { state.back() }
                }
                if state.screen != .help {
                    action("Help", id: "wifi.help") { state.help() }
                }
            }
            .frame(maxWidth: 650, alignment: .leading)
            .padding()
        }
        .accessibilityIdentifier("wifi.learning")
    }

    private var startPage: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("What isn't working?").font(.title2).accessibilityAddTraits(.isHeader)
            Text("Choose one invented example. Nothing has been selected for you.")
            ForEach(CivilianWiFiTopic.allCases) { topic in
                action(topic.title, id: "wifi.topic.\(topic.id)") { state.choose(topic) }
            }
            action("Understand Wi-Fi, bands and separation", id: "wifi.concepts") { state.concepts() }
        }
    }
    private var questionPage: some View {
        VStack(alignment: .leading, spacing: 10) {
            if let topic = state.topic {
                Text("One question").font(.title2).accessibilityAddTraits(.isHeader)
                Text(topic.sample)
                Text(topic.prompt).font(.headline).accessibilityIdentifier("wifi.question")
                ForEach(CivilianWiFiAnswer.allCases) { answer in
                    action(answer.title, id: "wifi.answer.\(answer.id)") { state.respond(answer) }
                }
            } else {
                Text("No question selected. Use Back to choose an example.")
            }
        }
    }
    private var resultPage: some View {
        VStack(alignment: .leading, spacing: 10) {
            if let topic = state.topic, let answer = state.answer {
                Text("Possible cause, not a diagnosis").font(.title2).accessibilityAddTraits(.isHeader)
                Text(answer.observation).accessibilityIdentifier("wifi.observation")
                Text(topic.idea).accessibilityIdentifier("wifi.hypothesis")
                Text("For a real problem, use the responsible owner's ordinary support process. Share only necessary, non-sensitive observations. Do not change network protection to make a device work.")
                action("Try the question again", id: "wifi.retry") { state.retry() }
                action("Finish this example", id: "wifi.finish") { state.finish() }
            } else {
                Text("No result is available. Return to the example.")
            }
        }
    }
    private var conceptsPage: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Wi-Fi and network separation").font(.title2).accessibilityAddTraits(.isHeader)
            Text("2.4 GHz often has useful reach and older-device compatibility; 5 GHz and supported 6 GHz may offer more capacity. Hardware, software, radio conditions and local rules matter.")
            Text("Wi-Fi network name (SSID) → logical segment (VLAN) → gateway and access policy").font(.headline)
            Text("A network name is not proof of permission. A separate VLAN is not encryption, authentication or enforcement. Guest and smart-device separation may be intentional. Wi-Fi security and permission remain separate questions.")
            Text("Association, authentication, address assignment (DHCP), gateway, DNS and application access may fail separately. This is a learning sequence, not a test of any network.")
            Text("WPA2 and WPA3 compatibility depends on the particular device. Do not disable authentication or weaken the main network for an older device.")
        }
    }
    private var helpPage: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text("Help with this lesson").font(.title2).accessibilityAddTraits(.isHeader)
            Text("Choose a fictional symptom, answer one question and read the possible explanation. I can't tell remains unknown. Try again clears the fictional answer; Finish clears the example. Back from Help returns to your previous lesson state.")
            Text("Only use the legitimate network owner's support channels. Stop on an unexpected portal, certificate warning or credential request. Keep isolation and existing protection intact. Do not share network identifiers, passwords, setup codes or private logs.")
            Text("There is no live connection test, diagnosis, automated action, saving or external sending in this view.")
        }
    }
    private func action(_ title: String, id: String, perform: @escaping () -> Void) -> some View {
        Button(action: perform) {
            Text(title).frame(maxWidth: .infinity, minHeight: 44, alignment: .leading)
                .contentShape(Rectangle())
        }
        .buttonStyle(.bordered)
        .accessibilityIdentifier(id)
    }
}
````

## wifi-learning/CivilianWiFiLearningModel.swift

SHA-256: `e56d4e41f029726b862206d6439dd8660a34e1ceb51e515ab1bb87b6d91e2a4b`

````swift
import Foundation

// This model has no adapters, services or persistence. All observations are invented.
enum CivilianWiFiTopic: String, CaseIterable, Identifiable {
    case join, smartDevice, internet, performance, localDevice
    var id: String { rawValue }
    var title: String {
        switch self {
        case .join: return "The device cannot join"
        case .smartDevice: return "A smart device cannot finish setup"
        case .internet: return "Wi-Fi is connected but an app cannot get online"
        case .performance: return "The connection is slow or intermittent"
        case .localDevice: return "An app cannot find a local device"
        }
    }
    var prompt: String {
        switch self {
        case .join: return "In this invented example, does the device manual confirm that the intended network type is supported?"
        case .smartDevice: return "In this invented example, does the lamp manual say it supports only 2.4 GHz?"
        case .internet: return "In this invented example, does another already-connected authorized device have the same symptom?"
        case .performance: return "In this invented example, is the slow connection worse in one room or while moving?"
        case .localDevice: return "In this invented example, is ordinary local-device communication meant to be permitted?"
        }
    }
    var idea: String {
        switch self {
        case .join: return "Frequency, security compatibility, association or authentication could matter. The symptom alone does not establish the cause. Keep protection intact."
        case .smartDevice: return "A 2.4 GHz-only device may need suitable supported frequency and authentication. A phone using 5 or 6 GHz does not establish compatibility or a setup failure. Ask the responsible owner to consult the device documentation; do not weaken the main network."
        case .internet: return "A Wi-Fi link, address assignment (DHCP), gateway, DNS and internet/application access are separate stages. The symptom does not identify which stage is the cause. Authorized guest sign-in pages may also matter."
        case .performance: return "Range, obstacles, interference, crowded channels, band steering or roaming may contribute. A strong signal does not establish good performance; movement alone does not establish the cause."
        case .localDevice: return "The app's legitimate local permission, supported device behavior, and intended restricted access policy may matter. Internet access is not permission to reach another device. Keep isolation intact."
        }
    }
    var sample: String {
        switch self {
        case .join: return "An invented reader cannot join its intended learning network."
        case .smartDevice: return "An invented lamp cannot complete setup while its owner's invented phone works."
        case .internet: return "An invented tablet reports a Wi-Fi connection but an ordinary app does not work."
        case .performance: return "An invented portable computer works in one room but has interruptions in another."
        case .localDevice: return "An invented speaker is online but its legitimate setup app cannot find it."
        }
    }
}

enum CivilianWiFiAnswer: String, CaseIterable, Identifiable {
    case yes, no, unknown
    var id: String { rawValue }
    var title: String {
        switch self {
        case .yes: return "Yes"
        case .no: return "No"
        case .unknown: return "I can't tell"
        }
    }
    var observation: String {
        switch self {
        case .yes: return "Your fictional answer is Yes. This is an observation, not a diagnosis."
        case .no: return "Your fictional answer is No. This does not rule out other causes."
        case .unknown: return "Unknown stays unknown. Do not treat it as success or failure."
        }
    }
}

enum CivilianWiFiScreen: Equatable {
    case start, question, result, concepts, help
}

struct CivilianWiFiLearningState: Equatable {
    private(set) var screen: CivilianWiFiScreen = .start
    private(set) var topic: CivilianWiFiTopic? = nil
    private(set) var answer: CivilianWiFiAnswer? = nil
    private var helpReturn: CivilianWiFiScreen = .start

    mutating func choose(_ selected: CivilianWiFiTopic) {
        guard screen == .start else { return }
        topic = selected
        answer = nil
        screen = .question
    }
    mutating func respond(_ selected: CivilianWiFiAnswer) {
        guard screen == .question, topic != nil else { return }
        answer = selected
        screen = .result
    }
    mutating func retry() {
        guard screen == .result, topic != nil else { return }
        answer = nil
        screen = .question
    }
    mutating func concepts() {
        guard screen == .start else { return }
        screen = .concepts
    }
    mutating func help() {
        guard screen != .help else { return }
        helpReturn = screen
        screen = .help
    }
    mutating func back() {
        switch screen {
        case .help:
            screen = helpReturn
            helpReturn = .start
        case .result:
            retry()
        case .question, .concepts:
            self = CivilianWiFiLearningState()
        case .start:
            break
        }
    }
    mutating func finish() {
        guard screen == .result else { return }
        self = CivilianWiFiLearningState()
    }
}
````

## wifi-learning/ModelChecks.swift

SHA-256: `1ac4f5e140888e6bc46d99fcb8f091503b6a7e4b11205076f73197b77f8371b2`

````swift
import Foundation

@main struct ModelChecks {
    static func main() {
        var count = 0
        func check(_ value: @autoclosure () -> Bool, _ name: String) {
            precondition(value(), name)
            count += 1
            print("PASS \(name)")
        }
        for topic in CivilianWiFiTopic.allCases {
            for answer in CivilianWiFiAnswer.allCases {
                var state = CivilianWiFiLearningState()
                let label = "\(topic.id)/\(answer.id)"
                check(state.screen == .start && state.topic == nil && state.answer == nil, "empty \(label)")
                state.respond(answer)
                check(state.screen == .start, "answer outside question ignored \(label)")
                state.choose(topic)
                check(state.screen == .question && state.topic == topic && state.answer == nil, "question \(label)")
                state.help()
                state.help()
                state.respond(answer)
                state.back()
                check(state.screen == .question && state.answer == nil && state.topic == topic, "help returns question \(label)")
                state.respond(answer)
                check(state.screen == .result && state.answer == answer && state.topic == topic, "result \(label)")
                state.choose(.join)
                state.respond(.unknown)
                check(state.answer == answer && state.topic == topic, "result remains exact \(label)")
                state.help()
                state.back()
                check(state.screen == .result && state.answer == answer, "help returns result \(label)")
                state.retry()
                check(state.screen == .question && state.answer == nil && state.topic == topic, "retry clears answer \(label)")
                state.respond(answer)
                state.back()
                check(state.screen == .question && state.answer == nil, "back clears answer \(label)")
                state.respond(answer)
                state.finish()
                check(state == CivilianWiFiLearningState(), "finish clears sample \(label)")
            }
        }
        var state = CivilianWiFiLearningState()
        state.concepts(); state.help(); state.back()
        check(state.screen == .concepts, "help returns concepts")
        state.back(); check(state == CivilianWiFiLearningState(), "concepts returns start")
        state.choose(.smartDevice); state.back()
        check(state == CivilianWiFiLearningState(), "question returns start")
        state.help(); state.back()
        check(state == CivilianWiFiLearningState(), "start help returns start")
        check(CivilianWiFiAnswer.unknown.observation.contains("Unknown stays unknown"), "explicit unknown")
        print("\(count) checks passed")
    }
}
````

## wifi-learning/STATIC-RESULT.txt

SHA-256: `b36e44ee70cd05f42958be8e6e184bc02e86642ffa8eadf0c2902a297a0e728b`

````text
test_accessibility_labels (__main__.StaticChecks.test_accessibility_labels) ... ok
test_default_not_selected (__main__.StaticChecks.test_default_not_selected) ... ok
test_guarded_transition (__main__.StaticChecks.test_guarded_transition) ... ok
test_help_state_preserved (__main__.StaticChecks.test_help_state_preserved) ... ok
test_import_scope (__main__.StaticChecks.test_import_scope) ... ok
test_learning_concepts (__main__.StaticChecks.test_learning_concepts) ... ok
test_native_harness_exercises_state (__main__.StaticChecks.test_native_harness_exercises_state) ... ok
test_no_data_entry (__main__.StaticChecks.test_no_data_entry) ... ok
test_no_io_adapters (__main__.StaticChecks.test_no_io_adapters) ... ok
test_report_no_sensitive_data (__main__.StaticChecks.test_report_no_sensitive_data) ... ok
test_retry_finish (__main__.StaticChecks.test_retry_finish) ... ok
test_screen_switch_exact (__main__.StaticChecks.test_screen_switch_exact) ... ok
test_three_answers (__main__.StaticChecks.test_three_answers) ... ok
test_topics (__main__.StaticChecks.test_topics) ... ok
test_warning_and_uncertainty (__main__.StaticChecks.test_warning_and_uncertainty) ... ok

----------------------------------------------------------------------
Ran 15 tests in 0.017s

OK
````

## wifi-learning/static_checks.py

SHA-256: `0ae9c9cacf13888966eba13461f41f6f306331e3b94bce4c01e9b458636742f8`

````python
"""Portable structural checks only; do not interpret them as Swift execution."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent
MODEL = (ROOT / 'CivilianWiFiLearningModel.swift').read_text()
VIEW = (ROOT / 'CivilianWiFiLearning.swift').read_text()
NATIVE = (ROOT / 'ModelChecks.swift').read_text()

class StaticChecks(unittest.TestCase):
    def test_import_scope(self):
        self.assertEqual(re.findall(r'^import (\w+)$', MODEL, re.M), ['Foundation'])
        self.assertEqual(re.findall(r'^import (\w+)$', VIEW, re.M), ['SwiftUI'])
    def test_no_io_adapters(self):
        for token in ('URLSession', 'URLRequest', 'FileManager', 'UserDefaults', 'NSWorkspace', 'Process(', 'NWConnection', 'Network.framework', 'CoreWLAN', 'NSOpenPanel', 'NSSavePanel', 'openURL', 'UIPasteboard', 'NSPasteboard', 'Task {', 'onAppear'):
            self.assertNotIn(token, MODEL + VIEW)
    def test_topics(self):
        self.assertIn('case join, smartDevice, internet, performance, localDevice', MODEL)
        for topic in ('join', 'smartDevice', 'internet', 'performance', 'localDevice'):
            self.assertEqual(len(re.findall(r'case \.'+topic+r': return', MODEL)), 4)
    def test_three_answers(self):
        self.assertIn('case yes, no, unknown', MODEL)
        self.assertIn('Unknown stays unknown.', MODEL)
    def test_default_not_selected(self):
        self.assertIn('screen: CivilianWiFiScreen = .start', MODEL)
        self.assertIn('topic: CivilianWiFiTopic? = nil', MODEL)
        self.assertIn('answer: CivilianWiFiAnswer? = nil', MODEL)
    def test_guarded_transition(self):
        for clause in ('guard screen == .start else', 'guard screen == .question, topic != nil else', 'guard screen == .result, topic != nil else', 'guard screen != .help else'):
            self.assertIn(clause, MODEL)
    def test_screen_switch_exact(self):
        actual = re.findall(r'case \.(\w+): \w+Page', VIEW)
        self.assertEqual(actual, ['start','question','result','concepts','help'])
    def test_help_state_preserved(self):
        self.assertIn('helpReturn = screen', MODEL)
        self.assertIn('screen = helpReturn', MODEL)
        self.assertIn('helpReturn = .start', MODEL)
    def test_retry_finish(self):
        self.assertIn('answer = nil\n        screen = .question', MODEL)
        self.assertIn('self = CivilianWiFiLearningState()', MODEL)
        self.assertIn('state.retry()', VIEW)
        self.assertIn('state.finish()', VIEW)
    def test_accessibility_labels(self):
        for label in ('wifi.practice.notice','wifi.question','wifi.observation','wifi.hypothesis','wifi.back','wifi.help','wifi.retry','wifi.finish','wifi.concepts'):
            self.assertEqual((MODEL+VIEW).count('"'+label+'"'), 1)
        self.assertIn('minHeight: 44', VIEW)
        self.assertIn('accessibilityAddTraits(.isHeader)', VIEW)
    def test_warning_and_uncertainty(self):
        for snippet in ('Invented examples only.', 'Not qualified', 'does not encrypt practice data', 'Possible cause, not a diagnosis', 'no live connection test'):
            self.assertIn(snippet, VIEW)
        self.assertIn('does not establish compatibility or a setup failure', MODEL)
    def test_learning_concepts(self):
        for snippet in ('2.4 GHz','5 GHz','6 GHz','SSID','VLAN','gateway','WPA2','WPA3','DHCP','DNS','not encryption'):
            self.assertIn(snippet, VIEW)
        self.assertIn('crowded channels', MODEL)
        self.assertIn('legitimate local permission', MODEL)
    def test_report_no_sensitive_data(self):
        self.assertIn('Do not share network identifiers, passwords, setup codes or private logs', VIEW)
        self.assertIn('unexpected portal, certificate warning or credential request', VIEW)
        self.assertIn('Keep isolation intact.', MODEL)
    def test_no_data_entry(self):
        for token in ('TextField(', 'TextEditor(', 'SecureField(', 'fileImporter(', 'fileExporter(', 'ShareLink('):
            self.assertNotIn(token, VIEW)
    def test_native_harness_exercises_state(self):
        self.assertIn('CivilianWiFiTopic.allCases', NATIVE)
        self.assertIn('CivilianWiFiAnswer.allCases', NATIVE)
        for call in ('choose(', 'respond(', 'retry()', 'help()', 'back()', 'finish()', 'concepts()'):
            self.assertIn('state.'+call, NATIVE)

if __name__ == '__main__':
    unittest.main(verbosity=2)
````

