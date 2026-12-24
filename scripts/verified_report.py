"""Render a source-linked Markdown section. Standard library, no network or writes."""
import json
import re
import sys
from datetime import date
from pathlib import Path

from target_check import bounds


class FieldError(ValueError):
    pass


def check(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, keys):
    check(type(obj) is dict and set(obj) == set(keys.split()), "字段缺失或存在未授权字段")


def unique(pairs):
    data = dict(pairs)
    check(len(data) == len(pairs), "重复字段")
    return data


def label(s):
    check(type(s) is str and re.fullmatch(r"[\u4e00-\u9fffA-Za-z]{1,32}", s)
          and not re.search("达标|未达|待核|通过率|全部通过|未通过", s), "名称中不得夹带数字或判定")
    return s


def number(docs, ref, percent=False):
    # A reference names a unique verbatim excerpt and one numeric numeral inside it.
    check(type(ref) is list and len(ref) == 3, "数字须关联材料、原句和位置")
    index, quote, slot = ref
    check(type(index) is int and 1 <= index <= len(docs), "材料序号错误")
    doc = docs[index-1]
    check(type(quote) is str and 3 <= len(quote) <= 250 and doc.count(quote) == 1,
          "原句不存在或不唯一")
    start = doc.index(quote)
    matches = list(re.finditer(r"[0-9]+(?:\.[0-9]+)?[%％]?", quote))
    check(type(slot) is int and 1 <= slot <= len(matches), "数字序号错误")
    m = matches[slot-1]
    left, right = start+m.start(), start+m.end()
    check(not re.search(r"[\d.+−-]\Z|\d,\Z", doc[:left])
          and not re.match(r"[\d%％]|[.,]\d|\s+[%％]", doc[right:]), "截断或有符号数字")
    numeral = m.group()
    check(bool(re.fullmatch(r"\d+(?:\.\d+)?[%％]" if percent else r"\d+", numeral)),
          "百分比与计数单位不一致")
    return (numeral[:-1] if percent else int(numeral)), f"材料{index}第{left+1}字"


def render(docs, plan, draft=None):
    check(type(docs) is list and docs and all(type(s) is str and s for s in docs), "材料格式错误")
    fields(plan, "period goals facts")
    period = plan["period"]
    check(type(period) is str and re.fullmatch(r"\d{1,2}月\d{1,2}日", period)
          and period in docs[0], "截止日须出自方案")
    date(2000, *map(int, re.findall(r"\d+", period)))
    check(type(plan["goals"]) is list and plan["goals"] and type(plan["facts"]) is list,
          "须提供目标列表和事实列表")
    status = {"met":"达标", "short":"未达标", "unknown":"待核"}
    rows, summaries, evidence, facts, seen = [], [], [], [], set()
    refs = {}

    def read(name, key, ref, percent=False):
        try:
            val, pos = number(docs, ref, percent)
            if key == "更正数":
                check(len(re.findall(r"[0-9]+(?:[.][0-9]+)?",ref[1])) == 1 and
                      not re.match(r"[年月日时分秒]", docs[ref[0]-1][docs[ref[0]-1].index(ref[1])+re.search(r"[0-9]+",ref[1]).end():]),
                      "更正引用必须只含一个计数，不能含日期")
        except ValueError as err:
            raise FieldError(f"第{len(seen)}项的{key}字段无法核验，请回查只含该数的唯一原句及数字序号。") from err
        evidence.append(f"| {name} | {key} | {val}{'%' if percent else ''} | {pos} |")
        return val

    corrected = set()
    for g in plan["goals"]:
        fields(g, "name unit kind target total tested passed correction")
        name, unit = label(g["name"]), label(g["unit"])
        check(name not in seen and unit in ("人","个","家","站","所","户","次","件","台"), "重复目标或不支持的单位")
        seen.add(name)
        rate = g["kind"] == "rate"
        check(rate or g["kind"] == "count", "只支持最低比例或最低数量")
        target = read(name, "原目标", g["target"], rate)
        total = read(name, "全体", g["total"])
        tested = read(name, "已测", g["tested"])
        passed = read(name, "符合", g["passed"])
        check(g["target"][0] == 1 and g["tested"][0] != 1 and g["passed"][0] != 1,
              "目标须来自方案，实绩须来自执行资料")
        if not rate:
            check(0 < target <= total, "数量目标超出已知范围")
        def row(stage):
            need, upper, result = bounds(target if rate else 100, total, tested, passed)
            if not rate:
                need = target
                result = "met" if passed >= need else "short" if upper < need else "unknown"
            rule = f"{target}%（至少{need}{unit}）" if rate else f"至少{need}{unit}"
            rows.append(f"| {name}（{unit}） | {stage} | {rule} | {total} | {tested} | {passed} | {tested-passed} | {total-tested} | {passed}–{upper} | {status[result]} |")
            return status[result]
        c = g["correction"]
        final = row("初报，已替代" if c is not None else "本期")
        if c is not None:
            fields(c, "op amount")
            ref = c["amount"]
            if type(ref) is str:
                matches = [i for i,doc in enumerate(docs,1) if ref in doc]
                if len(matches) != 1 or not ref:
                    raise FieldError(f"第{len(seen)}项更正原句未能唯一定位。")
                ref = [matches[0], ref, 1]
            amount = read(name, "更正数", ref)
            source = ref[0]
            check(source not in (1, g["passed"][0], g["tested"][0])
                  and re.search("更正|勘误", docs[source-1]), "更正须另附当期事实的更正材料")
            check(amount > 0 or c["op"] == "replace_pass", "更正数量无效")
            correction_key = number(docs, ref)[1]
            check(correction_key not in corrected, "更正记录重复使用")
            corrected.add(correction_key)
            if c["op"] == "add_missing_pass":
                tested += amount
                passed += amount
            elif c["op"] == "revoke_pass":
                passed -= amount
            elif c["op"] == "replace_pass":
                passed = amount
            else:
                raise ValueError("不支持该更正，事后补测不能回填")
            final = row("更正后，本期")
        summaries.append(f"**{name}** {final}")
        refs[name] = f"{name}（{final}）"
    for f in plan["facts"]:
        fields(f, "name unit value")
        name = label(f["name"])
        check(name not in seen and f["unit"] in ("人次","场","人","条","件","次"), "记录名称或单位错误")
        seen.add(name)
        val = read(name, "实录", f["value"])
        idx, q, slot = f["value"]
        stop = list(re.finditer(r"[0-9]+(?:\.[0-9]+)?[%％]?", q))[slot-1].end()
        suffix = q[stop:]
        check(idx != 1 and suffix.startswith(f["unit"]) and not (docs[idx-1][docs[idx-1].index(q)+stop:].startswith("人次") and f["unit"]=="人"),
              "实录单位与原文不符")
        facts.append(f"{name} {val}{f['unit']}")
        refs[name] = facts[-1]
    block = "\n".join([f"## 截至{period}的逐项目标核算", "", "　".join(summaries), "",
        " | ".join(facts), "", "| 目标 | 记录 | 门槛 | 全体 | 已测 | 符合 | 未符合 | 未知 | 可能符合 | 判断 |",
        "|---|---|---|---|---|---|---|---|---|---|", *rows, "",
        "未知者保留在原分母。最少符合数达到门槛才确认达标，最多仍不足才判未达标。新测量另报。", "",
        "### 取数位置", "", "| 指标 | 字段 | 原值 | 位置 |", "|---|---|---|---|", *evidence, "",
        "位置从每份纯文本首字符开始计数。程序核对原文数字与运算，材料归属、日期和更正效力仍需复核。"])
    if draft is None:
        return block
    fields(draft, "background findings")
    check(all(type(v) is str and v.strip() for v in draft.values()), "叙述段为空")
    def prose(text):
        plain = re.sub(r"\{\{[^{}]+\}\}", "", text)
        check(not re.search(r"[\d%％{}<>]|达标|未达|待核|合格|人次|全部通过|均通过|全都通过|不通过|未通过", plain),
              "核算叙述只能通过占位符引用数字与判断")
        text = re.sub(r"([\\\[\]*_#|!\x60])", r"\\\1", text)
        return re.sub(r"\{\{([^{}]+)\}\}", lambda m: refs[m[1]], text)
    return "\n\n".join(["## 项目背景", prose(draft["background"]), block,
                         "## 结果解读", prose(draft["findings"])])


if __name__ == "__main__":
    try:
        check(len(sys.argv) in (3,4), "用法：verified_report.py sources.json mapping.json [draft.json]")
        inputs = [json.loads(Path(p).read_text("utf-8-sig"), object_pairs_hook=unique) for p in sys.argv[1:]]
        print(render(*inputs))
    except FieldError as exc:
        sys.exit(str(exc))
    except (OSError, ValueError, ArithmeticError, TypeError, IndexError, KeyError):
        sys.exit("未生成核算表。请核对材料顺序、原文、数字位置、目标范围及更正记录。")
