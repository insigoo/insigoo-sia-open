# Do no harm by design

insigoo-sia is an evaluation tool. It can do harm if its outputs are mistaken for facts about people, if personal data is handled carelessly, or if the way it judges a project is used to punish rather than to improve. This page describes the safeguards built into the tool and into the project, following the three cases of indicator 9 of the DPG Standard.

## a) Personal data

### Does the solution collect, store or distribute PII?

The Community Edition requires no central account. An operator can import text, store local exports and optionally send extracted text to a chosen provider. Names may enter free text or be deliberately reviewed in authorised D0 checks. See [data flows and deletion](privacy-and-laws.md).

**Users can meet personal data while assessing a project.** The types are listed below, with the safeguards.

| Type of data | Where it comes from | Safeguards |
|---|---|---|
| Names, ages, illnesses and family situations of individual beneficiaries | Stories in project proposals | The contribution guide forbids contributing identifiable beneficiary cases. The privacy page advises users to remove identifying details before giving documents to an AI assistant, or to use an assistant that runs locally |
| Name, position and years of experience of project organisers | Public registers and public information | Used only for the D-line integrity check. Informed consent and data minimisation are required by the D0 rules |
| Interests and affiliated entities of project organisers | Self-disclosure and the national enterprise credit register | Recorded to detect conflicts of interest, not to profile. An organiser who declares a conflict is treated differently from one who conceals it |
| Lawsuits, administrative penalties and media reports about project organisers | Public credit systems, court records and public search | The tool may list what it finds and recommend human review. It may not scrape the whole web automatically or draw conclusions automatically. Assessors must separate allegation from verified fact, record source reliability and confirm the identity of the person or organisation |

### Measures that prevent adverse effects

- **No automatic conclusions about people.** The adverse media procedure outputs search guidance, a list of sources, a summary and items for review. The decision belongs to a human assessor.
- **Consent and minimisation.** The D0 rules require informed consent and limit processing to what is necessary. Data minimisation is stated as a mandatory rule, not a recommendation.
- **Governance of any stored data.** Where personal data is stored, the rules require de-identification, a retention period and access approval.
- **No personal data in the repository.** Issues and pull requests are reviewed by the maintainer. Contributors must not submit personal data, and the guide asks them to check before submitting.
- **External processing is optional.** Local operation needs no cloud provider. Explicit cloud startup and request confirmation permit transmission of extracted text. Remove identifiers first and keep identifiable D0 records local.

Details: [`privacy-and-laws.md`](privacy-and-laws.md), [`references/d0-kyc-fields.md`](../references/d0-kyc-fields.md), [`references/adverse-media-guide.md`](../references/adverse-media-guide.md).

## b) Content

### Does the solution collect, store or distribute content?

Operators can import records and export reports. There is no public publishing feed or automatic moderation. Exclude unlawful material, review outputs before sharing, restrict access and address affected copies under the operator’s retention procedures. Repository moderation is separate.

**Projects that users assess often contain content about vulnerable people.** The tool asks the assessor to focus on the design of the programme and on what is disclosed, and the contribution guide forbids contributing project material that is not de-identified.

### Policies and processes

| Topic | Policy | Process |
|---|---|---|
| Inappropriate or illegal content contributed to the repository | Not accepted | All contributions arrive as pull requests or issues and are reviewed by the maintainer before they become part of the repository. Content that breaks the code of conduct is removed |
| Personal data or credentials in issues and pull requests | Not accepted | Reported to insigoo@insigoo.cn and removed by the maintainer. Contributors are asked to rotate any credential that was exposed |
| Unverified claims about people or organisations | Not treated as fact | The D-line rules require assessors to separate allegation from verified fact and to record the source and its reliability |
| Project material used in an assessment | Must be de-identified before it is shared | The privacy page instructs users to remove identifying details. The tool itself keeps nothing |

## c) Interaction between users

### Does the solution enable interaction between users?

The application has no built-in messaging or forum. Contributors interact through GitHub issues and pull requests under the [contribution rules](../CONTRIBUTING.md) and [development framework](../development/FRAMEWORK.md). Use only independently fictional examples. Never post real cases, rewritten extracts or screenshots.

### Protection against harassment

- A [Code of Conduct](../CODE_OF_CONDUCT.md) applies to the repository. It states expected behaviour and lists harassment, discrimination, personal attacks, publishing another person's private information, impersonation and vandalism as unacceptable.
- Reports can be sent to insigoo@insigoo.cn. The maintainer responds with a warning, removal of content, or a temporary or permanent ban, according to the seriousness of the case.
- GitHub's own reporting and blocking tools are also available to users.

## Further safeguards in the design of the tool

The DPG Standard asks whether a solution is designed to anticipate and prevent harm. The following rules exist because the tool could otherwise cause harm.

| Risk | Safeguard in the tool |
|---|---|
| An AI assessment is taken as a verdict on a project or an organisation | The tool states that it is a developmental evaluation tool and not an audit tool. It must not be used for financial, compliance or accountability audits. Outputs are described as AI-assisted drafts, and important funding decisions require human due diligence |
| Projects are ranked against each other on unreliable scores | The maintainers found agreement between two independent assessors of 84.15% on the quick check, below their own 90% threshold. They therefore published no ranking and ask users not to use the tool to rank projects |
| A programme is judged only by what it discloses | The tool's seventh principle states that evaluation is a learning tool, not a judging tool, and that its purpose is to find ways to improve rather than to label a project. Our published studies state that non-disclosure does not mean that something was not done. The quick-check instructions and offline L1 summary include this reminder. |
| Beneficiaries are treated as passive recipients | The quick check and Module B require evidence of beneficiary participation, feedback and grievance channels |
| Negative effects of a programme are ignored | The quick check has a dedicated question on whether a programme has identified possible negative or unintended effects, and Module D tracks unintended results |
| Social value is overstated | The L3 draft requires counterfactual adjustment, forbids double deduction, gives ranges rather than single values and requires professional review before a monetary result is published. Module A forbids the wording "achieves SDG X" |

## What we have not done

- We have not carried out a formal risk assessment with external stakeholders or beneficiaries.
- The code of conduct is enforced by a single maintainer. Response times depend on one person.
- We have not validated the tool outside China. Rules that reference Chinese public registers, such as the national enterprise credit register, do not apply elsewhere.

## Contact

Reports of harmful content or behaviour: insigoo@insigoo.cn.
