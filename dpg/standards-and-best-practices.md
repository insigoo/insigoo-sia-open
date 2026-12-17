# Standards and best practices

insigoo-sia follows the standards, methods and principles listed below. Where a standard has an official page, a link is given.

## Evaluation methods

| Standard or method | How insigoo-sia uses it | Where |
|---|---|---|
| **OECD-DAC evaluation criteria** (relevance, coherence, effectiveness, efficiency, impact, sustainability). [OECD](https://www.oecd.org/en/topics/sub-issues/development-co-operation-directive-dac-evaluation-criteria.html) | Module C of the L1 check asks three light questions on relevance, effectiveness and sustainability | [`SKILL.md`](../SKILL.md), "模块 C"; [`references/l3/REFERENCES.md`](../references/l3/REFERENCES.md) |
| **Principles of Social Value and Social Return on Investment (SROI)**, Social Value International. [Social Value International](https://www.socialvalueint.org/) | The L3 draft applies the four counterfactual adjustments (deadweight, attribution, displacement, drop-off) and the valuation approaches of SROI. The method is attributed in `NOTICE.md` and in the references | [`references/l3/l3-design-draft.md`](../references/l3/l3-design-draft.md), [`references/l3/REFERENCES.md`](../references/l3/REFERENCES.md) |
| **Theory of Change** | Step 2 of the L1 check rebuilds the project's theory of change (inputs, activities, outputs, outcomes, impact) and uses it to locate broken links and unstated assumptions | [`SKILL.md`](../SKILL.md), "Step 2" |
| **Results chain and outcome versus output indicators** | The L2 scoring rubric scores whether indicators measure outcomes, how strong the evidence is, how much of the causal chain has data and how the data was measured | [`references/l2-scoring-rubrics.md`](../references/l2-scoring-rubrics.md) |
| **Feedback and response mechanisms**, as described in the MEAL DPro guide for NGOs | Module B checks for a feedback channel, a grievance mechanism, a response time commitment and beneficiary participation in decisions | [`SKILL.md`](../SKILL.md), "模块 B" |
| **Know-your-customer and know-your-business checks** (integrity checks of organisations) | The D-line assesses the organisation behind a project. Its adverse media rules follow a practice that is common in integrity screening: the tool lists what it finds and a person decides | [`references/d0-kyc-fields.md`](../references/d0-kyc-fields.md), [`references/d1-kyb-dimensions.md`](../references/d1-kyb-dimensions.md) |
| **The Sustainable Development Goals** (17 goals, 169 targets). [United Nations](https://www.un.org/sustainabledevelopment/) | Module A maps each project to SDG goals and, where traceable, to targets. It allows only the wording "contributes to" | [`SKILL.md`](../SKILL.md), "模块 A"; [`sdg-relevance.md`](sdg-relevance.md) |

The layer structure of insigoo-sia (L1, L2, L3 and the D-line), its scoring anchors, its evidence grading and its red-line rules were developed by insigoo. They are listed as insigoo's own work in `NOTICE.md` section 5.

## Principles of the tool

The L1 check must follow seven principles, stated in [`SKILL.md`](../SKILL.md):

1. Beneficiary-centred: assess from the perspective of beneficiaries, not only of funders or implementers.
2. Logical consistency: objectives, methods and actions must fit together.
3. Evidence-based: every outcome claim needs evidence or a stated assumption.
4. Measured quantification: do not force numbers on what cannot be quantified.
5. Honest attribution: distinguish contribution from attribution.
6. Transparent and reproducible: methods, data sources and assumptions are disclosed.
7. Continuous improvement: evaluation is a learning tool, not a judging tool.

## Engineering and publishing practices

| Practice | Use in this repository |
|---|---|
| Open-source licence | MIT, in [`LICENSE`](../LICENSE) |
| Versioning and change log | Every change is recorded in [`CHANGELOG.md`](../CHANGELOG.md), including validation results that did not pass. The version is stated in `SKILL.md` and in both README files |
| Separation of rules and computation | Scoring tables are published in machine-readable JSON as well as in prose: [`l2-scoring-machine-readable.json`](../references/l2-scoring-machine-readable.json), [`d-line-scoring-machine-readable.json`](../references/d-line-scoring-machine-readable.json) |
| Reproducible research | The two public studies publish their aggregate data and a script that reproduces every figure: [sia-100-report](https://github.com/insigoo/sia-100-report), [sia-200-report](https://github.com/insigoo/sia-200-report) |
| Open formats | Markdown, JSON, HTML. No proprietary format is required |
| Open interface protocol | The optional server uses the [Model Context Protocol](https://modelcontextprotocol.io), an open protocol, and a plain REST API |
| Code of conduct for the community | [`CODE_OF_CONDUCT.md`](../CODE_OF_CONDUCT.md) |
| Contribution rules | [`CONTRIBUTING.md`](../CONTRIBUTING.md): changes to scoring anchors need a traceable case; no personal data in contributions; no credentials in contributions; sign-off on every commit |
| De-identification before publication | Project names, organisation names, amounts, locations and years removed from the published case study; aggregate statistics only in the published studies |
