# Privacy and applicable laws

This page describes what data insigoo-sia handles, what it does not handle, and the rules it sets for data that users meet while using it. It is a technical description written by the maintainers. It is not legal advice.

## Summary

- **The repository contains no personal data.** It holds methodology documents, scoring tables, report templates, a de-identified case study and open-source code.
- **The package collects nothing.** It has no server, no account system and no telemetry, and it makes no network request.
- **Assessments can involve personal data**, because project proposals contain stories about beneficiaries and because one optional part of the tool examines the people who run a project. The package sets rules for this, described below. The data stays with the user.

## 1. What the repository itself contains

| Content | Personal data? |
|---|---|
| Methodology and instructions (`SKILL.md`, `references/*.md`) | No. They are written rules and descriptions |
| Scoring tables in JSON | No |
| Report templates | No. They contain placeholders |
| Case study, [`references/l3/case-study-rural-water.md`](../references/l3/case-study-rural-water.md) | No. The project name, the names of the organisations, the project number, amounts, locations and years have been removed |
| Code (`scripts/`, `server/calc.ts`) | No credentials and no data |
| Research statistics published elsewhere | Aggregate figures only. The 200-project study states that its public data package contains no project names, numbers, pages or notes |

The repository does not distribute the raw data of 223 projects that the maintainers collected from public project pages on crowdfunding platforms. Only de-identified aggregate statistics are published. See [`NOTICE.md`](../NOTICE.md) section 2.

## 2. What the package does

insigoo-sia is a set of files placed in the folder of an AI assistant. It does not:

- collect, store or transmit any data;
- create accounts or identify users;
- send telemetry or usage statistics;
- make network requests.

The only script, [`scripts/sia-to-pdf.py`](../scripts/sia-to-pdf.py), renders a local HTML file to PDF on the user's own machine.

## 3. Personal data that users may process

insigoo-sia does not collect personal data, but the documents that users assess with it can contain personal data. We distinguish three situations.

### 3.1 Beneficiary stories in project documents

Project proposals often describe individual beneficiaries, sometimes with a name, age, illness or family situation. **Rule.** The contribution guide asks users not to submit such material to the repository: issues and pull requests must contain no names, contact details or identifiable beneficiary cases ([`CONTRIBUTING.md`](../CONTRIBUTING.md), rule 2). Users should remove identifying details from documents before they give them to an AI assistant.

### 3.2 The D-line assessment of project organisers

One part of the tool, the D-line, assesses the organisation behind a project. Its first step, D0, examines the project's main organisers. The field set is in [`references/d0-kyc-fields.md`](../references/d0-kyc-fields.md). It can involve:

| Category | Examples of fields | Source |
|---|---|---|
| Basic identity | Name, position in the organisation, years of experience | Public registers and public information |
| Interests | Whether the organiser has a direct or related interest in the project being assessed | Self-disclosure, cross-checked |
| Affiliated entities | Companies in which the organiser is a legal representative or shareholder | National enterprise credit register |
| Integrity record | Pending lawsuits, administrative penalties, anomalies in public fundraising status | Public credit and court record systems |
| Media reports | Negative reports, disputes and corrections concerning the organiser | Public search, with a human decision |

**Rules written into the tool.**

- D0 is defined as a compliance and integrity safeguard, not as background surveillance.
- Personal data may be processed only with the informed consent of the person and only to the extent necessary.
- Where such data is stored, it must fall under the user's own data governance: de-identification, a retention period and access approval.
- For media reports the tool may output only search guidance, a list of sources found, a summary and items recommended for human review. Automatic scraping of the whole web and automatic conclusions are forbidden.
- The tool requires assessors to record separately what is alleged and what is verified, how reliable the source is, and whether the entity is actually the same person or organisation, so that an unverified accusation is not treated as a fact.

See [`references/d0-kyc-fields.md`](../references/d0-kyc-fields.md) and [`references/adverse-media-guide.md`](../references/adverse-media-guide.md).

### 3.3 Data processed by the AI assistant

When a user gives a document to an AI assistant, the assistant and its provider process that document under their own privacy policy. insigoo-sia does not control this and receives nothing from it. The README tells users that the tool is designed to be used offline with a local model if they need to keep documents on their own machine.

## 4. The optional server component

Users who want to compare a project with an existing project database can connect insigoo-sia to a database of their own through an MCP server or a REST API. The interface is specified in [`server/README.md`](../server/README.md).

- The field list contains project and organisation data: project name, organisation name, category, platform, scores. It is designed for organisations, not for individuals.
- The database belongs to the user. The specification recommends a read-only account with `SELECT` permission only, bound to `127.0.0.1` for the REST form and not exposed to the public internet.
- Connection settings are read from environment variables. The repository ships only a template, `server/.env.example`, with no real values.

## 5. Applicable laws

The owner of insigoo-sia, 因思阁 insigoo (广州市因思阁咨询有限公司), is registered in China, and the tool has been used and validated in China. The laws most relevant to the handling of personal data by the tool are:

| Law | Relevance |
|---|---|
| Personal Information Protection Law of the People's Republic of China (PIPL, 2021) | Governs the processing of personal information. It applies to information that is already public when that information is processed. This is why the D-line rules require consent where consent is needed, limit processing to what is necessary, and require a human decision on media reports |
| Data Security Law of the People's Republic of China (2021) | Governs the security of data processing activities, including data classification and security measures for any database a user operates |
| Cybersecurity Law of the People's Republic of China (2017) | Governs network operation security, relevant to users who operate the optional REST server |

insigoo-sia is distributed as files and does not operate a service of its own. Users who operate the optional server, or who store personal data obtained in an assessment, are responsible for their own compliance.

We have not sought an external legal opinion on this page.

## 6. What users should do

1. Remove names and identifying details from project documents before giving them to an AI assistant, unless the assistant is bound by an appropriate agreement.
2. When applying D0, inform the people concerned, collect only what is needed, and keep a record of consent.
3. Do not paste personal data, credentials or internal network addresses into issues or pull requests in this repository.
4. If you operate the optional server, use a read-only account and keep it off the public internet.

## Contact

Questions about privacy can be sent to insigoo@insigoo.cn.
