# Privacy and applicable laws

This page describes what data insigoo-sia handles, what it does not handle, and the rules it sets for data that users meet while using it. It is a technical description written by the maintainers. It is not legal advice.

## Summary

The community workbook runs locally. Its optional inference preview uses an explicitly started loopback model. Files exported by the user can contain sensitive quotations and are unencrypted. The Skill uses the host model, which may process data off device. Confirm authority and data handling before opening any attachment. Never use sensitive material in public feedback.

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

## 4. Local service

Keep the server bound to loopback. Close it after use and delete unneeded downloads or copies according to the retention agreement.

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
