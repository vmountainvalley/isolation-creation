# Agda local replay receipt — December 26, 2026

Native arm64 Agda 2.9.0; standard library 2.4.1. Exact original 26 counterparts.
Positive exit: 0. Intentional false equality exit: 42 (UnequalTerms: 5 is not 6).
Fresh source and standard-library trees had zero pre-existing interfaces. Cache writing confined to scratch source/library trees; Agda chose its existing default tool-data directory after a warning. Not hermetic.
Earlier no-write replay interrupted exit 130; never counted as successful.

## Input identifiers
Original Agda evidence ZIP: 3adadb77745603d10a53e118ab16658e4c86226d9ddc53b4d73c5a3ebb84f7c0
Native binary: 4c751755d5970b21e7db4c47e5b8d07b719b574c7eb426d9ea61eabb59afeddd
Official binary archive: 7865f46ce9eba13b2620405a59b2316ce38ec3b14a50a860546f45173a82d343
Stdlib v2.4.1 source archive: eab52969e7cf4a4f80e5beea756ee9aebc670fba4b11f4516abc9e35693db3f2 (local measurement)
Raw positive log SHA-256: 31d329436f3b551d037f5dec3dcb89dfd1c70c6ef1baeb9a1ef4e72ea1d2bffd
Raw negative log SHA-256: 407b0433ed0136b52d8d9aba04f60ea493c2d575fc1bf063ee53adb78e41e6e2

## Scope
26/26 unique Lean declaration names and 26 unique matching Agda module/declaration pairs; all typed source modules imported and observed in successful check. Original Agda and Lean proof source unchanged.
Formal cross-language equivalence and independent human review NOT ESTABLISHED. No app or runtime qualification.

## Mathematical source files
- `AllChecks.agda`: `15d93de312117871829c003ffacea3619c3f3f6cad26c5ef7780f1529936f7f7`
- `ArithmeticCore.agda`: `47491fdb81101b03db9bf7fca19e67b65dc5e9b4291603ec6bb83ffc9cd03f4b`
- `CeilingChecks.agda`: `9f4ef2a5b5b7c58e6b23527c4d0f79f7b71dce445e15127da2a4375f0c5f9a5f`
- `FalseSmoke.agda`: `9067da03c07ab940ef17e0790773c9724b12438a7175e95bdd8fedc9b14203ae`
- `GranularityCheck.agda`: `ed70d9ad520914389fc1b5677336a0b874d35841d005e79fcc197a654fbfa140`
- `OverlapArithmetic.agda`: `19bd78221591fc0d41ae72c572317a86ed5bbd2f2a6bdd47d6f5a7cc2b3bdffb`
- `RatioChecks.agda`: `4fd691862e97258fed80b54d436d295ed807619b60895266030ae9baa4b0ea39`
- `ScaleChecks.agda`: `b6aa50b9755f7f624a44deb09e6b0c8139d87f7509838588432e9a4a322831e4`
- `Smoke.agda`: `cd6569475faf942d786118e53d61be95f329708ccd84d30d8c021ba2b2234743`
- `ToyConservation.agda`: `29faf4da43409c4663572c4278acca317e0938cae730c884baa1b0399c9cc24d`
- `UniqueCheck.agda`: `470578157b8f158ddb28204dfeddd527b87fb7b3cc883623e0187afda50d0df0`

## Negative control (normalized diagnostic)

> Checking FalseSmoke (scratch/FalseSmoke.agda).
> UnequalTerms: 5 and 6 are not equal at type Nat.
> The expression refl cannot have type 2 + 3 ≡ 6.
