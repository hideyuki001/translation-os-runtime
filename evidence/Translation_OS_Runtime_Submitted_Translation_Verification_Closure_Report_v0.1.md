# Translation OS Runtime — Submitted Translation Verification v0.1

## Independent Conformance Closure Report

**Audit classification:** Independent conformance, integrity, provenance, determinism, replay, and authority-boundary audit  
**Audit date:** 2026-08-12  
**Audited release:** `translation-os-runtime-submitted-verification-v0.1.zip`  
**Certification status:** Experimental Reference Profile — Not Yet Certified

## 1. Closure verdict

```text
Independent Conformance Closure audit:
HOLD

Formal Closure:
NOT DECLARED
```

One Closure-blocking implementation defect was independently reproduced. The public production composition boundary accepts caller-selected Runtime and extension roots but does not bind their contents to the frozen authorities before loading their Schemas. A post-record modification to either authority tree was accepted, and a known-valid execution subsequently reached `COMPLETED` with RTIR-6.

The frozen release was not edited during this audit.

## 2. Frozen authorities

| Authority | Independently observed SHA-256 | Required SHA-256 | Result |
| --- | --- | --- | --- |
| Submitted Translation Verification Profile v0.1 | `03e015e9ebf4e516afaa2110a8fd99ac7b7f73107279df8f1cd411de0b278aec` | same | PASS |
| Submitted Translation Verification Implementation Plan v0.1 | `c4615545c91bc213d151aecb1e902c127cd433c935bc9f6ac9c548f64dce171e` | same | PASS |
| Frozen Stage 4B ZIP | `5201ba91224a8a62dc74b3322b5a32a14a41846fe669d1aa6e5bcf2dc2cb57bb` | same | PASS |
| Corrected STV release candidate | `7eccf48e64f4f4e2e9cfab22aac8d66c613825bdb0d7495db31c8b69f3b39cfd` | same | PASS |

Authority order used by this audit was the frozen STV Profile, frozen STV Plan, frozen Stage 4B, fresh extracted corrected implementation, and independent observed evidence. The existing Implementation Report was treated only as implementer evidence.

## 3. Release identity and fresh extraction

The submitted corrected ZIP was read directly, validated before extraction, and extracted to a newly created audit root. The implementer's working tree was not used as the audited implementation source.

| Property | Observed result |
| --- | --- |
| ZIP SHA-256 | `7eccf48e64f4f4e2e9cfab22aac8d66c613825bdb0d7495db31c8b69f3b39cfd` |
| Size | 141,532 bytes |
| Regular files | 57 |
| Root prefix | exactly `translation-os-runtime-submitted-verification/` |
| Duplicate members | 0 |
| Unsafe or absolute members | 0 |
| `ZipFile.testzip()` | PASS / `None` |
| External Implementation Report inside ZIP | no |
| Fresh extraction | PASS |

## 4. Frozen Stage 4B protected tree

The independently hashed Stage 4B ZIP was extracted into the audit root. Its full tree was compared against the STV release's protected manifest.

```text
protected paths = 253
byte-exact paths = 253
changed paths = 0
missing paths = 0
added paths = 0
```

Frozen Stage 4B source and release bytes were not modified.

## 5. Inherited non-regression

| Suite | Independently reproduced result |
| --- | ---: |
| Inherited Stage 4A | 692 PASS |
| Inherited Stage 4B | 176 PASS |
| Inherited total | 868 PASS |
| Corrected STV extension | 223 PASS |
| Combined frozen + extension | 1091 PASS |

For the official suites:

```text
failure = 0
skip = 0
xfail = 0
```

Inherited collection was performed before and after extension loading. Both collections contained exactly 868 identical Node IDs. A separate before/after process snapshot produced the same SHA-256 for the ordered base, Stage 3B, Stage 4A, and Stage 4B rule/code registries, all 15 Runtime states, and all five Kernel decisions.

Observed frozen registry counts remained:

| Registry | Rules | Failure codes |
| --- | ---: | ---: |
| Base | 31 | 30 |
| Stage 3B | 53 | 49 |
| Stage 4A | 77 | 73 |
| Stage 4B | 95 | 91 |

## 6. Public authority-boundary inspection

The package exports the coordinator, immutable Artifact/result types, constants, and separate STV registry data. `SubmittedVerificationCoordinator.verify()` accepts only source text, target text, domain, purpose, execution ID, and host review policy. Analysis-provider injection previously addressed by CLOSURE-01 is no longer exposed through `verify()` or the coordinator constructor.

However, the exported coordinator constructor remains:

```python
SubmittedVerificationCoordinator(
    *,
    frozen_root: Path,
    extension_root: Path,
    kernel_adapter: KernelAdapter | None = None,
)
```

`frozen_root` and `extension_root` are passed directly into `SubmittedVerificationSchemaCatalog`. Constructor execution performs Draft 2020-12 meta-validation but does not verify that either root is the frozen release authority before loading its contracts. Consequently, caller-selected local content becomes the effective Schema catalog.

### Independent reproduction A — modified frozen Runtime contract

1. A clean copy of the 253-file frozen Stage 4B root was created.
2. `schemas/rtir/rtir-0-0.1.json` was modified by adding a valid JSON Schema `$comment`.
3. Its SHA changed from `0838e70d14a70bf140cbdde03e5505acc5d0b768e79f6e8cadf4a032718aeabf` to `04dca7c94328fa0643a58744294c69897066f4697e392aa01ad50a8f3410422b`.
4. The modified root was passed to the public coordinator.

Observed:

```text
modified_contract_schema_accepted = true
disposition = ELIGIBLE_FOR_COMPLETION
final RuntimeState = COMPLETED
RTIR-6 present = true
```

### Independent reproduction B — modified extension contract

1. A clean copy of the freshly extracted STV extension was created.
2. `schemas/submitted_verification/submitted-translation-input-0.1.json` was modified by adding a valid `$comment`.
3. Its SHA changed from `45ff7520af1811bc62b9acf8685cf92ea72b028d23f13eea8fdc8855d4b1f1f7` to `e8cc618c5995d2ce6f100eb794b6e51072cdca1a587441d87590a9c5c3bb738c`.
4. The modified extension root was passed to the public coordinator.

Observed:

```text
modified_extension_schema_accepted = true
disposition = ELIGIBLE_FOR_COMPLETION
final RuntimeState = COMPLETED
RTIR-6 present = true
```

These results conflict with Profile §2, which requires frozen Stage 4B identity verification before Runtime contracts are loaded, and with the public authority rule that a caller-owned registry must not become verification authority.

## 7. Canonical analysis resource

The canonical resource was read independently from the fresh extraction as one byte buffer. Its raw hash was computed from those bytes, those same bytes were strict UTF-8 decoded and parsed, and an independently implemented canonical semantic hash was calculated.

| Property | Independently observed result |
| --- | --- |
| Resource | `src/translation_os_runtime_submitted_verification/resources/analysis/golden-k-r-v0.1.json` |
| Authorized JSON resources in directory | exactly 1 |
| Component ID | `translation-os-submitted-analysis-fixture` |
| Component version | `0.1` |
| Raw SHA-256 | `95e4abad90ca29d04752bdb8c1f95e29d5ea95d7792f8c34724d0c435874213b` |
| Semantic content hash | `a42e9fed154ab8cb3af396813d5d0e9dc57f09934b3ec9b2638bc12451d90f0c` |
| Resource selection | exact static path; no fallback |
| Single-buffer loading | PASS |

Classification: **NON-ISSUE**. The loader already uses the deterministic safe sequence; no resource-loading defect was found.

## 8. Canonical fixture-to-proposal identity

Closure-only code independently reconstructed complete proposal semantics from the literal K–R resource cases rather than calling production expected-value helpers. Equality was verified over source/target elements, IDs, types, exact spans, links, relations, uncertainties, scalar records, snapshot bindings, and the fixed provider component reference.

```text
K–R full proposal identity = PASS
changed/rehashed relation = rejected
changed/rehashed semantic element = rejected
Golden L false-completion root = rejected
```

The rehashed changes were rejected against the canonical semantic root, not accepted merely because their local hashes were self-consistent.

## 9. Whole-structure absence conformance

Golden M was reconstructed as a Schema-valid alternate proposal that gave the originally missing source element a non-null target realization and moved `ZERO_REALIZATION` to an alternate link. The proposal was locally rebuilt and rehashed.

Observed result: rejected at canonical proposal semantic-root validation before target admission. No RTIR-6 was produced. This was a fixture-conformance test and did not introduce arbitrary raw-text semantic inference.

## 10. RTIR-3 / RTIR-4 / RTIR-5 mapping

For K–R, the independent checks confirmed:

- exact RTIR-0 through RTIR-5 representation order;
- exact parent hashes and execution lineage;
- target snapshot preservation without normalization or rewriting;
- `RTIR-5.payload.draft_text` equals the exact submitted target;
- ordered segments concatenate to the exact submitted target;
- `introduced_decisions == 0`;
- a segment seam inside a semantic target element is rejected;
- unrepresented ambiguity cannot silently select a mapping.

Result: PASS for the frozen release candidate. This result does not cure the root-authority defect in §6.

## 11. Rule execution composition

K–R outcomes each contained the exact ordered keys of the frozen 53-rule `STAGE3B_VALIDATION_RULES`, once each, followed by exact `VAL-STV-001..016` order, once each. No fixture value directly supplied public disposition, completion, or Kernel outcome.

```text
inherited rules = 53 exact / unique / ordered
STV rules = 16 exact / unique / ordered
```

## 12. Independent Golden K–T oracle

A literal Closure-only K–R oracle was authored without reading production results. S and T were then checked through the frozen Profile conditions and the freshly executed official/negative tests.

| Golden | Independently confirmed authoritative result |
| --- | --- |
| K | `ELIGIBLE_FOR_COMPLETION`; `COMPLETED`; RTIR-6 present |
| L | `TRANSLATION_REJECTED`; `VAL-MOD-001`; `F-MOD-STRENGTHENING`; RTIR-6 absent |
| M | omission rejection; `VAL-SEM-004`; RTIR-6 absent |
| N | addition rejection; `VAL-SEM-002`; RTIR-6 absent |
| O | polarity rejection; `VAL-POL-001`; RTIR-6 absent |
| P | participant rejection; `VAL-STR-001`; RTIR-6 absent |
| Q | lawful bounded `REVIEW_REQUIRED`; no completion |
| R | definite scalar rejection; `VAL-STV-011`; `F-STV-SCALAR-VALUE-DRIFT`; RTIR-6 absent |
| S | malformed/foreign/stale evidence rejected before target admission |
| T | deterministic canonical replay PASS; integrity mismatch rejected |

Golden semantics result: PASS, subject to the separate Closure blocker.

## 13. Scalar conformance

Golden R preserved the authoritative interpretation of `15%` versus `50％` as definite scalar value drift:

```text
VAL-STV-011 = FAIL
F-STV-SCALAR-VALUE-DRIFT
disposition = TRANSLATION_REJECTED
RTIR-6 = absent
```

A changed/rehashed proposal cannot substitute an ambiguity-style scalar interpretation because canonical proposal equality is checked first. Result: PASS.

## 14. EvidenceProjection identity

The fresh suite reproduced `T-PROJ-SWAP-01`: swapping evidence identities between two individually Schema-valid findings is rejected by exact finding-to-origin comparison. Source/target element IDs, evidence refs, rule ID, and failure code are compared, rather than only rule count or finding count.

Result: PASS for the tested candidate.

## 15. Kernel binding

Fresh execution reproduced exact Schema validation, request/response binding, no-state-change admission, and normal state transition gates. `T-KERNEL-SPLICE-01` rejected a genuine Kernel response from a different execution during replay. State/history did not advance through an unauthorized admission.

Result: PASS for execution binding. The coordinator's public optional Kernel-adapter seam remains a trusted-composition surface and should be reviewed together with the root-authority correction; it did not produce the confirmed false-authority reproduction in this audit.

## 16. Review binding

`T-REVIEW-CROSS-01` rejected a valid-looking response from E1 when reused for distinct execution E2, even where visible review text could match. Exact execution, request ID, and target snapshot hash are required.

Result: PASS.

## 17. Replay canonical root and recomputation

Replay loads and verifies the packaged authority, resolves the exact snapshot pair, reconstructs canonical expected proposal semantics without invoking the provider, compares recorded proposal equality, rebuilds target RTIR, reruns inherited and STV rules, validates projection, Kernel evidence, diagnostics, budgets, lifecycle, final boundary, and RTIR-6 topology.

The following self-consistent/rehashed alternate histories were rejected:

- changed proposal relation;
- changed semantic element;
- Golden L alternate completion;
- projection identity swap;
- Kernel decision splice;
- modified budgets/lifecycle/diagnostics covered by the 223-test suite.

Result: PASS for canonical-root recomputation.

## 18. Replay generality

Closure-only tests repeated canonical-root changes for structurally different Golden M and Golden O in addition to Golden L. All were rejected as replay/canonical mismatches. Source inspection found no Golden-L-specific correctness branch.

Result: PASS.

## 19. Unknown-pair fail-closed boundary

Independent checks covered source-only edits, target-only edits, appended whitespace, edited submitted translation, normalization-distinct text, correct-source/wrong-target key, wrong-source/correct-target key, uppercase hash, truncated hash, and hash prefix.

Observed behavior:

```text
disposition = TERMINATE_NOT_VERIFIED
proposal = absent
target RTIR-3/4/5 = absent
projection = absent
RTIR-6 = absent
final RuntimeState = TERMINATED
```

Nonexact hash keys did not match the canonical lookup. Result: PASS.

## 20. Static scope review

Fresh extracted extension production code was inspected for imports and executable calls. The audit found no external LLM, provider SDK, network client, credential loader, endpoint, retry, fallback, ranking, multiple proposal, model-as-judge, arbitrary callback, dynamic provider discovery, `eval`, `exec`, arbitrary dynamic import, numeric quality score, numeric ΔS, or private-chain-of-thought authority.

Result: PASS for the checked static scope.

## 21. Replay zero-call counters

Recorded replay of K, L, M, and O independently returned:

```text
network calls = 0
credential lookups = 0
provider invocations = 0
analysis-provider invocations = 0
```

Result: PASS.

## 22. Closure-only tests

In addition to the official 223 implementation tests, 45 independently authored Closure-only tests ran outside the release tree:

```text
45 passed
failure = 0
skip = 0
xfail = 0
```

They covered independent canonical hashing/reconstruction, public API inspection, full K–R proposal identity, whole-structure absence, RTIR lineage/text preservation, exact 53+16 order, literal Golden oracle, scalar authority, non-L replay generality, replay zero-call counters, nonexact lookup keys, edited pairs, static scope, and inventory arithmetic. These tests do not change the official 223-test implementation count and are not included in the ZIP.

The authority-root reproduction in §6 is a separate failed Closure gate, not a passing implementation test.

## 23. Reproducible release

The canonical builder was independently run against two clean copies with intentionally different mtimes.

| Property | Observed result |
| --- | --- |
| Root A SHA-256 | `7eccf48e64f4f4e2e9cfab22aac8d66c613825bdb0d7495db31c8b69f3b39cfd` |
| Root B SHA-256 | `7eccf48e64f4f4e2e9cfab22aac8d66c613825bdb0d7495db31c8b69f3b39cfd` |
| Byte-identical A/B | PASS |
| Exact equality to submitted frozen ZIP | PASS |
| Entries | 57 / 57 |
| Canonical ordering | PASS |
| Fixed metadata and UTF-8 filename flags | PASS |
| `ZipFile.testzip()` | PASS / `None` |
| External Report excluded | PASS |

Release reproducibility result: PASS.

## 24. Inventory

| Inventory | Frozen Stage 4B | STV additive | Informative deployment view |
| --- | ---: | ---: | ---: |
| JSON Schemas | 41 | 6 | 47 |
| Major typed Artifacts | 16 | 6 | 22 |
| Validation rules | 95 | 16 | 111 |
| Failure codes | 91 | 16 | 107 |
| RuntimeStates | 15 | 0 | 15 |

The STV registry remains separate; no merge into the frozen Stage 4B registries was observed.

## 25. Finding classification

| Finding ID | Classification | Evidence and disposition |
| --- | --- | --- |
| `STV-CLOSURE-AUTH-001` | **CONFIRMED DEFECT** | Public coordinator accepts unverified caller-selected frozen and extension Schema roots. Modified contract files were accepted and Golden K completed with RTIR-6. Closure blocker. |
| `STV-CLOSURE-TEST-001` | **ADDITIONAL TEST ONLY** | 45 external Closure-only tests passed; they do not modify the 223 official count or release. |
| `STV-CLOSURE-CORR-001` | **ALREADY COVERED** | CLOSURE-01 canonical analysis-provider binding and CLOSURE-02 replay anchoring passed their release tests and independent samples. |
| `STV-CLOSURE-LOAD-001` | **NON-ISSUE** | Canonical resource already uses deterministic single-buffer local loading with raw and semantic hash verification. |
| `STV-CLOSURE-HARNESS-001` | **OBSERVATION** | An initial audit invocation omitted the required sibling Stage 4B ZIP, and an initial combined invocation used the wrong current directory for frozen relative-path tests. After correcting audit placement only, unchanged suites passed 223 and 1091. No release file was changed. |

No architecture ambiguity requires Stage 4C. The confirmed defect is within the additive STV composition/authority-verification boundary.

## 26. Smallest corrective action

The correction must remain inside the STV additive extension. Stage 3B, Stage 4A, Stage 4B, the frozen ZIP, inherited Schemas, validators, Kernel behavior, transport, and replay must remain unchanged.

Minimum required correction:

1. Before constructing `SubmittedVerificationSchemaCatalog` or loading any frozen contract, unconditionally validate the supplied Stage 4B root against the packaged 253-path protected manifest: exact relative paths, regular-file types, and SHA-256 values; reject every missing, added, changed, shadowed, or type-changed path.
2. Close `extension_root` as authority. Either resolve the six extension Schemas from release-pinned package resources or validate an exact closed six-file path/SHA inventory before catalog construction. Meta-validation alone is insufficient.
3. Ensure the Application-facing factory cannot bypass these checks or supply a caller-owned catalog/root as trusted authority. Any test-only composition seam must be private and absent from the public production path.
4. Add negative conformance tests for changed frozen Schema, changed extension Schema, extra/missing files, wrong root, and modified-but-meta-valid Schema. All must fail closed before source ingestion or RTIR construction.
5. Rerun 223 extension tests plus new corrective tests, inherited 868, combined total, full protected-tree verification, and two-root reproducible release. Produce a new ZIP SHA and an external corrective Implementation Report, then repeat independent Closure audit.

This correction does not require a new Schema, Artifact, RuntimeState, inherited rule, inherited failure code, or Stage 4C. A dedicated existing STV authority/configuration STOPLINE should be used according to the frozen Profile rather than inventing new Runtime semantics.

## 27. Residual limitations

Even after the blocker is corrected, v0.1 remains intentionally bounded:

- exact offline K–R fixture-backed semantic analysis only;
- unknown or edited pairs terminate not verified;
- no arbitrary unseen-text verification;
- no live analysis-provider support;
- no claim of general production translation verification;
- no certification beyond Experimental Reference Profile.

## 28. Final status

```text
Submitted Translation Verification implementation:
PASS (implementer and regression evidence)

Corrective functional/security validation:
PASS for CLOSURE-01 and CLOSURE-02; new authority-root blocker confirmed

Corrective release-contract validation:
PASS

Independent Conformance Closure audit:
HOLD

Submitted Translation Verification v0.1 Formal Closure:
NOT DECLARED

Frozen Stage 4B:
UNCHANGED

Stage 4C:
NOT REQUIRED / NOT DECLARED

Certification:
Experimental Reference Profile — Not Yet Certified

Application Layer:
APP-ODI-001 remains HOLD pending corrected STV Formal Closure
```
