# SIA 离线复核接口 · 候选版

供 Skill 宿主、社区部署环境或浏览器调用。当前只用于独立虚构演练。接口不联网、不改原文、不提供正式评级。正式产品尚未接入。该接口复核已经结构化的模型回答，原文解读及资料真实性仍需人工核实。

在本目录运行 `node review-check.js book.json answer.json`。退出码 0 表示待人工复核，2 表示发现需修订项，1 表示读取或底稿校验失败。浏览器加载 review-check.js 后调用 `siaReview(book, answer)`。两种方式输出相同对象。不要把实际项目底稿、模型答卷或报告放入公开目录。

## 已独立核对的资料 book

- schema 为 sia-review/1，scope 为不含个人身份的项目、期间及版本标识。sources 每条包括唯一正整数 id、非空原句 text 和已核定的用途 role。
- measures 每项含英文字母开头的唯一 id、原计划 planRef 和最低要求 target。原计划指向 plan，分母与交付指向 base，直接实测指向 result。只将属于该目标、同一期间、同一人群、同一口径的有效记录纳入计算，已明确作废的版本仅留在原文。
- kind 为 rate 时，target 是 0 到 100 的整数百分数。baseRef 对应全体人数 total 和参加活动人数 attended，resultRef 对应受测人数 tested 和通过人数 passed。四项均为同一范围的去重人数。零实测仅可用于已知无人受测的情况，不得用零替代未知。可选 absenceTerm 是未参加活动的原文字样，如“未参加演练”。
- kind 为 minimum 时，target 为最低人数或户数。results 是直接实测记录数组，每项含 ref 和非负整数 value。空数组表示缺证，不等于观察值零。多个不同值触发冲突。连续参与要求可标记 longitudinal 为 true。
- governance 的 policyRef 指向制度文本 policy，status 为待核、已核实或已证实违规，refs 分别引用 gap、verified 或 violation。event 只作独立事件记录。本版只支持单一制度下的一项执行核验。

## 待复核的回答 answer

scope 必须相同。paths 每项含对应 id、判断 status 及直接实测段号数组 refs。判断取达到、未达、待核、缺证、冲突。比例目标另附 rates，依次为受测者通过率、总体已证实通过率和未测者全部通过时的上限。用百分数，四舍五入到两位小数，零分母用 null。判断按未舍入的原始人数比较。governance 含执行 status 与 refs。questions 是追问字符串数组，notes 是送检正文片段数组。

## 解释和边界

computed 是程序复算，findings 按位置、问题代码和原因列出差异。只有现场核对人员可以决定是否接受修改。文本规则只覆盖部分中文用语，不能完成自动脱敏、识别全部因果误述或验证任意自然语言数字。不得将未发现问题视作自动通过。底稿必须由独立来源核实，不能由同一模型同时填报并批准自己的判断。
