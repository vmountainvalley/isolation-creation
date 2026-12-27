# CI and QA: troubleshooting without guessing

**CI checks whether a proposed change builds and passes its automated checks; QA independently checks whether the exact result meets its intended behavior.** A passing model test is not a passing screen test. This guide is for ordinary civilian software and disposable invented test data, not an operational or security-testing workflow.

## 1. Know which check you are doing

| Check | What it can establish |
|---|---|
| Build / producer CI | The identified source builds under its recorded tools, and named tests returned their recorded results. |
| Independent QA | A separate reviewer checks the very same artifact against agreed expected behavior and records their own results. |
| Model/backend or static test | A narrow function, fixture, or file property works as checked; no claim about the graphical interface. |
| Actual native GUI | Named workflows actually execute in the supported operating system and graphical session, with observed outcomes. A virtual machine is still a distinct environment from physical hardware. |

Keep the source revision, exact artifact hash, build settings, test list and expected outcomes together. Verify the transferred product and runner against that receipt. A new build, changed runner, or different fixture needs its own evidence. A successful build alone does not establish app behavior.

For an authorized complete checkout, these example commands identify the checked-out commit, show whether tracked/untracked changes exist, hash a transferred file and verify an existing macOS app signature. Substitute actual approved artifact names; compare to the trusted build receipt, including the complete product/runner manifest if supplied.

```sh
git rev-parse HEAD
git status --short
shasum -a 256 "Example.zip"
codesign --verify --deep --strict "Example.app"
```

A commit does not identify uncommitted changes. A ZIP hash only identifies that specific ZIP's bytes. Signature verification does not establish Gatekeeper acceptance, notarization, publisher approval or product functionality. See [Git revision identification](https://git-scm.com/docs/git-rev-parse), [Apple code-signature verification](https://developer.apple.com/documentation/technotes/tn3161-inside-code-signing-certificates/), and the installed `man shasum` and `man git-status` for local syntax.

## 2. Check the environment before testing

Use a dedicated, authorized test environment with synthetic data, not someone's everyday account or documents. Check available resources before starting another VM; a machine can look idle while it is out of headroom.

**Lima:** different instance homes have different inventories. If a VM seems missing, confirm the intended home and name rather than guessing or creating a replacement. These are illustrative inspection commands for Lima 2.3.1; substitute your own previously authorized values. They do not deliberately change VM settings or launch a VM; Lima may reconcile stale process metadata internally:

```sh
limactl --version
LIMA_HOME="$HOME/.lima-example" limactl list --format json
LIMA_HOME="$HOME/.lima-example" limactl list qa --format json
```

Read the reported instance state and configuration. Missing, empty, ambiguous or failed output is unknown, not proof that the VM is stopped or absent. A successful guest shell is not evidence of a logged-in graphical session. Do not start, stop, recreate or modify an unidentified machine; get the owner to resolve any ambiguity. See [Lima list](https://lima-vm.io/docs/reference/limactl_list/) and [Lima instance homes](https://lima-vm.io/docs/config/environment-variables/).

**Xcode:** building and running native macOS UI tests requires an appropriate full Xcode installation, not just Command Line Tools. The following example checks the selected developer directory and Xcode version for an example installation, without changing the system-wide selection:

```sh
sw_vers
xcode-select -p
env DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer xcodebuild -version
env DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer xcodebuild -checkFirstLaunchStatus
```

If the intended Xcode is missing or first-launch setup is incomplete, stop and use the normal Xcode setup interface with the authorized operator. Do not accept a license, grant a permission, change system security settings, or solicit passwords on the operator's behalf. Match the Xcode/SDK/test target in the receipt. See [Apple command-line tools settings](https://developer.apple.com/documentation/xcode/configuring-command-line-tools-settings), [installing command-line tools](https://developer.apple.com/documentation/xcode/installing-the-command-line-tools), and [Apple's command-line testing guide](https://developer.apple.com/library/archive/technotes/tn2339/).

For native UI checks, the authorized QA user must have the appropriate graphical session and OS-supported authorization for that testing tool. Sign the test products as required for the selected platform; verify their identity from the build receipt. A visible desktop does not guarantee that a runner invoked elsewhere can initialize UI automation. Xcode first-launch readiness is a separate check from UI automation authorization. If the OS requires an interactive approval, use the actual supported prompt with the authorized operator. Never bypass authorization or transfer credentials. See [Apple macOS 27.3 release notes](https://developer.apple.com/documentation/macos-release-notes/macos-27_3-release-notes); behavior is version-specific.

### Example: complete project only

In the authorized, compatible build environment, use the actual project's scheme and test identifiers. This is an illustrative example, **not a command for the incomplete public source preview**. Set `BUILD` to a clean private test-output directory, `RUN` to the actual generated .xctestrun file after the first command succeeds, and `RESULT` to a fresh, nonexisting result-bundle path ending in .xcresult. The named test below is an example, not an Isolation Creation test identifier.

```sh
env DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer \
  xcodebuild build-for-testing -project Example.xcodeproj \
  -scheme Example -destination 'platform=macOS' -derivedDataPath "$BUILD"
```

After verifying the generated test configuration and matching exact products against the build receipt, run the selected named test from the supported authorized GUI context. Do not rebuild or silently change the artifacts during QA.

```sh
env DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer \
  xcodebuild test-without-building -xctestrun "$RUN" \
  -destination 'platform=macOS' \
  -only-testing:ExampleUITests/SmokeTests/testHome \
  -resultBundlePath "$RESULT"
```

Here `ExampleUITests/SmokeTests/testHome` stands for target/class/method. Verify the actual named test started and completed; the process exit or existence of a result bundle alone is not independent proof that the intended workflow passed. See [Apple TN2339](https://developer.apple.com/library/archive/technotes/tn2339/).

## 3. Find the first failed step

- **Cannot identify VM, source, artifact, tool version or expected test list?** Stop. Resolve identity and environment first.
- **CI queued, waiting for a runner or no result yet?** Record PENDING or NOT_RUN, not a failed build, failed test or pass. Check the existing job status without starting a duplicate.
- **Build failed?** Record the first failing build diagnostic. Fix or review the smallest relevant change in a new revision.
- **Build succeeded but runner failed before the app launched?** Record the initialization/environment failure and keep product GUI workflows NOT_RUN. Check the ordinary OS/Xcode readiness and graphical session; do not change privileges to make a test green.
- **App launched and a named workflow failed?** Record the actual behavior, expected behavior, exact artifact and result bundle. Separate a test harness mistake from an app defect; neither is a pass.
- **All named tests ran and passed?** Give credit only for the exact tested scope. Missing, skipped or blocked tests stay NOT_RUN; never count them as passes.

Example from Isolation Creation: the private P24 candidate had 408/408 producer checks, 23/23 independent model/backend checks and 7/7 static checks. Its native UI runner was built successfully, but the first attempt failed during Automation Mode initialization before app launch. Zero of 21 product GUI workflows ran; no product failure was established by that attempt. GUI qualification remained NOT_RUN. A later result must have its own exact receipt; the [current status](STATUS.md) is authoritative. The [public P24 source preview](PREVIEW-FILE-GUIDE.md) omits necessary materials and cannot reproduce the private build or GUI tests. No app is available to download.

## 4. Keep a short receipt and recover safely

Record the date and environment/version, source and artifact identities, test IDs with PASS/FAIL/NOT_RUN or justified N/A, first relevant diagnostic, sanitized result/log references, and actual cleanup outcome. Preserve earlier receipts even if a later run succeeds. If the same approach fails twice, stop repeating it; hand the blocker, previous attempts and remaining uncertainty to the appropriate reviewer or authorized operator.

Use ordinary supported app shutdown and recoverably archive only confirmed disposable synthetic test files, once their results are retained. Do not delete a user's data, force a VM shutdown, change host permissions or reset an unfamiliar VM to get a clean test. If recovery is needed, first verify what constitutes a usable backup and keep the original until recovery is confirmed. Report any unresolved state.

### One-minute checklist

- [ ] Exact source, artifact, runner and named test inventory matched.
- [ ] Ordinary authorized environment, tool versions and test data confirmed.
- [ ] Independent checks recorded separately from producer CI.
- [ ] Each actual outcome and any missing workflow recorded honestly.
- [ ] Receipts screened of personal paths, credentials and unrelated data before sharing.
- [ ] Safe cleanup checked; unresolved problems handed off without an approval bypass.

No result here overrides the project's rights, human-review, native-GUI or release gates. This guide explains troubleshooting; it does not authorize a test, an unattended runner, a security scan or publication.
