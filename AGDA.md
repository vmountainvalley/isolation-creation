# Independent Agda arithmetic counterparts

**26/26 mapped statements type-checked locally on December 26, 2026, using native arm64 Agda 2.9.0 and standard library 2.4.1.** The intentionally false elementary equality was rejected with UnequalTerms. Independent human review and formal cross-language equivalence are not established.

## Files and correspondence

The 11 original Agda modules are included byte-for-byte from the prior screened mathematics evidence archive (SHA-256 3adadb77745603d10a53e118ab16658e4c86226d9ddc53b4d73c5a3ebb84f7c0). AllChecks imports Smoke and the eight mathematical modules; it deliberately excludes FalseSmoke. The correspondence map covers 26 Lean names exactly once. The map preserves its original historical PASS / independent semantic review NOT_RUN labels.

A source-level AI comparison confirms the same numeric expressions, natural-number domains and premises for the 11 threshold and nine allocation propositions: paired implications represent equivalence, products represent conjunction, and natural subtraction is truncated. In the six toy conservation propositions the seven abstract buckets and nine admitted move forms, preconditions, fixed initial values and inductive trace agree in mathematical content; Agda represents the relations as types rather than Lean Prop. This is a source interpretation, not a machine proof of cross-language equivalence or independent human acceptance. No new protocol or real ledger is proved.

## Reproduce

Install trusted Agda 2.9.0 and obtain the standard library 2.4.1 using the official release pages. The executable and external library are not included here.

- [Agda v2.9.0](https://github.com/agda/agda/releases/tag/v2.9.0)
- [Agda standard library v2.4.1](https://github.com/agda/agda-stdlib/releases/tag/v2.4.1)
- [Agda safe checking](https://agda.readthedocs.io/en/stable/language/safe-agda.html)

Set AGDA to the verified executable and STDLIB to the standard library's absolute src directory. Run from a fresh copy of exactly this repository's source.

```sh
"$AGDA" --version
"$AGDA" --safe --no-default-libraries -i . -i "$STDLIB" AllChecks.agda
"$AGDA" --safe --no-default-libraries -i . FalseSmoke.agda
```

Expected: combined check exit 0; false equation exits nonzero with UnequalTerms. The second line permits compiler-generated interface caches in the scratch source/library tree. Both checks used safe mode and no default libraries.

The December 26 run began with freshly extracted original source and standard library and zero pre-existing .agdai files in those two trees. The first no-write, ignore-interface attempt was interrupted for inefficiency (exit 130; no result). The successor allowed scratch interfaces and completed successfully. Agda warned that the requested data directory did not exist and used its existing default tool data directory; the run is not a hermetically isolated toolchain qualification. The intentional negative returned exit 42 with the expected mismatch (5 versus 6).

See [the normalized check receipt](AGDA-REPLAY-RECEIPT.md). Raw paths are replaced by labels in the public display log. SHA-256 values identify exact prior downloaded inputs; a hash alone is not a signature or a production supply-chain guarantee.

This is mathematical research, not implementation of Pactbraid, binding voting, cryptography, consensus, or a monetary system.
