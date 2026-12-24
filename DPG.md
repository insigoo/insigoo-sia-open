# SIA Community 3.5.3 · Evidence for review

This inventory describes the shipped local software. It makes no claim of recognition, legal certification or measured SDG impact.

| Area | Inspect | Limits and next check |
| --- | --- | --- |
| 1 SDG relevance | METHOD.md and workbook/index.html support evidence review for accountable institutions and partnerships (SDGs 16 and 17). | Verify actual adoption with independent users. |
| 2 Open licensing | LICENSE (MIT), NOTICE.md and workbook/ licensing texts for PDF, CMaps and ZIP. | Keep third-party notices on redistribution. Verify dependency provenance on upgrades. |
| 3 Ownership | LICENSE identifies the copyright holder. NOTICE.md describes marks. | Source licence does not transfer marks or rights to project data. Confirm authorisation before nomination. |
| 4 Independence | start/serve.py binds loopback and uses Python standard library. workbook/work.js uses browser APIs. | Reproduce on a second operating system. Optional model and PDF tooling are separate. |
| 5 Documentation | README.md, README.en.md, METHOD.md, workbook/FORMAT.md. | Interface language is Chinese. Record non-author installation feedback. |
| 6 Data portability | workbook/blank.json and scripts/recompute.py allow export, import and recalculation. references contains scoring tables. | Preserve source files separately. Recalculation does not verify claims. |
| 7 Privacy | workbook/index.html blocks network connections via CSP. workbook/privacy.js and work.js provide review and explicit selection. | Verify authority, retention, downloads and deletion locally. Automatic masking is incomplete. |
| 8 Standards | UTF-8 JSON, HTML, SHA-256 manifest and structured method rubrics. | Document accessibility testing and additional browser coverage. |
| 9 Do no harm | Explicit uncertainty, dispute handling and separate execution evidence in workbook/work.js and references/d2-kyi-bridge.md. | No automatic funding or sanction decisions. Restrict access to local files. Record corrections and let affected parties respond. |

Report defects with version, platform, expected and actual outcome, and independently invented data only. Recheck privacy, link integrity and the fictional regression after each change. Keep sensitive incidents out of public reports.

## Optional consultation, 3.5.3 candidate 2

Consent and boundaries are in start/consult.html. start/consult.js masks selected text before sending it to the loopback service. The service uses an optional, preinstalled local model. start/consult.py checks evidence, time windows and privacy before exporting recommendations. Check generated text manually. Pattern checks can miss sensitive content or withhold safe actions. The model is not bundled. Its license and resource needs must be checked separately. The manual workbook does not depend on it. This candidate has no DPGA designation.

Cloud assessment is opt-in and sends extracted text to the selected provider. Retention and billing depend on that provider. Manual mode has no such dependency. See start/FULL-USAGE.md.
