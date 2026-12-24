"""Local, single-project MCP stdio server. No network, shell or model-selected paths."""
import sys
import json
import re
from pathlib import Path
from verified_report import render, unique, check, FieldError, number

OBJECT = {"type":"object"}
TEXT = {"type":"string"}
def tool(name, desc, fields):
    return dict(name=name,description=desc,inputSchema=dict(type="object",properties=fields,
                required=list(fields),additionalProperties=False))

TOOLS = [
    tool("verify", "按 verified-report.md 传 mapping，原句可用只含一个数字的唯一字符串。签到人次须列入 facts。明确配对通过数据时在 mapping 中加 paired，其 total、before、after 分别引用样本量、前测通过、末测通过原文。", {"mapping":OBJECT}),
    tool("deliver", "核算后生成报告。不写达标、未达、待核、尖括号或实绩。quarters 四条字符串各不超过180字，写负责人、行动、取证、指标、停续条件。基线先于试点。每季时间只在开头用【查档20+复核10】格式列任务和整数分钟，不另写工时。", {
        "background":TEXT,"pathway":TEXT,"limits":TEXT,"governance":TEXT,
        "options":TEXT,"quarters":{"type":"array","items":TEXT,"minItems":4,"maxItems":4}
    })
]


def resolve(docs, value, field):
    if isinstance(value, list):
        return value
    if isinstance(value, str) and len(re.findall(r'[0-9]+(?:[.][0-9]+)?',value)) == 1:
        indices = [i for i,s in enumerate(docs,1) if value in s]
        if len(indices)==1:
            return [indices[0],value,1]
    raise FieldError(field+"须使用含单个数字的唯一连续原句。")


def normalize(docs, m):
    for i,g in enumerate(m["goals"],1):
        for k in ("total","target","tested","passed"):
            g[k] = resolve(docs,g[k],f"目标{i}的{k}")
            if k!="target" or g["kind"]=="count":
                unit_check(docs,g[k],g["unit"],f"目标{i}的{k}")
        if g["correction"]:
            ref=resolve(docs,g["correction"]["amount"],"更正数")
            unit_check(docs,ref,g["unit"],f"目标{i}的更正数")
    for i,f in enumerate(m["facts"],1):
        f["value"] = resolve(docs,f["value"],f"实录{i}")
    return m


def unit_check(docs,ref,unit,field):
    number(docs,ref)
    idx,q,slot=ref
    end=docs[idx-1].index(q)+list(re.finditer(r"[0-9]+(?:\.[0-9]+)?[%％]?",q))[slot-1].end()
    tail=docs[idx-1][end:].lstrip()
    allowed=("名","人","位") if unit=="人" else (unit,)
    if not tail.startswith(allowed) or tail.startswith("人次"):
        raise FieldError(f"{field}的原文单位不是{unit}。请查找本目标自己的全体和考核范围，不能借用其他目标人数。")


def monthly_limit(docs):
    caps=set()
    for s in docs:
        for n,u in re.findall(r"每月(?:只有|仅有|仅)?(?:一次)?(?:共)?\s*(\d+|[一二两三四五六七八九十])\s*(小时|分钟)",s):
            v=int(n) if n.isdecimal() else "零一二三四五六七八九十".index(n.replace("两","二"))
            caps.add(v*(60 if u=="小时" else 1))
    if len(caps)>1:raise FieldError("月度时间存在多个口径，先核实可调时间。")
    return next(iter(caps),None)


def schedule(text,index,limit):
    text=prose(text,f"quarters 第{index}季度")
    m=re.fullmatch(r"【([^】]+)】(.+)",text)
    if not m or re.search(r"分钟|小时|人时",m[2]):
        raise FieldError("每季开头用【查档20+复核10】格式写任务和分钟数，后文不再写工时。")
    tasks=[]
    for term in re.split(r"[+＋]",m[1]):
        match=re.fullmatch(r"\s*([\u4e00-\u9fff]{1,20})\s*([1-9]\d{0,3})\s*",term)
        if not match:raise FieldError("工时请用【查档20+复核10】的格式，不写单位和总数。")
        tasks.append((match[1],int(match[2])))
    total=sum(v for _,v in tasks)
    if limit is not None and total>limit:
        raise FieldError(f"第{index}季度代表月超出{limit}分钟。各季均按单月会议时间分配，不乘人数。")
    return m[2].strip()+"\n\n代表月拟用时间  " + "、".join(f"{k}{v}分钟" for k,v in tasks)+f"，合计{total}分钟。"


def supplemental(docs, mapping):
    paired = mapping.pop("paired",None)
    attendance = set()
    for i,doc in enumerate(docs[1:],2):
        for m in re.finditer(r"(?:^|[。；\n，])\s*签到(?:累计|共|合计)?\s*([0-9]+)人次", doc):
            attendance.add((i,m.start(1)))
    for f in mapping["facts"]:
        if f["unit"]=="人次":
            idx,q,slot=f["value"]
            number(docs,f["value"])
            offset=list(re.finditer(r"[0-9]+(?:\.[0-9]+)?[%％]?",q))[slot-1].start()
            attendance.discard((idx,docs[idx-1].index(q)+offset))
    if attendance:
        raise FieldError("请核对材料中的签到人次，在 facts 补入对应原句。")
    if paired is None:
        if any(re.search(r"\d+人.{0,15}配对.{0,12}前测\d+人通过.{0,12}(?:末测|后测)\d+人通过",s) for s in docs[1:]):
            raise FieldError("发现配对通过数据。请核实同一批人后在 mapping 增加 paired，提供 total、before、after 原句。")
        return ""
    check(set(paired)=={"total","before","after"},"配对字段")
    refs=[resolve(docs,paired[k],k) for k in ("total","before","after")]
    values=[number(docs,x) for x in refs]
    n,b,a=[v[0] for v in values]
    if not (n>0 and 0<=b<=n and 0<=a<=n and len(set(x[0] for x in refs))==1 and refs[0][0]>1
            and len(set(v[1] for v in values))==3 and "配对" in docs[refs[0][0]-1]
            and "前测" in refs[1][1] and re.search("末测|后测",refs[2][1])):
        raise FieldError("请检查同一份配对记录内样本量与两次通过人数。引用中应有前测和末测或后测字样。")
    return (f"\n\n### 配对样本变化\n\n同组{n}人，前测通过{b}人（{b/n:.1%}），末测通过{a}人（{a/n:.1%}），"
            f"净变化{(a-b)*100/n:+.1f}个百分点。只反映可配对者，不能推及全体或据此认定因果。"
            "\n\n样本、前测、末测取数位置依次为"+"、".join(v[1] for v in values)+"。")


def prose(s,field):
    check(isinstance(s,str) and 3<=len(s.strip())<=2400,"叙述为空或过长")
    if re.search(r'达标|未达|待核|[0-9]+\s*(?:人次|人通过|人未通过)|[<>]',s):
        raise FieldError(field+" 含受限字样。删去“达标”“未达”“待核”、尖括号和重复实绩。")
    return re.sub(r'([\\|*#_!\[\]\x60])',r'\\\1',' '.join(s.split()))


class Session:
    def __init__(self, files, dest):
        check(1<=len(files)<=8 and len(set(files))==len(files),"材料数量")
        self.files, self.dest = files,dest
        self.ready = None
        self.done = False

    def read(self):
        docs=[]
        for p in self.files:
            check(p.suffix.lower() in ('.txt','.md','.csv') and p.is_file() and not p.is_symlink()
                  and p.stat().st_size<=1000000,"材料无效")
            docs.append(p.read_text('utf-8-sig'))
        return docs

    def call(self,name,args):
        if name=="verify":
            self.ready=None
        if self.done:
            raise FieldError("报告已交付，本次会话不再写入。")
        if name=="verify":
            check(set(args)=={"mapping"},"仅传 mapping")
            docs=self.read()
            m=normalize(docs,args["mapping"])
            extra=supplemental(docs,m)
            block=render(docs,m)+extra
            cap=monthly_limit(docs)
            self.ready=(docs,block,cap)
            budget=f"每季代表月最多{cap}分钟，不乘人数。" if cap is not None else "工时上限待确认。"
            return block+"\n核算完成。复查原文后调用 deliver。"+budget+"四季分别以【任务甲20+任务乙10】开头，其余文字不写工时。"
        if name!="deliver" or not self.ready:
            raise FieldError("尚无成功核算，请先调用 verify。")
        docs,block,cap=self.ready
        if docs!=self.read():
            self.ready=None
            raise FieldError("资料已变化，请重新读取并核算。")
        check(set(args)==set(TOOLS[1]["inputSchema"]["required"]),"交付字段不完整")
        actions=args["quarters"]
        check(type(actions) is list and len(actions)==4,"需四个季度")
        baseline=next((i for i,t in enumerate(actions) if re.search("基线|前测",t)),None)
        pilot=next((i for i,t in enumerate(actions) if re.search("试行|启动试点|开展试点|实施试点",t)),None)
        if pilot is not None and (baseline is None or pilot<baseline):
            raise FieldError("请在试行前安排基线采集，调整 quarters 顺序。")
        def field(k):return prose(args[k],k)
        chunks=["# 项目结项复盘与下一期建议","核算初稿 · 供项目负责人复核，不作审计或背书。",
                "## 项目回顾",field("background"),"## 改变如何发生",field("pathway"),block,
                "## 证据能说明什么",field("limits"),"## 制度与执行",field("governance"),
                "## 服务改进与取舍",field("options"),"## 下一期行动安排"]
        for i,item in enumerate(actions,1):
            chunks.extend([f"### 第{i}季度",schedule(item,i,cap)])
        if cap is None:chunks.append("月度工时上限待确认，以上时间分配暂缓执行。")
        chunks.append("材料编号按本次授权文件的输入顺序排列。建议与解释来自宿主模型，需对照原件复核。")
        report="\n\n".join(chunks)+"\n"
        with self.dest.open('x', encoding='utf8') as f:
            f.write(report)
        self.done=True
        return "已在授权目录新建 SIA-report.md，含核算表和四季度行动建议。请提示用户复核原件。"


def handle(session,method,p):
    if method=="initialize":
        return dict(protocolVersion=p["protocolVersion"],capabilities={"tools":{}},serverInfo=dict(name="sia",version="3.5.3"))
    if method=="tools/list":return {"tools":TOOLS}
    if method=="ping":return {}
    if method!="tools/call":raise KeyError(method)
    error=True
    try:
        text=session.call(p["name"],p.get("arguments",{}))
        error=False
    except FieldError as exc:text=str(exc)
    except FileExistsError:text="同名文件存在，已停止，未覆盖。"
    except OSError:text="本机文件读写失败，请检查授权位置和文件。"
    except (TypeError,ValueError,ArithmeticError,IndexError,KeyError,AttributeError):
        text="输入无效。核对字段、单位、分母、已测与通过数量、修订来源及交付格式。"
    return dict(isError=error,content=[dict(type="text",text=text)])


if __name__=="__main__":
    if len(sys.argv)<3:sys.exit("参数为输出目录及依次授权的纯文本文件，第一份为方案。")
    session=Session([Path(x) for x in sys.argv[2:]],Path(sys.argv[1])/'SIA-report.md')
    for line in sys.stdin.buffer:
        ident=None
        try:
            msg=json.loads(line,object_pairs_hook=unique)
            if "id" not in msg:continue
            ident=msg["id"]
            reply={"result":handle(session,msg["method"],msg.get("params",{}))}
        except KeyError:reply={"error":{"code":-32601,"message":"Method not found"}}
        except Exception:reply={"error":{"code":-32600,"message":"Invalid request"}}
        print(json.dumps(dict(jsonrpc="2.0",id=ident,**reply)),flush=True)
