# Isolation Creation — version-aware implementation syntax index
## Public review candidate | Reference, not an installer

No command below was run for the next Mac candidate. **Predecessor-source recipe** means an existing recipe was inspected, not that the next app compiled. **Documented** means upstream syntax/reference, not observed installation. **Proposed** means an intended API/command that does not yet exist or was not qualified. Recheck exact tool version, actual supported flags, authorized canonical isolated directory, input pins, rights and effect before any execution. Never execute a model's generated runbook blindly or download unknown code; no automatic dependency installs or local service changes. Current public runtime R4.3; R5 DEV narrow, Windows successor HOLD. This is Mac app design, not a runtime upgrade.

## 1. Native source recovery and build

Use the exact independently approved source archive and trusted expected SHA, not a mutable latest zip. Candidate path variables intentionally unspecified. Validate every member before extraction: bounded sizes/count/expansion, allowed regular files/directories, no symlink/device, traversal or casefold/Unicode collisions, no unknown member; create exclusive fresh canonical user-owned destination. Compare exact internal and input build manifests against trusted roster and expected digests. Archive extraction helper must be reviewed/tested; do not run generic unzip on untrusted archive. A checksum alone doesn't authenticate origin.

Documented/predecessor-source recipe (execute only after artifact and toolchain approval):
```sh
/usr/bin/shasum -a 256 "$APPROVED_ARCHIVE"
/usr/bin/xcrun swiftc --version
/usr/bin/xcrun --sdk macosx --show-sdk-version
(
  cd "$VERIFIED_SOURCE" || exit 1
  unset PACTWEFT_APPROVED_TOOLCHAIN_FILE
  /usr/bin/shasum -a 256 -c SHA256SUMS &&
  /usr/bin/shasum -a 256 -c INPUT-SHA256SUMS &&
  /bin/bash build.sh
)
```
Compare archive checksum to trusted expected value; the first command only reports observed bytes. Manifest helper names reflect inspected predecessor recipe, must verify actual successor files and inventory. No arbitrary optional toolchain path hashed from inherited environment. Existing build script invokes `plutil -lint`, `xcrun swiftc -j 1 -parse-as-library -target arm64-apple-macos14.0`, private module-cache path, exact `source/*.swift`, `-lsqlite3`, fixed executable, `codesign --sign - --force`, `codesign --verify --deep --strict`, architecture verification with `lipo -archs`. Use actual authorized checked source/script; do not assemble arbitrary glob input. Source recipe not an Xcode project/scheme. Exact app/executable/version/signature/architecture and expected resources, stdout/stderr/exit retained. Native successor compile NOT_RUN. Portable packaging exact archive/installer/signing/notarization commands not approved yet; ad-hoc signatures are only local build evidence. See [Apple Xcode](https://developer.apple.com/xcode/), [code signing](https://developer.apple.com/documentation/security/code-signing-services), [notarization](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution).

## 2. Local inference and app interfaces

Existing predecessor adapter design: literal canonical numeric loopback HTTP only, explicit exact model IDs, no DNS/redirect/proxy/cloud, no tool calls. OpenAI-compatible `GET /v1/models`, `POST /v1/chat/completions`; exact backend-supported fields and response shape must be verified rather than inferred from compatibility label. [OpenAI models reference](https://platform.openai.com/docs/api-reference/models/list), [chat completions](https://platform.openai.com/docs/api-reference/chat/create). Existing narrow Swift API: `ResearchLocalAIEndpoint(_:) throws`, `ResearchLocalAIClient(endpoint:transport:)`, `listModels()`, `draft(modelID:prompt:)`. Model selection exact observed catalog with approved artifact/rights, not guessed names. Test-only mock evidence does not establish real engine/inference. No new live invocation here.

Proposed Swift source interfaces (not executable commands or compiled signatures): `PortableRootSelection` waiting/verifying/ready/HOLD; `ResearchDesignRunSpec`, `ResearchDesignAttempt`, `ResearchDesignReceipt`, `ResearchDesignStage`; bounded controller request/cancel/reopen; read-only `ResearchLibraryClips` retrieval; fixed `ResearchDesignPackage` exporter. `KnowledgeUpdateController.enableDaily(approvedGrant:)`, `refreshNow(approvedGrant:)`, `dueTick(now:)`, `pause()`, `cancel()`, `inspectDiff(snapshotID:)`, `approveSnapshot(diffDigest:)`, `rollback(toSnapshotID:approvedScope:)`. Circle and private intake require separate reviewed source interfaces and actual authenticated transport/storage, no arbitrary command syntax. [Foundation](https://developer.apple.com/documentation/foundation), [SwiftUI](https://developer.apple.com/documentation/swiftui), [Security](https://developer.apple.com/documentation/security), [SQLite FTS5](https://sqlite.org/fts5.html).

## 3. Formal proof and engineering practice

Documented examples: `lean --version`, `lean -DwarningAsError=true Example.lean`, `agda --version`, `agda --safe --without-K Example.agda`. Only run exact admitted original fixture with installed verified checker version/dependencies/import path. Check actual exits/diagnostics and theorem assumptions, not syntax failures misclassified as semantic negatives. [Lean reference](https://lean-lang.org/doc/reference/latest/), [Lean releases](https://github.com/leanprover/lean4/releases), [Agda manual](https://agda.readthedocs.io/en/latest/), [Agda releases](https://github.com/agda/agda/releases).

Reference [Git](https://git-scm.com/docs), [Git signing](https://git-scm.com/book/en/v2/Git-Tools-Signing-Your-Work), [GitLab CI/CD](https://docs.gitlab.com/ci/), [protected branches](https://docs.gitlab.com/user/project/repository/branches/protected/), [Nautobot](https://docs.nautobot.com/). Exact CI/CD deployment commands/configuration remain unqualified; no live GitLab or network device commands. Practice command plans are inert text, with actor, version, cwd, expected exit/effects, rollback, frozen SpecID and CommandPlanID. No execution from a generated lesson. Original curriculum uses examples scoped synthetic; manual/model license and edition rights checked before offline inclusion.

## 4. ML preflight, inference and future training

Documented discovery examples, only authorized native environment:
```sh
python3 --version
python3 -B -m pip show mlx mlx-lm torch transformers peft bitsandbytes
python3 -B -c "import sqlite3; print(sqlite3.sqlite_version); d=sqlite3.connect(':memory:'); d.execute('CREATE VIRTUAL TABLE f USING fts5(t)'); print('FTS5 AVAILABLE')"
python3 -B -m mlx_lm.lora --help
python3 -B -m mlx_lm.generate --help
```
Imports may execute installed package code; only approved exact dependencies in isolated environment. Help output not training qualification. Candidate upstream documentation example, **PROPOSED/NOT_RUN**, not a verified installed-version command:
```sh
HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 python3 -B -m mlx_lm.lora --model ./inputs/models/approved-base --data ./inputs/datasets/approved-set --train --iters 100 --batch-size 1 --num-layers 4 --max-seq-length 512 --grad-checkpoint --seed 17 --adapter-path ./runs/001/adapters
```
Resolve exact frozen local model/data/flags/dependency hashes, rights, output path, model architectures and approved runner before admission. Offline environment variables do not prove network isolation. No training on remote code or unsafe formats, no automatic download; no GGUF checkpoint trainability assumption. Exact native Mac/Windows SSD training offload syntax NOT_ESTABLISHED. DeepSpeed `zero_optimization.stage=3`, `offload_param.device=nvme`, `offload_optimizer.device=nvme` documented configuration concepts for separately qualified Linux/CUDA, not commands for Mac. Accelerate disk offload inference only. Native training, evaluation and rollback NOT_RUN. Relevant [MLX](https://github.com/ml-explore/mlx), [MLX-LM LoRA](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md), [MLX-LM CLI](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/lora.py), [PEFT quantization](https://huggingface.co/docs/peft/v0.17.0/en/developer_guides/quantization), [Transformers bitsandbytes](https://huggingface.co/docs/transformers/v4.52.2/quantization/bitsandbytes), [DeepSpeed ZeRO](https://deepspeed.readthedocs.io/en/latest/zero3.html), [Accelerate inference](https://huggingface.co/docs/accelerate/v0.29.3/concept_guides/big_model_inference).

## 5. Source and catalog index (references only)

- [Google ML Crash Course](https://developers.google.com/machine-learning/crash-course), [scikit-learn](https://scikit-learn.org/stable/), [PyTorch tutorials](https://docs.pytorch.org/tutorials/), [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework), [model cards](https://huggingface.co/docs/hub/model-cards). Original 48 learning units proposed; no wholesale manual bundling or unverified redistribution.
- Candidate stock [Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B), [Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B), [Nanbeige GGUF](https://huggingface.co/Nanbeige/Nanbeige4.3-3B-GGUF), [Nemotron Bolt E4B BF16](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-BF16), [Glimmer usage policy](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-GGUF/blob/main/USAGE_POLICY.md), [Mistral 5 Nano](https://docs.mistral.ai/models/mistral-5-nano). Review each exact model/quant/draft/component license, policy, publisher revision, hashes, serving/training rights, actual engine and resource fit. No claim of installed support.
- [Splash 1.9.3 release](https://github.com/incoai/splash/releases/tag/1.9.3) includes cache effects, no automatic install; [oMLX PR7207](https://github.com/jundot/omlx/pull/7207) was observed open during design review, no author live MLX hardware test for proposed mode, recheck before qualification. Do not patch/install from this index. Explicit qualified engine or direct Splash route, never silent fallback.
- [AA-AgentPerf-Local](https://github.com/ArtificialAnalysis/aa-agentperf-local), [AA terms](https://artificialanalysiscdn.com/legal/ProDataPlatformTerms.pdf), [OpenEvals local leaderboard](https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard). LINK_ONLY default; raw dataset publication, scraping, automatic ingestion/training HOLD absent applicable rights. Public methodology/measurements distinct from own observed results. No credential use, paid subscription or automatic benchmark replay.
- [IETF RFCs](https://www.rfc-editor.org/), [Linux kernel docs](https://docs.kernel.org/), official publisher advisories and licensing evidence are candidate knowledge references, not authorized fetch/deploy lists. Exact approved source/pack manifests and per-purpose rights before future refresh. No generic network or extractor commands from source texts.

## 6. Acceptance syntax gate

Independent QA must freeze actual future executable test entrypoint and fixture version; do not invent commands for nonexistent files. Test normal and any supported optimized mode, repeats with exact semantic evidence, zero uncontrolled provider/network effects, native GUI and accessibility on actual app, user-selected folder/restart/remove, both physical Mac stations, actual model and scoped peer directions, update no-network/rights/diff/failure/rollback, independent outputs. Exit zero alone insufficient. No build, actual training/inference, Circle or updater activation carried out by this index. All remain NOT_RUN.
