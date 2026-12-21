# Translation OS Runtime — Public Edition

**Powerful generators. Small, deterministic verifiers. Human authority.**

An experimental reference implementation demonstrating evidence-based translation verification, uncertainty preservation, and human decision authority.

Generation can be complex. Verification should be transparent, reproducible, and independently checkable.

## Relationship to the Translation OS specification

[Translation OS — Language-Agnostic Core](https://github.com/hideyuki001/translation-os) defines the broader [structure-first translation architecture](https://github.com/hideyuki001/translation-os/blob/hideyuki001/docs/architecture.md) and governance. This Public Edition is a runnable reference for a narrower task: verifying selected features of submitted translations against fixed, manually annotated English–Japanese examples.

The demo illustrates evidence traceability, explicit abstention, and the boundary between verifier output and human judgment. It does not implement the full six-phase pipeline, the Core API, or automatic translation or semantic extraction. The tests below apply to this public demo. The separate [historical engineering record](STATUS.md) retains the STV-CLOSURE-AUTH-001 HOLD; neither the historical results nor this demo's tests establish production readiness or Formal Closure.

## Try one small change

Keep the source fixed at **The beacon may relight.** Paste each translation in turn. Only eight exact synthetic English–Japanese pairs have manual annotations. The third translation illustrates the boundary.

| Translation | Decision | Why |
| --- | --- | --- |
| ビーコンは再点灯する可能性がある。 | PASS | Both selected spans express possibility. |
| ビーコンは再点灯する。 | REJECT | The translation asserts what the source leaves possible. |
| ビーコンがまた点灯するかもしれません。 | NOT VERIFIED | This plausible wording has no registered annotation. No quality judgment is made. |

For **HOLD**, enter **Mira told Victor that they were lost.** and **ミラはビクターに彼が道に迷ったと伝えた。** The source leaves “they” unresolved. A reviewer must decide whether context supports “彼”. The app does not record a human decision.

## Quick start

Use Linux, Git, uv and Python 3.13 or 3.12. For the published edition, clone the main branch below. For local candidate review, substitute the supplied Git bundle path for the URL. Installation may need network access. The verifier runs locally without a provider, model, API key or network service beyond loopback.

```sh
git clone --branch main https://github.com/hideyuki001/translation-os-runtime.git runtime
cd runtime
sha256sum -c SHA256SUMS
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m unittest -v
.venv/bin/python app.py
```

Open http://127.0.0.1:5000/ in a browser. Paste the exact source and translation above without surrounding spaces or quotation marks. Leave the selectors at their defaults and click **Verify translation**. Compare the displayed findings and expand **Technical evidence** for rule IDs and normalized values. Stop the local development server with Ctrl+C. For Python 3.12 use `3.12` in the venv command in a separate clone.

## What the verifier checks

1. **Generator–verifier separation.** Submit text from any source. No translation is generated. Exact matching selects the manual spans in [pairs.json](pairs.json). Domain and purpose have no effect.
2. **Evidence traceability.** [verifier.py](verifier.py) checks the annotation digest and compares values at runtime. The closed vocabulary interprets selected tokens, roles are assigned by hand, and percentages and dates are parsed from the spans. No automatic semantic extraction occurs. Offsets are zero-based Unicode code points with the end excluded. Missing counterparts are explicitly marked.
3. **Uncertainty preservation.** The modality rule compares possible and asserted readings. A known unresolved pronoun triggers human review. An unsupported pair or failed integrity check causes abstention.
4. **Human authority.** PASS means no issue within the displayed checks. REJECT indicates a material discrepancy. HOLD requests interpretation. NOT VERIFIED carries no quality decision. People retain final authority over use.

| Example | Scoped comparison |
| --- | --- |
| K, L | Modality |
| M, N | Missing and unsupported concepts via set differences |
| O | Polarity |
| P | Sender and recipient identities |
| Q | Unresolved reference and pronoun choice |
| R | Percentage and calendar date, evaluated separately |

Each pair exercises only its annotated features. Trusted annotations can be wrong. The digest detects changes to functional data, and cannot establish linguistic truth or authenticate a modified program. Neither general translation accuracy nor production suitability has been established.

## Browser examples

| K · PASS | L · REJECT |
| --- | --- |
| ![Possibility preserved](docs/screens/K.png) | ![Modality rule comparing may and 再点灯する](docs/screens/L.png) |
| **Q · HOLD** | **Unknown · NOT VERIFIED** |
| ![Human interpretation required](docs/screens/Q.png) | ![Unregistered pair](docs/screens/unknown.png) |

## Independent checks

Inspect [the tests](test_public.py) and rerun them locally. They vary labels, spans and values, check missing data and exercise the HTTP boundary. Counterfactuals call the comparator directly. The public endpoint always requires the pinned annotations. CI repeats checksums and tests on both Python versions. Test success, independent technical review and owner authorization are separate decisions.

## Scope and historical records

The [historical status](STATUS.md), [provenance](PROVENANCE.md), earlier design notes and reports in `evidence/` describe a separate engineering track. Its recorded STV-CLOSURE-AUTH-001 HOLD remains visible. Its counts, release plans and audit conclusions do not describe this demonstration. The Public Edition has its own [tests](test_public.py) and [workflow](.github/workflows/check.yml). No certification or production approval is implied.

## License

When published by the project owner under the [Apache License, Version 2.0](LICENSE), the Public Edition may be used for any purpose, including commercial use, modified and redistributed without a license fee, subject to that license. See [NOTICE](NOTICE) for attribution.

The grant covers only the following files in this edition, to the extent the contributors hold the relevant rights.

| Material | Files |
| --- | --- |
| Verifier and examples | `app.py`, `verifier.py`, `pairs.json` |
| Web interface | `static/index.html`, `static/app.css`, `static/app.js` |
| Demonstration images | `docs/screens/K.png`, `docs/screens/L.png`, `docs/screens/Q.png`, `docs/screens/unknown.png` |
| Tests and setup | `test_public.py`, `requirements.txt`, `.github/workflows/check.yml` |
| Documentation and checksums | `README.md`, `SHA256SUMS` |

The grant does not extend to the historical reports, earlier design documents, repository administration files, unpublished editions or separate research materials. A checksum entry does not license the referenced file. Dependencies and CI actions are obtained separately under their own terms.

For redistribution, follow Section 4 of the license, including providing a copy of the license, marking modified files and retaining applicable attribution and notice information.

## Author

Hideyuki Okabe<br>
Independent AI Evaluation & Translation QA Developer<br>
GitHub: [hideyuki001](https://github.com/hideyuki001)
