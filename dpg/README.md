# Evidence index

See [the 3.5.2 distribution inventory](../DPG.md) for current scope. The following background covers method 3.5.0. No recognition is claimed. See [METHOD.md](../METHOD.md) for assessment procedures and [README.md](../README.md) for installation.

# Digital Public Goods (DPG) nomination evidence

This folder documents how **insigoo-sia** (this repository) maps to the nine indicators of the [DPG Standard](https://www.digitalpublicgoods.net/standard). It exists so that reviewers, and anyone else who is interested, can check each indicator against evidence in the repository.

> **Status.** insigoo-sia is **not** listed in the [DPG Registry](https://www.digitalpublicgoods.net/registry). We are preparing a nomination and we do not claim DPG status unless and until the application is approved. The rest of this repository is written in Chinese; this folder is in English so that it can be reviewed internationally.

## Method background

| Item | Value |
|---|---|
| Name | insigoo-sia (公益项目社会影响力评估框架) |
| Version in scope | v3.5.0 (2026-12-03) |
| Repository | <https://github.com/insigoo/insigoo-sia-open> |
| License | MIT, see [`LICENSE`](../LICENSE) and [`NOTICE.md`](../NOTICE.md) |
| Proposed type (under review) | Open software, including the [offline L1 prototype](../l1/README.md). Confirm scope before applying. MIT covers software. Separate open content nomination requires an eligible content licence and a rights review. |
| Languages | Chinese (methodology and instructions); English (this folder and [`README.en.md`](../README.en.md)) |
| Owner | 因思阁 insigoo (广州市因思阁咨询有限公司, Guangzhou, China) |
| Maintainer and authorised representative | 俞潮, insigoo@insigoo.cn |

## The problem

Charitable and public-interest projects are rarely short of good intentions. They are often short of a clear logic between what they do and what they change. Across two public samples drawn from Chinese crowdfunding platforms, the most common gaps were: no answer to "what would happen without this project", no channel for beneficiaries to take part or give feedback, and no evidence behind claimed results. See the [100-project quick check](https://github.com/insigoo/sia-100-report) and the [200-project study](https://github.com/insigoo/sia-200-report), both open and reproducible.

insigoo-sia turns evaluation practice into a step-by-step procedure that any AI assistant can run, so that small foundations, grassroots organisations and individual practitioners who cannot afford a professional evaluator can still examine a project proposal before funding it.

## How insigoo-sia maps to the nine indicators

| # | Indicator | Evidence | Where |
|---|---|---|---|
| 1 | SDG relevance | Contribution to SDG 17 (targets 17.16, 17.19) and SDG 16 (targets 16.6, 16.7) | [`sdg-relevance.md`](sdg-relevance.md) |
| 2 | Open licensing | MIT `LICENSE` in the repository root; the licence is named in the README header | [`LICENSE`](../LICENSE), [`README.en.md`](../README.en.md) |
| 3 | Clear ownership | Copyright line in `LICENSE`; owner named in the README; trademark and scope notes in `NOTICE.md` | This page, section "Ownership" below |
| 4 | Platform independence | No vendor SDK or model API in the package; the AI model is a runtime that can be swapped by configuration | [`platform-independence.md`](platform-independence.md) |
| 5 | Documentation | README (Chinese and English), `SKILL.md`, `references/`, report templates, change log | This page, section "Documentation" below |
| 6 | Mechanism for extracting data | Scoring tables in JSON; outputs in JSON, Markdown, HTML and PDF; open aggregate data and a re-computation script | This page, section "Data import and export" below |
| 7 | Adherence to privacy and applicable laws | No personal data in the repository; the package collects nothing; rules for personal data met during assessments; applicable laws | [`privacy-and-laws.md`](privacy-and-laws.md) |
| 8 | Adherence to standards and best practices | OECD-DAC criteria, SROI principles from Social Value International, Theory of Change, MEAL DPro, MIT, JSON, Markdown, MCP | [`standards-and-best-practices.md`](standards-and-best-practices.md) |
| 9 | Do no harm by design | Safeguards (a) for personal data, (b) for content, (c) for interaction between users | [`do-no-harm.md`](do-no-harm.md), [`CODE_OF_CONDUCT.md`](../CODE_OF_CONDUCT.md) |

## Indicator 3: ownership

- **Copyright owner.** The `LICENSE` file states: "Copyright (c) 2026 因思阁 insigoo (广州市因思阁咨询有限公司)". The English name is insigoo, a company registered in Guangzhou, China. The company is the sole owner of the methodology, the instruction files and the code in this repository.
- **Maintainer.** 俞潮 is the founder of insigoo and the maintainer of the repository. Contact: insigoo@insigoo.cn.
- **Relationship to other repositories.** insigoo-sia is the first released component of the *insigoo DPG Series*, an umbrella page that lists insigoo's open-source public-interest tools: <https://github.com/insigoo/dpg-series>. All components are owned by the same company. Each has its own repository and its own MIT `LICENSE`. The umbrella repository is a navigation page, not a separate product.
- **Trademarks.** "insigoo" and "因思阁" are identifiers of 广州市因思阁咨询有限公司. The MIT licence does not grant rights to these marks. See [`NOTICE.md`](../NOTICE.md), section 1.
- **Methodology attribution.** The counterfactual adjustments and the monetisation approaches used in the L3 draft follow the SROI methodology of Social Value International and are attributed in `NOTICE.md` section 5 and in [`references/l3/REFERENCES.md`](../references/l3/REFERENCES.md).

## Indicator 5: documentation

| Document | Purpose |
|---|---|
| [`README.md`](../README.md) (Chinese), [`README.en.md`](../README.en.md) (English) | What the tool is, what has been validated, how to use it, and its limits of use |
| [`SKILL.md`](../SKILL.md) | Entry point to the evaluation procedure: L1 logic check, L2 indicator scoring, D-line organisational assessment, and the rules for each |
| [`references/l2-scoring-rubrics.md`](../references/l2-scoring-rubrics.md) | Scoring anchors for the four L2 dimensions and the five evidence grades, with benchmark cases |
| [`references/l1-signal-rubric.md`](../references/l1-signal-rubric.md) | Literal signal definitions for the experimental signal mode added in v3.5.0 |
| [`references/indicators-*.md`](../references/) | Reference indicator sets for five project domains: medical assistance, nature conservation, education, rural development and poverty relief, elderly care |
| [`references/d0-kyc-fields.md`](../references/d0-kyc-fields.md), [`d1-kyb-dimensions.md`](../references/d1-kyb-dimensions.md), [`d2-kyi-bridge.md`](../references/d2-kyi-bridge.md) | D-line assessment of the organisation behind a project |
| [`references/l3/`](../references/l3/) | L3 social-value assessment (SROI method draft), the counterfactual calculator and one synthetic example |
| [`templates/sia-report.html`](../templates/sia-report.html), [`references/l2-report-template.md`](../references/l2-report-template.md) | Report templates |
| [`CHANGELOG.md`](../CHANGELOG.md) | Version history, including every validation result, whether passed or not |

Use cases are described in "How to use it" in [`README.en.md`](../README.en.md). Functional requirements are expressed as the procedure and rules in `SKILL.md`.

## Indicator 6: mechanism for extracting data

The repository holds no database. Users create data when they run an assessment, and everything they create can be kept in non-proprietary formats.

| Data | Format | How |
|---|---|---|
| L1 review prototype | JSON, Markdown | [Draft schema](../l1/draft.schema.json), [synthetic example](../l1/example.json), [offline reproduction](../l1/README.md). Private drafts contain source text. |
| L2 scoring rubric | JSON | [`references/l2-scoring-machine-readable.json`](../references/l2-scoring-machine-readable.json) |
| D-line scorecard | JSON | [`references/d-line-scoring-machine-readable.json`](../references/d-line-scoring-machine-readable.json) |
| Assessment outputs | Markdown (default), HTML, PDF | The AI assistant writes the report; [`scripts/sia-to-pdf.py`](../scripts/sia-to-pdf.py) converts the HTML template to PDF |
| Counterfactual calculations | TypeScript function, input and output are plain numbers | [`server/calc.ts`](../server/calc.ts) |
| Batch results | CSV, JSON | Users record results in any spreadsheet or JSON file; the scoring rule (1 / 0.5 / 0) is simple to recompute |
| Published research data | JSON and Python | The 200-project study publishes aggregate statistics and a script that reproduces every figure: <https://github.com/insigoo/sia-200-report> |

An optional server component can read from a user's own PostgreSQL database through the [Model Context Protocol](https://modelcontextprotocol.io) or a REST API. The interface is specified in [`server/README.md`](../server/README.md). It is optional; the tool works fully without it.

**Not included.** Raw data collected from public project pages on crowdfunding platforms (223 projects) is not distributed, in any format. Only de-identified aggregate statistics are published. See [`NOTICE.md`](../NOTICE.md) section 2.

## Limits we want reviewers to know

- insigoo-sia is a **developmental evaluation tool**. It is not an audit tool and must not be used for financial, compliance or accountability audits.
- Every output is an **AI-assisted draft**. Important funding decisions require human due diligence.
- Agreement between two independent AI assessors on the L1 quick check was **84.15%** over 200 projects, below our own 90% threshold for calling the tool reliable. Results are therefore not used for ranking projects. The v3.5.0 optional signal-based mode reached 90.00% on a 30-project validation set; that result is limited to that sample. Details are in the README table "已完成的实测验证" and in [`CHANGELOG.md`](../CHANGELOG.md).
- The instructions and most documentation are written in Chinese and were validated on projects from Chinese platforms.

## Contact

- Maintainer: 俞潮, insigoo@insigoo.cn
- Questions and proposals: please open an issue in this repository
