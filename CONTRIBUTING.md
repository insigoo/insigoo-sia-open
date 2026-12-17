# 贡献指南

感谢你参与 insigoo-sia 的建设。用的过程就是建的过程——每一份来自真实场景的判例，都可能校准一条评分锚点。

*An English summary of the four rules follows the Chinese text.*

## 四条硬规矩

1. **证据门槛一致。** 每条评分锚点的改动，必须有可核验的实测判例来源。不接受“看起来合理”的修改。贡献一个判例，就是校准一条锚点。
2. **脱敏红线。** 不提交未脱敏的项目材料，不提交可识别个人的信息（姓名、联系方式、受益人个案、发起人或其关联企业的信息等）。不要把未经核实的、针对具体个人或机构的指控写成事实。提交前请自行逐项检查。
3. **凭证安全。** 如果你用 AI agent 辅助贡献，GitHub token 只在本地使用，不要外传，不要写进日志或提交内容。不要把凭证、内部网络地址粘贴到 Issue、PR 或任何公开文本。凭证一旦泄露，请立即撤销并更换。
4. **署名规范。** 每个 commit 必须包含 DCO 签署行：`Signed-off-by: 姓名 <邮箱>`。用 `git commit -s` 可自动生成。每一份贡献都应被追溯和承认。

## 提交流程

1. Fork 本仓库，从 `main` 建分支。
2. 准备改动。调整评分锚点或评估方法时，写清判例来源（样本数与判例）。
3. `git commit -s` 提交（自动生成 DCO 签署行）。
4. Push 到你的 fork，开 Pull Request，说明改了什么、依据是什么判例。
5. 维护者按证据门槛审查；可能需要补充判例或调整表述。

## 关于 AI 辅助贡献

欢迎用 AI agent 辅助准备 PR。你仍然要对提交内容负责——agent 生成的内容请逐条核对，尤其检查脱敏与证据来源。

## English summary of the four rules

1. **Evidence.** Every change to a scoring anchor needs a traceable, tested case as its source.
2. **No personal data.** Do not submit project material that has not been de-identified, or anything that can identify a person: names, contact details, beneficiary stories, or information about project organisers and their affiliated entities. Do not present an unverified accusation about a person or an organisation as a fact.
3. **No credentials.** Keep tokens local. Never post credentials or internal network addresses in issues or pull requests. If a credential is exposed, revoke and replace it immediately.
4. **Sign-off.** Every commit needs a `Signed-off-by:` line (`git commit -s`).

Please also read our [Code of Conduct](CODE_OF_CONDUCT.md).
