"""Offline multi-unit review. Only compare facts mapped to one scope."""
import re, json, datetime as dt
from decimal import Decimal
from pathlib import Path

def require(ok):
    if not ok:
        raise ValueError('请检查字段、来源、编号和路径依赖。')

def label(x):
    return isinstance(x,str) and bool(x.strip())

def amount(x):
    require(type(x) in (str,int) and re.fullmatch(r'-?\d+(?:\.\d{1,2})?',str(x)))
    return Decimal(str(x))

def review(doc):
    require(doc.get('schema')=='sia-multi/1' and label(doc['scope']))
    issues=[]
    def note(kind,subject,msg,ref):
        issues.append(dict(kind=kind,subject=subject,message=msg,ref=ref))
    groups={}
    for item in doc['indicators']:
        name=item['name']
        require(label(name) and name not in groups and label(item['unit']))
        groups[name]=dict(name=name,unit=item['unit'],plan=[],actual=[],refs=[],keys=set(),keyspace=None,duplicates=0)
    for row in doc['facts']:
        name,ref=row['name'],row['ref']
        require(name in groups and label(ref) and label(row['unit']))
        g=groups[name]
        if row['scope']!=doc['scope'] or row['unit']!=g['unit']:
            note('范围',name,'期次或单位不匹配，已排除。',ref)
            continue
        role=row['role']
        require(role in ('plan','actual','register'))
        value=row['value']
        if value is None:
            note('空白',name,'没有可用数值，不能写成零。',ref)
            continue
        if role=='register':
            require(label(row['keyspace']) and isinstance(value,list) and all(label(k) for k in value))
            g['keyspace']=g['keyspace'] or row['keyspace']
            require(g['keyspace']==row['keyspace'])
            old=len(g['keys'])
            g['keys'].update(k.strip() for k in value)
            g['duplicates']+=len(value)+old-len(g['keys'])
            g.setdefault('registers',[]).append(ref)
        else:
            require(type(value)==int and value>=0)
            g[role].append(value)
        g['refs'].append(ref)
    for g in groups.values():
        keys=g.pop('keys')
        if g['keyspace']:g['actual'].append(len(keys))
        for field in ('plan','actual'):
            vals=sorted(set(g[field]))
            g[field+'Values']=vals
            g[field]=vals[0] if len(vals)==1 else None
        p,a=g['plan'],g['actual']
        if max(len(g['planValues']),len(g['actualValues']))>1:
            g['status']='冲突'
            note('数值',g['name'],'同范围目标或实绩不一致，保留各版本。','、'.join(g['refs']))
        elif p is None:g['status']='缺目标'
        elif a is None:g['status']='待补证'
        else:g['status']='达到' if a>=p else '未达'
    for interval in doc.get('periods',[]):
        require(label(interval['ref']))
        try:
            start,end=[dt.date.fromisoformat(interval[k]) for k in ('start','end')]
            if end<start:raise ValueError
        except (ValueError,TypeError):
            note('日期','项目周期','日期不存在或先后颠倒，请查签署版本。',interval['ref'])
    checks=[]
    for check in doc.get('money',[]):
        title,ref=check['name'],check['ref']
        require(label(title) and label(ref) and check['parts'])
        parts=check['parts']
        if None in parts:
            note('金额',title,'分项资料不全，暂停加总。',ref)
            continue
        total=sum(map(amount,parts))
        recorded=check['recorded']
        delta=None if recorded is None else total-amount(recorded)
        checks.append(dict(name=title,ref=ref,total=f'{total:,.2f}',recorded='空白' if recorded is None else f'{amount(recorded):,.2f}',delta='待补' if delta is None else f'{delta:,.2f}'))
        if delta is None or delta!=0:
            note('金额',title,'合计为空，请补核。' if delta is None else f'复算减原列为 {delta:,.2f} 元。',ref)
    ordered=[]
    seen=set()
    todo=list(doc['paths'])
    while todo:
        for x in todo:
            if not set(x['needs'])<=seen:continue
            require(label(x['name']) and x['name'] not in seen and all(label(x[k]) for k in ('when','action','why','condition','test','ref')))
            require(x['metrics'] and set(x['metrics'])<=groups.keys())
            ordered.append(dict(**x,pending=[m for m in x['metrics'] if groups[m]['status'] not in ('达到','未达')]))
            seen.add(x['name'])
            todo.remove(x)
            break
        else:raise ValueError('路径有循环或找不到前置路径。')
    return dict(scope=doc['scope'],indicators=list(groups.values()),checks=checks,issues=issues,paths=ordered)

if __name__=='__main__':
    import sys
    print(json.dumps(review(json.loads(Path(sys.argv[1]).read_bytes())),ensure_ascii=False,indent=2))
