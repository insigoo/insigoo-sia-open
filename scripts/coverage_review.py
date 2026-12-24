"""Shared checks after verifying numerical references."""
import re
from verified_report import FieldError
from fractions import Fraction

def interval(steps):
    if not steps or len({r[0] for r in steps})!=len(steps):raise ValueError('需非空且唯一的环节编号')
    if any(v not in ('有','无','待核') for _,v in steps):raise ValueError('证据状态无效')
    def band(h):
        ratio=Fraction(h,len(steps))
        return str(ratio),[(0,5),(6,10),(11,15),(16,20),(21,25)][min(4,int(ratio*5))]
    n=sum(v=='有' for _,v in steps)
    return band(n),band(n+sum(v=='待核' for _,v in steps))

def verified_links(a,m,docs=()):
    """Use only the verified goal and activity records, never model-provided source text."""
    links=a.get('links')
    if not isinstance(links,list) or not links:raise FieldError('请在assessment.links逐行标明关键转化和依据。')
    a.pop('coverageRange',None)
    sources={}
    for i,f in enumerate(m['facts'],1):
        sources['活动'+str(i)]=('实录·'+f['name'],f['value'])
    for i,g in enumerate(m['goals'],1):
        sources['考核'+str(i)]=(g['name']+'·已测',g['tested'])
        c=g['correction']
        sources['结果'+str(i)]=(g['name']+('·更正后' if c else '·符合'),c['amount'] if c else g['passed'])
    names=set()
    used=set()
    rows=[]
    for pair in links:
        if type(pair)!=list or len(pair)!=2:raise FieldError('links每项是[转化名称,依据代号]。')
        label,key=pair
        if not isinstance(label,str) or not 2<=len(label.strip())<=100 or label.strip() in names:
            raise FieldError('转化名称应清楚且不重复。')
        names.add(label.strip())
        if re.search(r'(?:活动|考核|结果)[0-9]',label):raise FieldError('转化名称只写用户能读懂的具体改变，不要写编号。')
        if key=='待核':
            rows.append([label,'待核'])
            continue
        if key=='缺证':
            rows.append([label,None])
            continue
        if key not in sources or key in used:
            raise FieldError('依据重复或不存在。每个依据只用一次，第二项考核引用考核2。限 '+str(list(sources))+' 或缺证。')
        if key.startswith('考核'):
            proof=a.get('participationGoals',{}).get(key)
            if not (docs and isinstance(proof,str) and 6<=len(proof)<=200 and proof in docs[0]
                    and re.search(r'参加|参与|接受|完成',proof) and re.search(r'考核|筛查|测评',proof)
                    and re.search(r'至少|不少于|目标|达到',proof) and re.search(r'[0-9一二三四五六七八九十]+[人户名%％]',proof)):
                raise FieldError('参加考核通常是样本量，和成果合并。若参与本身有独立目标，需在 participationGoals 中按考核代号给出方案原句。')
        used.add(key)
        name,ref=sources[key]
        if not isinstance(ref,list) or len(ref)!=3:raise FieldError('先完成原文引用核查。')
        i=ref[0]
        if key.startswith('结果') and m['goals'][int(key[2:])-1]['correction']:
            j=m['goals'][int(key[2:])-1]['passed'][0]
            loc=f'材料{j}及更正材料{i}'
        else:loc=f'材料{i}'
        if re.search('长期|持续|半年|保持|迁移|日常应用|推广',label):
            raise FieldError('期末记录不能证明后续保持或长期改变。需长期跟踪的环节应填缺证。')
        if key.startswith('考核') and not re.search('受测|(?:参加|参与|完成|接受).{0,15}考核|考核覆盖|考核人数|考核数量|接受测量',label):
            raise FieldError('考核数据只能证明参与测量，不能证明取得成果；能力变化请引用对应结果。')
        rows.append([label,name+'（'+loc+'）'])
    states=[(label,'无' if source is None else '待核' if source=='待核' else '有') for label,source in rows]
    low,high=interval(states)
    h,n=len(used),len(rows)
    pending=sum(state=='待核' for _,state in states)
    if pending:
        if a.get('points') is not None or a.get('coverage') is not None:
            raise FieldError('仍有待核环节，请将 points 和 coverage 均置为 null，说明需要补充什么材料。')
        a['coverageRange']=[h,h+pending,n,list(low[1]),list(high[1])]
    elif a.get('points') is not None:
        lo,hi=low[1]
        if a.get('coverage')!=[h,n] or not lo<=a['points'][2]<=hi:
            raise FieldError(f'按清单重新计算，coverage 必须为 [{h},{n}]，points 第三个数必须在 {lo} 至 {hi} 内；请据原件核实并同步修改理由。')
    a['linkRows']=rows

def review_notices(docs):
    for i,doc in enumerate(docs[1:],2):
        for line in doc.splitlines():
            if re.search(r'撤回|作废',line) and re.search(r'整条|整行|整份|误贴|无效记录|全部实测',line) and not re.search(r'未撤回|无需撤回|未作废',line):
                raise FieldError(f'材料{i}提到整条记录可能已失效。请先核对期次和替代记录，不能把撤回当成零人通过。')
