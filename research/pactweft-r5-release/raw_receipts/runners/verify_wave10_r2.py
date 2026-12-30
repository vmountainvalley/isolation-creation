#!/usr/bin/env python3
"""Native deterministic verifier for Wave 10 R2 (Lean 4.37.1 + Agda 2.9.0) with 6 projected-gate mutant files.
Uses explicit RuntimeError checks (never Python assert, so -O cannot disable checks), logs sys.flags.optimize,
compiler binary SHA-256, and per-file SHA-256s, and writes VERDICT: INCOMPLETE / FAIL atomically."""
import datetime
import hashlib
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

P = pathlib.Path
HERE = P(__file__).resolve().parent
LEAN_SRC = P(os.environ.get("PW_LEAN_DIR", str(HERE / "c1-wave10-closure-sound-lean-r2"))).resolve()
AGDA_SRC = P(os.environ.get("PW_AGDA_DIR", str(HERE / "c1-wave10-closure-sound-agda-r2"))).resolve()
OUT_DIR = P(os.environ.get("PW_OUT_DIR", str(HERE / "wave10_receipts"))).resolve()
MUT_DIR = OUT_DIR / "mutants"
LEAN_BIN = os.environ.get("PW_LEAN_BIN") or shutil.which("lean") or "lean"
AGDA_BIN = os.environ.get("PW_AGDA_BIN") or shutil.which("agda") or "agda"
STAGING_COMMIT = "bf0d0cdbce37616b7c5db25956510d895b49c584"


def check(cond, msg):
    if not cond:
        raise RuntimeError(msg)


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")


def sha256_file(path):
    return hashlib.sha256(P(path).read_bytes()).hexdigest()


def atomic_write(path, text):
    fd, tmp_name = tempfile.mkstemp(prefix=".proof-receipt-", dir=str(path.parent))
    tmp_path = P(tmp_name)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(text.encode("utf-8"))
            f.flush()
            os.fsync(f.fileno())
        os.replace(str(tmp_path), str(path))
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def verify_manifest(src_dir):
    mf = src_dir / "SHA256SUMS"
    check(mf.is_file(), f"Missing SHA256SUMS in {src_dir}")
    mf_sha = sha256_file(mf)
    entries = []
    for line in mf.read_text("utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        h, name = line.split(None, 1)
        name = name.strip().lstrip("*")
        fp = src_dir / name
        check(fp.is_file(), f"Missing manifest file: {name}")
        got = sha256_file(fp)
        check(got == h, f"Manifest mismatch on {name}: {got} != {h}")
        entries.append((name, h))
    return mf_sha, entries


def clean_paths(text, raw_td, res_td):
    for prefix in (str(res_td) + "/", str(raw_td) + "/", str(res_td), str(raw_td)):
        text = text.replace(prefix, "")
    home_str = str(P.home())
    check(str(res_td) not in text and str(raw_td) not in text and home_str not in text, f"Path leak remained: {text[:400]}")
    return text


LEAN_MUTANTS = {
    "Mutant1_RemoveValid_BareCertCompiles.lean": """import C1J6PartialLock
open C1J6Wave2 C1J6PartialLock

-- Mutant 1: remove ONLY (C1.Valid R w Q seen) from OpenReleaseEvidence inside CanReleaseFromHold;
-- CompletionVerdict, ExactHeldReconciliation, CommitVotesBacked, QuorumSane, and SingleInstanceLog remain intact.
def CanReleaseNoValid (R : List Nat) (w : Nat → Nat) (Q F : Nat)
    (scope : ScopeVerifier) (domain obsId instanceId : Nat)
    (seen : C1.Observation) (e : HeldEvidence) : Prop :=
  ((∃ b, CompletionVerdict R w Q seen b) ∧ ExactHeldReconciliation e ∧ CommitVotesBacked R w Q seen) ∧
  QuorumSane R w Q F ∧ SingleInstanceLog R w Q F scope domain obsId instanceId seen e

example : CanReleaseNoValid roster unitWeight quorum faultBound (fixtureScope voteClauseObs) 9 10 9 voteClauseObs goodHeldEvidence := by
  exact ⟨⟨⟨true, vote_clause_verdict⟩, full_conflict_open_evidence.2.1, vote_clause_backed⟩,
    standard_quorum, fixture_scope voteClauseObs⟩
""",
    "Mutant2_RemoveCommitVotesBacked_StrayCommitCompiles.lean": """import C1J6PartialLock
open C1J6Wave2 C1J6PartialLock

-- Mutant 2: remove ONLY (CommitVotesBacked R w Q seen) from OpenReleaseEvidence inside CanReleaseFromHold;
-- CompletionVerdict, ExactHeldReconciliation, C1.Valid, QuorumSane, and SingleInstanceLog remain intact.
def CanReleaseNoCommitBacked (R : List Nat) (w : Nat → Nat) (Q F : Nat)
    (scope : ScopeVerifier) (domain obsId instanceId : Nat)
    (seen : C1.Observation) (e : HeldEvidence) : Prop :=
  ((∃ b, CompletionVerdict R w Q seen b) ∧ ExactHeldReconciliation e ∧ C1.Valid R w Q seen) ∧
  QuorumSane R w Q F ∧ SingleInstanceLog R w Q F scope domain obsId instanceId seen e

example : CanReleaseNoCommitBacked roster unitWeight quorum faultBound (fixtureScope bothWithStray) 9 10 9 bothWithStray goodHeldEvidence := by
  exact ⟨⟨⟨true, stray_completion_verdict⟩, full_conflict_open_evidence.2.1, C1Trace.reachable_valid stray_reachable⟩,
    standard_quorum, fixture_scope bothWithStray⟩
""",
    "Mutant3_RemoveCertMem_UnbackedCitationCompiles.lean": """import C1J6PartialLock
open C1J6Wave2 C1J6PartialLock

-- Mutant 3: remove ONLY (c ∈ sub.preps) from C1Trace.MatchingPrep inside ReadyFrom/BackedJustifies;
-- Reachable, Included, strict view bounds, real PrepValid, and citation equality all remain intact.
def ReadyFromNoCertMem (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (E : C1.Observation) (j v targetView : Nat) : Prop :=
  ∃ sub, C1Trace.Reachable R w Q sub ∧ C1.Included sub E ∧
    (∀ c ∈ sub.preps, c.view < targetView) ∧ (∀ c ∈ sub.commits, c.view < targetView) ∧
    ∃ c, C1.PrepValid R w Q sub c ∧ c.value = v ∧ c.view = j

def BackedJustifiesNoCertMem (R : List Nat) (w : Nat → Nat) (Q : Nat)
    (E : C1.Observation) (a b : ConditionalNoFraming.Vote) : Prop :=
  ∃ j, b.just = some (j, b.value) ∧ ReadyFromNoCertMem R w Q E j b.value b.view ∧ a.view < j ∧ j < b.view

example : BackedJustifiesNoCertMem roster unitWeight quorum unbackedCitationObs oldCommit rePrepare := by
  refine ⟨3, by decide, ?_, by decide, by decide⟩
  refine ⟨unbackedCitationObs, unbacked_citation_reachable, ⟨fun _ h => h, fun _ h => h, fun _ h => h⟩, ?_, ?_, unbackedCitationCert, unbacked_citation_prep_valid, rfl, rfl⟩
  · intro c h; simp [unbackedCitationObs, C1Trace.addVote, C1Trace.empty] at h
  · intro c h; simp [unbackedCitationObs, C1Trace.addVote, C1Trace.empty] at h
""",
}

AGDA_MUTANTS = {
    "Mutant1RemoveValid.agda": """{-# OPTIONS --safe --without-K #-}
module Mutant1RemoveValid where
open import Agda.Builtin.Bool using (Bool; true)
open import Agda.Builtin.Nat using (Nat)
open import Agda.Builtin.List using (List)
open import Agda.Builtin.Sigma using (Σ; _,_)
import C1 as C
import C1J6Wave2Mirror as J
import WeightedD2 as D
open D using (Both; both)
open import C1J6PartialLockMirror

-- Mutant 1: remove ONLY (C.Valid R w Q seen) from OpenReleaseEvidence inside CanReleaseFromHold;
-- CompletionVerdict, ExactHeldReconciliation, CommitVotesBacked, QuorumSane, and SingleInstanceLog remain intact.
CanReleaseNoValid : List Nat → (Nat → Nat) → Nat → Nat → ScopeVerifier →
  Nat → Nat → Nat → C.Observation → HeldEvidence → Set
CanReleaseNoValid R w Q F scope d o i seen e =
  Both (Both (Σ Bool (CompletionVerdict R w Q seen))
    (Both (ExactHeldReconciliation e) (CommitVotesBacked R w Q seen)))
    (Both (QuorumSane R w Q F) (SingleInstanceLog R w Q F scope d o i seen e))

mutant1Compiles : CanReleaseNoValid J.roster J.unitWeight 3 1 (fixtureScope voteClauseObs) 9 10 9 voteClauseObs goodHeldEvidence
mutant1Compiles = both (both (true , voteClauseVerdict) (both goodReconciliation voteClauseBacked))
  (both standardQuorum (fixtureScopeProof voteClauseObs))
""",
    "Mutant2RemoveCommitVotesBacked.agda": """{-# OPTIONS --safe --without-K #-}
module Mutant2RemoveCommitVotesBacked where
open import Agda.Builtin.Bool using (Bool; true)
open import Agda.Builtin.Nat using (Nat)
open import Agda.Builtin.List using (List)
open import Agda.Builtin.Sigma using (Σ; _,_)
import C1 as C
import C1TraceMirror as T
import C1J6Wave2Mirror as J
import WeightedD2 as D
open D using (Both; both)
open import C1J6PartialLockMirror

-- Mutant 2: remove ONLY (CommitVotesBacked R w Q seen) from OpenReleaseEvidence inside CanReleaseFromHold;
-- CompletionVerdict, ExactHeldReconciliation, C.Valid, QuorumSane, and SingleInstanceLog remain intact.
CanReleaseNoCommitBacked : List Nat → (Nat → Nat) → Nat → Nat → ScopeVerifier →
  Nat → Nat → Nat → C.Observation → HeldEvidence → Set
CanReleaseNoCommitBacked R w Q F scope d o i seen e =
  Both (Both (Σ Bool (CompletionVerdict R w Q seen))
    (Both (ExactHeldReconciliation e) (C.Valid R w Q seen)))
    (Both (QuorumSane R w Q F) (SingleInstanceLog R w Q F scope d o i seen e))

mutant2Compiles : CanReleaseNoCommitBacked J.roster J.unitWeight 3 1 (fixtureScope bothWithStray) 9 10 9 bothWithStray goodHeldEvidence
mutant2Compiles = both (both (true , strayCompletionVerdict) (both goodReconciliation (T.reachableValid strayReachable)))
  (both standardQuorum (fixtureScopeProof bothWithStray))
""",
    "Mutant3RemoveCertMem.agda": """{-# OPTIONS --safe --without-K #-}
module Mutant3RemoveCertMem where
open import Agda.Builtin.Equality using (_≡_; refl)
open import Agda.Builtin.Maybe using (just)
open import Agda.Builtin.Nat using (Nat)
open import Agda.Builtin.List using (List)
open import Agda.Builtin.Sigma using (Σ; _,_)
import C1 as C
import C1TraceMirror as T
import C1NoFramingMirror as N
import C1J6Wave2Mirror as J
import WeightedBilateral as W
import WeightedD2 as D
open D using (Both; both)
open import C1J6PartialLockMirror

-- Mutant 3: remove ONLY (W.Member c (C.Observation.preps sub)) from C.Backing inside ReadyFrom/BackedJustifies;
-- Reachable, Included, strict view bounds, real PrepValid, and citation equality all remain intact.
ReadyFromNoCertMem : List Nat → (Nat → Nat) → Nat → C.Observation → Nat → Nat → Nat → Set
ReadyFromNoCertMem R w Q E j v targetView =
  Σ C.Observation (λ sub → Both (T.Reachable R w Q sub)
    (Both (C.Included sub E)
      (Both ({c : C.Cert} → W.Member c (C.Observation.preps sub) → W._<_ (C.Cert.view c) targetView)
        (Both ({c : C.Cert} → W.Member c (C.Observation.commits sub) → W._<_ (C.Cert.view c) targetView)
          (Σ C.Cert (λ c → Both (C.PrepValid R w Q sub c) (Both (C.Cert.value c ≡ v) (C.Cert.view c ≡ j))))))))

BackedJustifiesNoCertMem : List Nat → (Nat → Nat) → Nat → C.Observation → N.LocalVote → N.LocalVote → Set
BackedJustifiesNoCertMem R w Q E a b =
  Σ Nat (λ j → Both (N.citation b ≡ just (C.pair j (N.lvValue b)))
    (Both (ReadyFromNoCertMem R w Q E j (N.lvValue b) (N.lvView b))
      (Both (W._<_ (N.lvView a) j) (W._<_ j (N.lvView b)))))

mutant3Compiles : BackedJustifiesNoCertMem J.roster J.unitWeight 3 unbackedCitationObs oldCommit rePrepare
mutant3Compiles = 3 , both refl (both
  (unbackedCitationObs , both unbackedCitationReachable
    (both (includedReflexive unbackedCitationObs) (both (λ ()) (both (λ ())
      (unbackedCitationCert , both unbackedCitationPrepValid (both refl refl))))))
  (both (W.s≤ (W.s≤ W.z≤)) (W.le-refl 4)))
""",
}

ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def _resolve_bin_sha(bin_cmd):
    resolved = shutil.which(bin_cmd) or bin_cmd
    p = P(resolved).resolve()
    return sha256_file(p) if p.is_file() else "UNRESOLVED"


def run_lean():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    MUT_DIR.mkdir(parents=True, exist_ok=True)
    out_file = OUT_DIR / "lean_4.37.1_wave10_r2_raw.txt"
    runner_sha = sha256_file(P(__file__).resolve())
    lines = [
        f"suite_start_utc: {utc_now()}",
        "runner_script: raw_receipts/runners/verify_wave10_r2.py",
        f"runner_sha256: {runner_sha}",
        f"python_version: {sys.version.splitlines()[0]}",
        f"python_optimize: {bool(sys.flags.optimize)}",
    ]
    atomic_write(out_file, "\n".join(lines + ["VERDICT: INCOMPLETE (run in progress)"]) + "\n")

    try:
        mf_pre, entries = verify_manifest(LEAN_SRC)
        ver = subprocess.run([LEAN_BIN, "--version"], capture_output=True, text=True, check=True, timeout=30).stdout.strip()
        bin_sha = _resolve_bin_sha(LEAN_BIN)
        lines.extend([
            f"compiler: {ver}",
            f"compiler_bin_sha256: {bin_sha}",
            f"staging_commit_reference_label: {STAGING_COMMIT}",
            "source_dir: lean",
            f"manifest_sha256_pre: {mf_pre}",
            f"manifest_file_count: {len(entries)}",
            "source_files_sha256_pre:",
        ])
        for name, h in entries:
            lines.append(f"  {h}  lean/{name}")
        lines.append("")

        pos_mods = ["C1", "ConditionalNoFraming", "C1Trace", "C1NoFramingBridge", "C1J6Wave2", "C1J6PartialLock", "C1J6AuthBoundary"]
        neg_files = sorted(name for name, _ in entries if name.startswith("False") and name.endswith(".lean"))
        check(len(neg_files) == 18, f"Expected 18 Lean negatives, got {len(neg_files)}")

        pos_passed = 0
        neg_passed = 0
        mut_passed = 0
        axioms_checked = 0

        with tempfile.TemporaryDirectory(prefix="pw-w10-lean-") as td:
            raw_td = P(td)
            res_td = raw_td.resolve()
            for name, h in entries:
                dst = res_td / name
                shutil.copy2(LEAN_SRC / name, dst)
                check(sha256_file(dst) == h, f"Copy hash mismatch on {name}")
            env = dict(os.environ, LEAN_PATH=str(res_td))

            lines.append(f"=== POSITIVE MODULES ({len(pos_mods)} expected) ===")
            for mod in pos_mods:
                t0 = utc_now()
                cmd = [LEAN_BIN, "-DwarningAsError=true", "-R", str(res_td), "-o", str(res_td / f"{mod}.olean"), str(res_td / f"{mod}.lean")]
                p = subprocess.run(cmd, cwd=str(res_td), env=env, capture_output=True, text=True, timeout=180)
                t1 = utc_now()
                out = clean_paths((p.stdout + p.stderr).strip(), raw_td, res_td)
                lines.append(f"[POS] {mod}.lean | cmd: LEAN_PATH=. lean -DwarningAsError=true -R . -o {mod}.olean {mod}.lean | start={t0} end={t1} exit={p.returncode}")
                if out:
                    for l in out.splitlines():
                        lines.append("    " + l)
                check(p.returncode == 0 and "warning:" not in out.lower() and "error:" not in out.lower() and "sorryAx" not in out, f"Lean positive failed on {mod}: rc={p.returncode}\n{out}")
                pos_passed += 1

            thms = []
            for mod in pos_mods:
                ns_stack = []
                for raw_l in (res_td / f"{mod}.lean").read_text("utf-8").splitlines():
                    s = raw_l.strip()
                    m_ns = re.match(r"^namespace\s+([A-Za-z0-9_.]+)\b", s)
                    if m_ns:
                        ns_stack.append(m_ns.group(1))
                        continue
                    m_end = re.match(r"^end\s+([A-Za-z0-9_.]+)\b", s)
                    if m_end and ns_stack and ns_stack[-1] == m_end.group(1):
                        ns_stack.pop()
                        continue
                    m_th = re.match(r"^(?:private\s+|protected\s+)?theorem\s+([A-Za-z0-9_']+)\b", s)
                    if m_th:
                        thms.append(".".join(ns_stack + [m_th.group(1)]))

            audit_src = "\n".join([f"import {m}" for m in pos_mods] + [""] + [f"#print axioms {t}" for t in thms] + [""])
            audit_path = res_td / "audit_axioms.lean"
            audit_path.write_text(audit_src, encoding="utf-8")
            (OUT_DIR / "audit_axioms.lean").write_text(audit_src, encoding="utf-8")
            t0 = utc_now()
            p_ax = subprocess.run([LEAN_BIN, "-DwarningAsError=true", "-R", str(res_td), str(audit_path)], cwd=str(res_td), env=env, capture_output=True, text=True, timeout=180)
            t1 = utc_now()
            ax_out = clean_paths((p_ax.stdout + p_ax.stderr).strip(), raw_td, res_td)
            check(p_ax.returncode == 0, f"Axiom audit failed: {ax_out}")
            check("sorryAx" not in ax_out, f"sorryAx detected!\n{ax_out}")
            for ax_ln in ax_out.splitlines():
                m_none = re.match(r"^'[^']+' does not depend on any axioms$", ax_ln)
                m_dep = re.match(r"^'[^']+' depends on axioms: \[([^\]]+)\]$", ax_ln)
                check(m_none is not None or m_dep is not None, f"Unexpected axiom line: {ax_ln}")
                if m_dep is not None:
                    used = {tok.strip() for tok in m_dep.group(1).split(",")}
                    check(used.issubset(ALLOWED_AXIOMS), f"Disallowed axioms {used - ALLOWED_AXIOMS} in: {ax_ln}")
                axioms_checked += 1
            check(axioms_checked == len(thms), f"Axiom result count mismatch: {axioms_checked} != {len(thms)}")

            lines.append("")
            lines.append(f"=== AXIOM AUDIT ({axioms_checked}/{len(thms)} theorems parsed, 0 sorryAx, standard axioms only) ===")
            lines.append(f"[AXIOMS] audit_axioms.lean | sha256={sha256_file(OUT_DIR / 'audit_axioms.lean')} | start={t0} end={t1} exit={p_ax.returncode}")
            for l in ax_out.splitlines():
                lines.append("    " + l)

            lines.append("")
            lines.append(f"=== NEGATIVE CONTROLS ({len(neg_files)} expected) ===")
            for nf in neg_files:
                t0 = utc_now()
                p = subprocess.run([LEAN_BIN, "-DwarningAsError=true", "-R", str(res_td), str(res_td / nf)], cwd=str(res_td), env=env, capture_output=True, text=True, timeout=180)
                t1 = utc_now()
                out = clean_paths((p.stdout + p.stderr).strip(), raw_td, res_td)
                lines.append(f"[NEG] {nf} | cmd: LEAN_PATH=. lean -DwarningAsError=true -R . {nf} | start={t0} end={t1} exit={p.returncode}")
                for l in out.splitlines():
                    lines.append("    " + l)
                check(p.returncode == 1, f"Lean negative did not fail with rc=1 on {nf}: rc={p.returncode}\n{out}")
                neg_passed += 1

            lines.append("")
            lines.append("=== MUTATION ACCEPTANCE (3 PROJECTED-GATE LOCAL-COPY MUTANTS: Valid, CommitVotesBacked, MatchingPrep cert membership) ===")
            for mname, msrc in LEAN_MUTANTS.items():
                mp = res_td / mname
                mp.write_text(msrc, encoding="utf-8")
                saved_mp = MUT_DIR / mname
                saved_mp.write_text(msrc, encoding="utf-8")
                msha = sha256_file(saved_mp)
                t0 = utc_now()
                p = subprocess.run([LEAN_BIN, "-DwarningAsError=true", "-R", str(res_td), str(mp)], cwd=str(res_td), env=env, capture_output=True, text=True, timeout=180)
                t1 = utc_now()
                out = clean_paths((p.stdout + p.stderr).strip(), raw_td, res_td)
                lines.append(f"[MUTANT_COMPILED] {mname} | sha256={msha} | cmd: LEAN_PATH=. lean -DwarningAsError=true -R . {mname} | start={t0} end={t1} exit={p.returncode}")
                if out:
                    for l in out.splitlines():
                        lines.append("    " + l)
                check(p.returncode == 0 and out == "", f"Lean mutant failed on {mname}: rc={p.returncode}\n{out}")
                mut_passed += 1

        mf_post, _ = verify_manifest(LEAN_SRC)
        check(mf_pre == mf_post, f"Lean manifest changed pre->post: {mf_pre} != {mf_post}")
        check(pos_passed == len(pos_mods) and neg_passed == len(neg_files) and mut_passed == len(LEAN_MUTANTS), "Lean count mismatch")
        lines.append("")
        lines.append(f"manifest_sha256_post: {mf_post} (MATCH_PRE_POST={mf_pre == mf_post})")
        lines.append(f"suite_end_utc: {utc_now()}")
        lines.append(
            f"VERDICT: PASS ({pos_passed}/{len(pos_mods)} positives, {axioms_checked}/{len(thms)} theorems 0 sorryAx, {neg_passed}/{len(neg_files)} negative controls exit 1, {mut_passed}/{len(LEAN_MUTANTS)} projected-gate mutants compiled)"
        )
        atomic_write(out_file, "\n".join(lines) + "\n")
        print(f"LEAN_PASS pos={pos_passed} theorems={axioms_checked} neg={neg_passed} mutants={mut_passed} sha256={sha256_file(out_file)}")
    except Exception as exc:
        lines.append(f"runner_exception: {type(exc).__name__}: {exc}")
        lines.append(f"suite_end_utc: {utc_now()}")
        lines.append(f"VERDICT: FAIL ({type(exc).__name__}: {exc})")
        atomic_write(out_file, "\n".join(lines) + "\n")
        raise


def run_agda():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    MUT_DIR.mkdir(parents=True, exist_ok=True)
    out_file = OUT_DIR / "agda_2.9.0_wave10_r2_raw.txt"
    runner_sha = sha256_file(P(__file__).resolve())
    lines = [
        f"suite_start_utc: {utc_now()}",
        "runner_script: raw_receipts/runners/verify_wave10_r2.py",
        f"runner_sha256: {runner_sha}",
        f"python_version: {sys.version.splitlines()[0]}",
        f"python_optimize: {bool(sys.flags.optimize)}",
    ]
    atomic_write(out_file, "\n".join(lines + ["VERDICT: INCOMPLETE (run in progress)"]) + "\n")

    try:
        mf_pre, entries = verify_manifest(AGDA_SRC)
        ver = subprocess.run([AGDA_BIN, "--version"], capture_output=True, text=True, check=True, timeout=30).stdout.strip()
        bin_sha = _resolve_bin_sha(AGDA_BIN)
        lines.extend([
            f"compiler: {ver}",
            f"compiler_bin_sha256: {bin_sha}",
            f"staging_commit_reference_label: {STAGING_COMMIT}",
            "source_dir: agda",
            f"manifest_sha256_pre: {mf_pre}",
            f"manifest_file_count: {len(entries)}",
            "source_files_sha256_pre:",
        ])
        for name, h in entries:
            lines.append(f"  {h}  agda/{name}")
        lines.append("")

        pos_mods = [
            "WeightedBilateral.agda", "WeightedD2.agda", "C1.agda", "C1TraceMirror.agda",
            "C1NoFramingMirror.agda", "C1J6Wave2Mirror.agda", "C1J6PartialLockMirror.agda", "C1J6AuthBoundaryMirror.agda",
        ]
        neg_files = sorted(name for name, _ in entries if name.startswith("False") and name.endswith(".agda"))
        check(len(neg_files) == 18, f"Expected 18 Agda negatives, got {len(neg_files)}")

        pos_passed = 0
        neg_passed = 0
        mut_passed = 0

        with tempfile.TemporaryDirectory(prefix="pw-w10-agda-") as td:
            raw_td = P(td)
            res_td = raw_td.resolve()
            for name, h in entries:
                dst = res_td / name
                shutil.copy2(AGDA_SRC / name, dst)
                check(sha256_file(dst) == h, f"Copy hash mismatch on {name}")

            lines.append(f"=== POSITIVE MODULES ({len(pos_mods)} expected, --safe --without-K) ===")
            for mod in pos_mods:
                t0 = utc_now()
                p = subprocess.run([AGDA_BIN, "--safe", "--without-K", "-i", str(res_td), str(res_td / mod)], cwd=str(res_td), capture_output=True, text=True, timeout=180)
                t1 = utc_now()
                out = clean_paths((p.stdout + p.stderr).strip(), raw_td, res_td)
                lines.append(f"[POS] {mod} | cmd: agda --safe --without-K -i . {mod} | start={t0} end={t1} exit={p.returncode}")
                if out:
                    for l in out.splitlines():
                        lines.append("    " + l)
                check(p.returncode == 0, f"Agda positive failed on {mod}: rc={p.returncode}\n{out}")
                check("warning" not in out.lower() and "postulate" not in out.lower(), f"Agda warning/postulate on {mod}:\n{out}")
                pos_passed += 1

            lines.append("")
            lines.append(f"=== NEGATIVE CONTROLS ({len(neg_files)} expected) ===")
            for nf in neg_files:
                t0 = utc_now()
                p = subprocess.run([AGDA_BIN, "--safe", "--without-K", "-i", str(res_td), str(res_td / nf)], cwd=str(res_td), capture_output=True, text=True, timeout=180)
                t1 = utc_now()
                out = clean_paths((p.stdout + p.stderr).strip(), raw_td, res_td)
                lines.append(f"[NEG] {nf} | cmd: agda --safe --without-K -i . {nf} | start={t0} end={t1} exit={p.returncode}")
                for l in out.splitlines():
                    lines.append("    " + l)
                check(p.returncode == 42, f"Agda negative did not fail with rc=42 on {nf}: rc={p.returncode}\n{out}")
                neg_passed += 1

            lines.append("")
            lines.append("=== MUTATION ACCEPTANCE (3 PROJECTED-GATE LOCAL-COPY MUTANTS: Valid, CommitVotesBacked, C.backing cert membership) ===")
            for mname, msrc in AGDA_MUTANTS.items():
                mp = res_td / mname
                mp.write_text(msrc, encoding="utf-8")
                saved_mp = MUT_DIR / mname
                saved_mp.write_text(msrc, encoding="utf-8")
                msha = sha256_file(saved_mp)
                t0 = utc_now()
                p = subprocess.run([AGDA_BIN, "--safe", "--without-K", "-i", str(res_td), str(mp)], cwd=str(res_td), capture_output=True, text=True, timeout=180)
                t1 = utc_now()
                out = clean_paths((p.stdout + p.stderr).strip(), raw_td, res_td)
                lines.append(f"[MUTANT_COMPILED] {mname} | sha256={msha} | cmd: agda --safe --without-K -i . {mname} | start={t0} end={t1} exit={p.returncode}")
                if out:
                    for l in out.splitlines():
                        lines.append("    " + l)
                check(p.returncode == 0, f"Agda mutant failed on {mname}: rc={p.returncode}\n{out}")
                mut_passed += 1

        mf_post, _ = verify_manifest(AGDA_SRC)
        check(mf_pre == mf_post, f"Agda manifest changed pre->post: {mf_pre} != {mf_post}")
        check(pos_passed == len(pos_mods) and neg_passed == len(neg_files) and mut_passed == len(AGDA_MUTANTS), "Agda count mismatch")
        lines.append("")
        lines.append(f"manifest_sha256_post: {mf_post} (MATCH_PRE_POST={mf_pre == mf_post})")
        lines.append(f"suite_end_utc: {utc_now()}")
        lines.append(
            f"VERDICT: PASS ({pos_passed}/{len(pos_mods)} positives --safe --without-K 0 warnings 0 postulates, {neg_passed}/{len(neg_files)} negative controls exit 42, {mut_passed}/{len(AGDA_MUTANTS)} projected-gate mutants compiled)"
        )
        atomic_write(out_file, "\n".join(lines) + "\n")
        print(f"AGDA_PASS pos={pos_passed} neg={neg_passed} mutants={mut_passed} sha256={sha256_file(out_file)}")
    except Exception as exc:
        lines.append(f"runner_exception: {type(exc).__name__}: {exc}")
        lines.append(f"suite_end_utc: {utc_now()}")
        lines.append(f"VERDICT: FAIL ({type(exc).__name__}: {exc})")
        atomic_write(out_file, "\n".join(lines) + "\n")
        raise


if __name__ == "__main__":
    lean_err = None
    try:
        run_lean()
    except Exception as exc:
        lean_err = exc
    run_agda()
    if lean_err is not None:
        raise lean_err
