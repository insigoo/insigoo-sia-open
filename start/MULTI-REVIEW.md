# 多单位跨文件复核 · 候选接口

Python 3.10 以上，标准库。命令行运行 python multi_review.py 输入.json，或导入 review(doc)。输入和输出均含资料来源，不要将真实输入、结果或其衍生材料保存至公开目录。

- schema 固定 sia-multi/1。scope 使用唯一的项目、期间与版本组合。indicators 逐项定义 name 和 unit。当前只支持越高越好的非负整数最低目标。
- facts 包含 name、unit、scope、ref、role、value。ref 指向文件和原文位置。plan 为原定目标，actual 为同范围完整实绩，两种记录各自核对一致性，不累加。register 为已核准完整名册的组成部分，value 为统一编号数组，keyspace 必须一致。以编号并集计数，不能向程序提供人员原始身份。仅有样本时不得作为完整名册。未知用 null，零需有来源。
- periods 用 ISO 日期 start、end 及 ref。money 每项含 name、ref、parts 和 recorded，使用相同币种、单位和范围的金额字符串，至多两位小数。分项未知须写 null。外部适配器负责区分公式缓存、空白与缺项，程序不执行工作簿。
- paths 每项含 name、when、action、why、condition、test、ref、metrics 和 needs。后两项分别为关联指标名、前置路径名数组。循环或未知路径拒绝处理。结果 pending 表示尚待核对的指标。
- 不自动判断原文真实性、时间适用性或因果关系。源字段、名册完整性和版本优先级须由使用者复核。
