# 🩺 insigoo-sia · Social Impact Assessment Framework for Charitable Projects (open edition)

> L1 is the "check-up": does your logic hold?
> L2 is the "lab report": can your outcomes be measured, and how strong is your evidence?
> L3 is the "valuation": what are these changes worth?
> The D-line is the "credit check": is this organisation worth trusting with the money?

**Version**: v3.5.0 (2026-12-03)  |  **Licence**: MIT  |  **Author**: insigoo (因思阁 · 广州市因思阁咨询有限公司, Guangzhou, China)
**Repository**: github.com/insigoo/insigoo-sia-open  |  **Contact**: insigoo@insigoo.cn
**Open principles**: free of charge in full, no paid tier, runs offline; this repository is the only distribution channel.

This is an English summary. The complete documentation is in Chinese: [README.md](README.md). Evidence for the DPG Standard is in [`dpg/`](dpg/README.md).

## What it is

insigoo-sia is a skill package for AI assistants. It turns the insigoo SIA social impact assessment framework into a procedure that an AI assistant can run. Give it a project proposal or the material of a project in progress, and it produces a diagnostic report with prioritised recommendations, like a doctor's check-up.

Since v3.2.0 the project has had no paid tier. All layers are open under the MIT licence, run offline and have no per-use charge. Earlier paid product lines have been retired, and this repository is the only edition.

### What has been validated

The table below reports every validation we have run, including those that did not pass.

| Validation | Result |
|---|---|
| 100 projects on a Chinese crowdfunding platform, L1 batch check | Mean 4.97 out of 10; 21% reached the "prioritise" band. Report, per-project evidence and re-computation script are published: [sia-100-report](https://github.com/insigoo/sia-100-report) |
| 3 real projects, L2 end to end | The L1 → L2 → L3 path ran in full. One de-identified case is published: `references/l3/case-study-rural-water.md` |
| 200 projects, rubric calibration | Agreement between two independent assessors on a 20-project sample was 79%. After tightening the rubric it was 89%, below the 90% threshold |
| 200 projects, full double assessment with third-party arbitration | 2,000 symbols (200 × 10). Agreement was **84.15%** (1,683/2,000), judged REVIEW and below the 90% threshold. Scores are kept as an internal methodological record and are **not used for ranking**; `publishable=false` |
| v3.4.0: seven changes to the rubric (2026-11-19) | Written after the full re-assessment and a review of 30 projects. Historical scores were not changed |
| Validation on a held-out set (2026-11-20) | Four tests: 1 passed, 3 did not. After rebuilding the answer set, the decision-table test passed at 92.50% on a new 60-project set, with limits. Other tests are still open. The reliability figure remains 84.15% (REVIEW) |
| v3.5.0: optional signal-based mode (2026-12-03) | Assessors mark only whether a literal signal is present, and a script computes the rating. On a 30-project validation set: 95.35% signal agreement, 90.00% symbol agreement, 0 residual disagreement. Judged **PASS (limited sample)**. Old and new ratings cannot be converted into each other. 84.15% REVIEW and `publishable=false` are unchanged |

Details of every step are in [`CHANGELOG.md`](CHANGELOG.md).

## The layers

| Layer | Question it answers | Status | Open |
|---|---|---|---|
| **L1 logic check** | Does the logic hold? | Stable (tested on 100 and 200 projects) | Yes, in full |
| **L2 indicator scoring** | Can outcomes be measured? How strong is the evidence? | Stable | Yes, in full |
| **L3 social value assessment** | What are the changes worth? | Draft method (v0.3, one end-to-end case) | Yes, in full |
| **D-line organisational assessment** | Is the organisation behind the project trustworthy? | Specification final | Yes, in full |

The D-line runs in parallel with L1–L3. The L layers assess the design of the intervention; the D-line assesses the organisation. L3 is a draft method and not an industry standard: only one end-to-end case exists. We state its maturity plainly rather than call it a standard.

**L2 scoring.** Total = D1 outcome indicator quality (25) + D2 evidence strength (30) + D3 data coverage of the causal chain (25) + D4 credibility of measurement methods (20). Evidence is graded from A (independent causal verification) to E (no valid evidence). If the evidence is grade E, the result cannot be above L2-C.

**L3 draft.** A monetisation track for projects at L2-A that reports SROI as a range after counterfactual adjustment, and a narrative track for other projects. Read `references/l3/l3-redline-double-deduction.md` before using it: most SROI figures published by professional institutions already include counterfactual adjustment, and adjusting them a second time understates the result.

## How to use it

1. Place this folder in the skills directory of your AI assistant (for WorkBuddy: `~/.workbuddy/skills/`; other assistants have their own conventions), or paste the files into a conversation with an AI assistant.
2. Ask for an assessment. L1: "check this project" or "run the quick check on these 5 proposals". L2: "assess this project in depth". D-line: "assess the organisation".
3. L2 has a gate: the project must pass L1 first (a quick check of at least 6, a full check at the foundation stage or above, or a quick check of 3–5.5 with Q3, Q4 and Q7 all met). If it does not, L2 returns the project to L1.
4. For a PDF report, `scripts/sia-to-pdf.py` converts the HTML template. This is optional and needs Playwright and Chromium.

The tool runs offline and does not depend on any external service. It needs an AI assistant with a large language model. No model or vendor is written into the package; see [`dpg/platform-independence.md`](dpg/platform-independence.md).

## Contents

- `SKILL.md`: the complete procedure (L1, L2, D-line and all rules), v3.5.0
- `references/`: scoring rubrics, five reference indicator sets (medical assistance, nature conservation, education, rural development and poverty relief, elderly care), D-line documents, report templates and the L3 material
- `references/l2-scoring-machine-readable.json`, `references/d-line-scoring-machine-readable.json`: scoring tables in JSON
- `scripts/sia-to-pdf.py`: HTML to PDF
- `templates/sia-report.html`: L1 report template
- `server/`: public assets of the optional server component (calculation kernel, interface specification, environment variable template)
- [`dpg/`](dpg/README.md): evidence for the nine indicators of the DPG Standard
- [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md), [`CONTRIBUTING.md`](CONTRIBUTING.md): rules for participation

## Optional server component

The skill works fully on its own. Users who want to compare a project with an existing project database can connect it to a database of their own through a `sia-kb` MCP server or a REST API. The interface is specified in [`server/README.md`](server/README.md). Without it, only the comparison with an existing database is unavailable; the assessment itself is complete.

The full source of the maintainers' own production server is not yet published because it contains credentials and internal network addresses that have not been removed. The published part is safe to share: the calculation kernel, the interface specification and a template without real values.

## Limits of use

- insigoo-sia is a **developmental evaluation tool**. It is not an audit tool and must not be used for financial, compliance or accountability audits.
- Outputs are **AI-assisted drafts**. Important funding decisions need human due diligence and expert judgement.
- The quality of an assessment depends on the model that runs it. We do not recommend using scores to rank projects.
- L3 monetisation is not recommended below L2-A.

## Open scope

| Category | Content |
|---|---|
| Open | L1 and L2 (scoring anchors, evidence grading, benchmark cases, five indicator sets, machine-readable scoring tables); the L3 draft and its reference implementation; the D-line scorecard; report templates; the public `server/` assets |
| Not distributed | Raw data of 223 projects collected from public project pages. Only de-identified aggregate statistics are cited. See [`NOTICE.md`](NOTICE.md) section 2 |
| Not published | Internal documents that contain third-party names and revenue-sharing terms |
| Not yet published | The full production server source, until credentials have been removed |

## Cite

> 因思阁(insigoo). 《公益项目社会影响力评估框架 SIA v3.5.0：L1 逻辑自洽 + L2 指标量化 + L3 社会价值评估 + D 线主体评估》[EB/OL]. github.com/insigoo/insigoo-sia-open, 2026. MIT License.

## Contribute

Fork, open an issue or send a pull request. If you change a scoring anchor or add an indicator set, state the evidence in the pull request: the sample and the cases the change is based on. Every anchor in this framework should have a tested source. Please read [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) first.

## Digital public goods

insigoo-sia is not listed in the DPG Registry. We are preparing a nomination and do not claim DPG status unless the nomination is approved. The evidence for the DPG Standard is in [`dpg/`](dpg/README.md).
