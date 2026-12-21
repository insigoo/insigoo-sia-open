# 贡献指南

感谢你参与 SIA。使用工具无需加入测试。请先阅读[测试说明与虚构练习](TESTING.md)。

*An English summary of the four rules follows the Chinese text.*

## 四条硬规矩

1. **证据门槛一致。** 评分改动须有可核实的测试依据。公开说明验证方法与不可回溯的汇总结论。虚构示例可复现逻辑，不能替代独立验证。
2. **公开材料范围。** 只用独立虚构的测试数据。真实材料、脱敏改写、个人信息、未核实指控、答卷、底稿、截图和原始记录均不得提交到仓库、Issue、PR 或发布附件。
3. **凭证安全。** 如果你用 AI agent 辅助贡献，GitHub token 只在本地使用，不要外传，不要写进日志或提交内容。不要把凭证、内部网络地址粘贴到 Issue、PR 或任何公开文本。凭证一旦泄露，请立即撤销并更换。
4. **署名规范。** 每个 commit 必须包含 DCO 签署行：`Signed-off-by: 姓名 <邮箱>`。用 `git commit -s` 可自动生成。每一份贡献都应被追溯和承认。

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
