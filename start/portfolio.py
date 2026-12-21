"""Traceable project-level review of several independently supplied documents."""
import csv,io,re
from analysis_engine import assess,sentences

def normalize(name,text):
    if not isinstance(name,str) or not re.fullmatch(r'[^/\\\x00-\x1f]{1,160}',name):raise ValueError('文件名无效')
    if not name.lower().endswith(('.txt','.md','.csv','.docx','.pdf')):raise ValueError('不支持的材料类型')
    if not isinstance(text,str) or not text.strip() or len(text)>60000:raise ValueError('请核对材料长度')
    text=text.replace('\r\n','\n').replace('\r','\n')
    if name.lower().endswith('.csv'):
        reader=csv.reader(io.StringIO(text),strict=True)
        header=next(reader)
        if not header or len(set(header))!=len(header) or not all(k.strip() for k in header):raise ValueError('表头不能为空或重复')
        lines=[]
        for row in reader:
            if len(row)!=len(header) or any('\n' in x for x in header+row):raise ValueError('请核对 CSV 的行列')
            lines.append('，'.join(k.strip()+'：'+v.strip() for k,v in zip(header,row)))
        if not lines:raise ValueError('没有测量记录')
        return '\n'.join(lines)
    return text

def tag(q,key):
    m=re.search(r'(?:^|[，,。\s])(?:'+key+r')\s*[:：]\s*([^，,。；;\n]+)',q)
    return m[1].strip() if m else ''

def timekey(q):
    m=re.search('入班|结课|前测|后测|开课前|第[一二三四五六七八九十0-9]+周',q)
    return tag(q,'时点|测量时间') or (m[0] if m else '未注明')

def metric(q):
    return tag(q,'指标|技能'),tag(q,'组别|班级|批次'),timekey(q)

def scope(q):
    return metric(q)[:2]+('通过' if '通过人数' in q or re.search(r'人通过',q) else '达标',)+(tag(q,'口径|统计范围'),)

def count(q):
    if re.search('未达标|未通过|不达标|未合格|不超过|至多|最多|下降|增加|减少|超过|不足|不低于',q):return None
    m=re.findall(r'(?:达标|通过)(?:人数)?(?:为|共|有|：|:)?\s*(\d+)\s*人|(\d+)\s*人(?:达标|通过)',q)
    if len(m)==1:return int(m[0][0] or m[0][1])
    n=tag(q,'达标人数|通过人数')
    if n.isdecimal():return int(n)
    return None

def rank(t):
    if t in ('入班','开课前','前测'):return 0
    if t in ('结课','后测'):return 10000
    m=re.fullmatch('第([一二三四五六七八九十0-9]+)周',t)
    if m and m[1].isdigit():return int(m[1])
    if m and len(m[1])==1:return '一二三四五六七八九十'.index(m[1])+1
    return 20000

def compare(e):
    results={}
    for r in e['outcome']:
        q=r['quote'];n=count(q)
        if n is not None:results.setdefault((scope(q),timekey(q)),[]).append((n,r))
    lines=[]
    for g in e['goal']:
        q=g['quote'];target=count(q)
        if target is None or '至少' not in q or not scope(q)[0]:continue
        vals=results.get((scope(q),timekey(q)),[])
        nums={n for n,_ in vals}
        base='第%d句 · %s，%s至少 %d 人'%(g['id'],scope(q)[0],timekey(q),target)
        if timekey(q)=='未注明' or not vals:msg='缺少相同时点的可比记录。'
        elif len(nums)!=1:msg='记录不一致，暂停判断。'
        else:
            actual=next(iter(nums))
            msg='实测记录为 %d 人，%s。请确认人群、去重和测量标准一致。'%(actual,'数字达到目标值' if actual>=target else '低于目标值')
        if vals:msg+=' 对照第'+'、'.join(str(r['id']) for _,r in vals)+'句。'
        lines.append(base+'。'+msg)
    return lines

def combine(docs,model):
    if not isinstance(docs,list) or not 2<=len(docs)<=8:raise ValueError('请选择 2 至 8 份文件')
    names=set();seen=set();origins={};parts=[];metadata=[];identities=[set(),set(),set()]
    for d in docs:
        name=d['name'];text=normalize(name,d['text'])
        if name.casefold() in names or text.strip() in seen:raise ValueError('文件名或正文重复，请检查后重新选择')
        names.add(name.casefold());seen.add(text.strip())
        for j,key in enumerate(('项目名称','项目代号','期次')):
            values=set(re.findall(r'(?:^|[，,])(?:'+key+r')\s*[:：]\s*([^，,。；;\n]+)',text,re.M))
            identities[j].update(x.strip() for x in values if x.strip())
        for line,value in enumerate(text.splitlines(),1):
            parts.append(value);origins[len(parts)]=(name,line)
        metadata.append(name)
    if any(len(x)>1 for x in identities):raise ValueError('项目名称、代号或期次不同，请分开处理')
    text='\n'.join(parts)
    rows=sentences(text)
    for r in rows:r['file'],r['localLine']=origins[r['line']]
    data=assess(text,model,rows)
    e=data['evidence']
    data.update(sources=rows,files=metadata,comparison=compare(e),timeline=sorted(e['delivery']+e['outcome'],key=lambda x:rank(timekey(x['quote']))))
    return data
