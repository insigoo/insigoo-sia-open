# 贡献指南

感谢你参与 SIA。使用工具无需加入测试。请先阅读[测试说明与虚构练习](TESTING.md)。

*An English summary of the four rules follows the Chinese text.*

## 四条硬规矩

1. **证据门槛一致。** 评分改动须有可核实的测试依据。公开说明验证方法与不可回溯的汇总结论。虚构示例可复现逻辑，不能替代独立验证。
2. **公开材料范围。** 只用独立虚构的测试数据。真实材料、脱敏改写、个人信息、未核实指控、答卷、底稿、截图和原始记录均不得提交到仓库、Issue、PR 或发布附件。
3. **凭证安全。** 如果你用 AI agent 辅助贡献，GitHub token 只在本地使用，不要外传，不要写进日志或提交内容。不要把凭证、内部网络地址粘贴到 Issue、PR 或任何公开文本。凭证一旦泄露，请立即撤销并更换。
4. **署名规范。** 每个 commit 必须包含 DCO 签署行：`Signed-off-by: 姓名 <邮箱>`。用 `git commit -s` 可自动生成。每一份贡献都应被追溯和承认。

## 先提 Issue，再提交改动

阅读[开发框架](development/FRAMEWORK.md)和[社区审核流程](development/REVIEW.md)。使用 SIA 问题与建议表单。报告问题无需写代码。请只提交独立虚构的复现步骤。安全问题请通过维护者私密渠道联系，勿公开披露细节。

产品改动须由维护者先在目标基线登记逐文件任务单，分支名使用 ai/任务号，无论由人或 AI 编写。任务单的 issue 字段必须是本仓库 Issue 编号（正整数）。普通文档、流程和保护规则走独立提案分支。不得自行批准任务，也不得把护栏改动与产品改动混在一起。

## 提交流程

1. Fork 本仓库，从 `main` 建分支。
2. 准备改动。说明验证方法，使用全新虚构示例展示改动前后的差异。
3. `git commit -s` 提交（自动生成 DCO 签署行）。
4. Push 到你的 fork，开 Pull Request，说明改动、依据与局限。
5. 维护者按证据门槛审查。证据不足时暂缓改动，不要求公开原始案例。

## 关于 AI 辅助贡献

欢迎用 AI agent 辅助准备 PR。请逐项核对资料范围、凭证安全和证据来源。

## English summary of the four rules

1. **Evidence.** Scoring changes require verifiable tests. Describe methods and non-identifying aggregate results only. Fictional examples cannot replace independent validation.
2. **Public materials.** Use independently invented examples only. Do not post real or de-identified cases, personal data, unverified accusations, answers, screenshots or source records in issues, pull requests or release archives.
3. **No credentials.** Keep tokens local. Never post credentials or internal network addresses in issues or pull requests. If a credential is exposed, revoke and replace it immediately.
4. **Sign-off.** Every commit needs a `Signed-off-by:` line (`git commit -s`).

Please also read our [Code of Conduct](CODE_OF_CONDUCT.md).

## Public test fixtures

Use only independently invented examples. Keep real and de-identified test cases, drafts, screenshots, embedded reports and evidence outside public repositories and release archives.

**贡献检查**　GitHub Actions 会核对 Issue 和 PR 的必填项、关联任务及修改范围，并运行开发基线和反向测试。检查失败请查看 Actions 记录。自动检查不能代替人工复核，也不会自动清除敏感信息。请在提交前按开发框架自检。
