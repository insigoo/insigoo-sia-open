# L2 群体与二元测量核对 · 内部候选接口

只用独立虚构数据。程序不联网，不读取名单，不作评级。浏览器加载 l2-groups.js 后可调用 siaGroups.review(doc)。Node 环境使用 node l2-groups.js 底稿.json，也接受离线页导出的 {doc,result}，重算时忽略旧 result。返回 0 代表待人工确认，2 代表发现修订项，1 代表输入无效。

## 单项底稿

schema 为 sia-l2-groups/1。scope 写明项目和期次，source 写明已核对的来源。samePopulation 仅在确认去重且所有人数同属一批登记者时填 true。measure 的 total、attended、tested、passed 依次为登记、出席、受测、通过人数，均为非负整数。通过者须来自受测者。target 是 1 到 100 的整数百分比下限。denominator 按原计划填 registered、attended 或 tested。不得为了达标而改选分母。

可选 measure.cross 的 tested、passed 分别表示出席且受测、出席且通过的去重人数。使用任何交叉人数时须写 source。未知留空或 null，不能填零代替。只在已核实确有包含关系时才填入对应的全体人数。程序不检验原件真实性。

可选 claims 数组逐项给出 where、field、value。field 支持 pass、tested、missing、confirmedRate，分别核对出席者中通过、参加测验、未测人数和已确认通过者占全部出席者的百分比。比例可指定 digits，默认一位小数。notes 为句子数组，只试查部分确定式中文表述。优先使用结构化声明，不依赖关键词自动识别。未提示不表示可靠。

## 前后测

before.mode 为 none、similar 或 paired。后两种均须写 source、基线 size、基线通过人数 passed 和口径是否可比 comparable。similar 只计算两组实测通过率之差。paired 限全员基线且所有后测者均成功与基线逐人对应，须填 linked=true 和配对者中前测通过人数 retainedPassed。可补充 gained 表示前测未过且后测通过的实际人数。没有这个数时只计算与边际人数相容的范围。若后测有人无法配对，请先另行核对范围，不能以人数相同代替配对。

## 兼容原复核

按顺序加载 review-check.js、l2-groups.js 后调用 siaGroups.combined(book,answer,options)，或运行 node l2-groups.js book.json answer.json options.json。原接口见 [说明](REVIEW-CHECK.md)。合并仅限旧版单一比例指标且分母为登记者。options 需含匹配的 scope、指标 id、denominator 为 registered、source、samePopulation，可加 cross、before、claims。其他分母单独使用 review。合并保留原提示并增加 group 提示，不更改旧程序、底稿或历史结论。
