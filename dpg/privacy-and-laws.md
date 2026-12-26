# Privacy and applicable laws

This page describes what data insigoo-sia handles, what it does not handle, and the rules it sets for data that users meet while using it. It is a technical description written by the maintainers. It is not legal advice.

## Summary

This page covers the standalone Community Edition. Hosted websites and the Skill host have separate data flows. No maintainer account is required. Operators control local inputs, exports and optional model configuration.

## 3. Personal data that users may process

Routine project assessment needs no personal identifiers. Free text can contain them, and D0 may deliberately process limited organiser information under the rules below. The software does not enforce minimisation across arbitrary documents.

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

The [operating guide](../start/FULL-USAGE.md) describes three paths.

- Manual use needs no external model. A local service can extract documents and may create temporary files. Inspect temporary storage after interrupted runs.
- Local model mode uses a local endpoint. A local failure does not trigger cloud analysis.
- Cloud mode requires explicit startup and confirmation before sending extracted text to the configured provider. Remove identifiers first. Keep identifiable D0 records local. Check recipient, authority, retention and deletion terms before confirming. Operator confirmation cannot replace consent from the people concerned.

## 4. Local service

Keep the server bound to loopback. Restrict access to the device. Workbook exports and reports can retain quotations in plaintext. Set a retention period and protect the files. Clearing a page does not erase downloads, backups or provider copies.

For access, correction or deletion, contact the organisation running the assessment. It should verify the request, locate affected records, correct or delete authorised copies, check backups and any provider obligations, and communicate the outcome. Maintainers cannot remotely erase a local installation. For repository incidents, email insigoo@insigoo.cn without attaching records.

## 5. Applicable laws

The owner of insigoo-sia, 因思阁 insigoo (广州市因思阁咨询有限公司), is registered in China, and the tool has been used and validated in China. The laws most relevant to the handling of personal data by the tool are:

| Law | Relevance |
|---|---|
| Personal Information Protection Law of the People's Republic of China (PIPL, 2021) | Governs the processing of personal information. It applies to information that is already public when that information is processed. This is why the D-line rules require consent where consent is needed, limit processing to what is necessary, and require a human decision on media reports |
| Data Security Law of the People's Republic of China (2021) | Governs the security of data processing activities, including data classification and security measures for any database a user operates |
| Cybersecurity Law of the People's Republic of China (2017) | Governs network operation security, relevant to users who operate the optional REST server |

Operators must assess the requirements for their own jurisdiction and deployment, including any third-party transfers. These references do not certify compliance.

We have not sought an external legal opinion on this page.

## 6. What users should do

1. Remove names and identifying details before model processing. Do not send sensitive materials to external providers.
2. When applying D0, inform the people concerned, collect only what is needed, and keep a record of consent.
3. Do not paste personal data, credentials or internal network addresses into issues or pull requests in this repository.
4. If you operate the optional server, use a read-only account and keep it off the public internet.

## Contact

Questions about privacy can be sent to insigoo@insigoo.cn.
