# SIA L1 · 离线人机协同自检 / Offline review prototype

双击 [index.html](index.html)，保留同目录的 core.js 和 ui.js。无需安装、联网、模型或服务器。使用新版 Chrome 或 Edge。点「载入示例」体验候选引文，或「打开底稿」选择 [example.json](example.json) 查看已完成的虚构案例。预期 4✅、4⚠️、2❌，6 分，优先推进。示例只检验程序行为。

1. 先删除身份信息，按 A 背景、B 项目行动、C 已有成效粘贴原文。缺失留空，锁定材料。修改材料会清空本次复核，先另存原稿。
2. 可选「下载摘录指令」。把指令和脱敏材料分别送入可信的本地助手，将返回的数组保存为 UTF-8 JSON，导入候选引文。逐字匹配无法证明语义相关，仍须核对上下文。程序不连接模型。外部助手的存储与传输由其提供方控制。
3. 按 [快检规则](../SKILL.md) 核实十题。每题选择证据段，粘贴原文，注明理由与角色，点「确认并继续」。0 分可无引文，须解释缺失。正分须有匹配的引文。修改已确认题请再次确认。复核员独立盲评时须从空白表开始，不读取其他底稿。
4. 底稿为明文，含原文、候选引文、角色及理由。请保存在受控位置，勿提交仓库。纠错另存新文件，版本历史由用户管理。清空只重置页面，下载文件须另行删除。摘要省略自由文本，仍仅供内部改进。请勿输入可识别个人的信息，本工具不自动脱敏。

## English quick start

Open index.html with its two adjacent scripts in a current Chromium browser. Click English. Try Example for two proposed quotes or Open draft → example.json for a completed fictional case. Expect four passes, four partials and two failures, 6/10, Prioritise.

Remove identifiers first. Paste background (A), intervention (B) and observed results (C), leaving missing fields empty. Lock the source. Optionally download the prompt and give it and redacted inputs to a trusted local assistant. Import its UTF-8 JSON array, for example `[{"q":1,"section":"B","quote":"40 grade-four pupils in River Town"}]` against matching source text. Only unoccupied questions accept candidates. Duplicate questions and mismatched quotes reject the entire batch. No model calls are made by this tool.

Check context, select the section, enter an exact quote and rationale, choose your role and judgement, then Apply & next. Positive scores require quotes. Explain missing evidence even at zero. Save private drafts locally under separate filenames before editing sources. Drafts are unencrypted. Clear resets the page only. Delete downloaded copies separately. No automatic redaction, identity verification, immutable history or semantic validation. Keep results internal. Never rank projects or rely on this alone for funding decisions.

## Reproduction / 复算

Node.js 20+ from this directory, no npm packages. Optional browser smoke test needs Python Playwright with Chromium installed.

```sh

node check.js example.json
node check.js example.json en
node check.js example.json zh

```

[core.js](core.js) validates and scores for both [ui.js](ui.js) and [check.js](check.js). The browser keeps state in memory. The CLI reads a draft and writes only derived fields or a fixed-text Markdown summary. No private database, host SDK or proprietary model is required.

[JSON Schema](draft.schema.json) describes structure. Runtime checks also enforce source matches, section constraints and nonempty material. Files use LF inside source strings. UI limit 5 MB. Rows are positional Q1–Q10. Each has section, quote, reason, role (self/peer), origin (manual/candidate) and score (null pending, 0 fail, 0.5 partial, 1 pass). Origin describes the quote only. The role is self-declared. The default three-symbol workflow excludes N/A and the experimental signal mode.

Counts are ordered fail, partial, pass. Pending questions span 0–1 each. A range crossing 3 or 6 triggers a warning. Tier remains null until all ten decisions are recorded. Final codes are 0 below 3, 1 from 3 to 5.5, 2 from 6. No publication permission is inferred. The Chinese SKILL remains the full rubric. English prompts are short guidance.
### 补证复评 / Follow-up review

先下载私密底稿，再用「追加材料」选择 A/B/C 并添加原文。每次追加都会清空十题分数和角色，保留原证据、备注和缺失标记，须重新核实。每题第一条为主引文，正分时须符合该题来源要求。补充引文可跨段提供背景，不能代替主引文。缺失标记不改变分数。「选择对比底稿」须选同项目同范围的旧文件。基线仅在内存保留，重新打开需重选。引文数按段别和逐字文本去重，未体现证据强弱。请先应用追加内容，再切换题目。

Save a private draft first. Append evidence reopens all decisions and clears reviewer roles. Check carried-over notes and gap tags. Use supporting quotes for context only. The primary quote must support any positive score. Compare only with an earlier draft of the same project and scope. Comparison counts distinct section/text pairs and hides score deltas until both reviews are complete. Reload the baseline after reopening. Apply appended text before switching questions.


### 改进任务 / Follow-ups

锁定材料后点「生成改进任务」。未决、未满分或有缺口的题生成任务，重复点击保留原任务。编辑行动、证据要求、责任角色、日期和状态后，点「确认并继续」，再保存私密底稿。待验收及完成需要角色、期限和证据索引，完成还要求已复核并有主引文。仅验证字段，不自动认证证据真实性。完成不会加分。追加材料后已完成任务回到待验收。直接解锁并重置会清空任务。

Format sia-l1/3 imports v1 and v2. Generate follow-ups for pending items, gaps and scores below one. Edit a task and apply the question, then save the private draft. Review and completion require owner role, due date and evidence reference. Completion also requires a decision and primary quote. No automatic verification of evidence or score increases. Appending text reopens completed tasks for review. Unlocking and resetting clears tasks. Use invented examples only for public tests.
