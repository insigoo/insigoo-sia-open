"""Temporary number IDs. A reference always resolves back to its original character offset."""
import re
from verified_report import FieldError,number
NUM=re.compile(r'[0-9]+(?:[.][0-9]+)?[%％]?')

def catalog(docs):
    refs={}
    annotated=[]
    for i,doc in enumerate(docs,1):
        if re.search(r'〔E\d+〕',doc):raise FieldError('原文标记冲突。')
        marks=list(NUM.finditer(doc))
        parts=[]
        pos=0
        for j,m in enumerate(marks):
            if len(refs)>=1400:raise FieldError('数字过多，请拆分项目期次。')
            left=max(marks[j-1].end() if j else 0,m.start()-42,doc.rfind('\n',0,m.start())+1)
            right=min(marks[j+1].start() if j+1<len(marks) else len(doc),m.end()+42,doc.find('\n',m.end()) if '\n' in doc[m.end():] else len(doc))
            q=doc[left:right].strip()
            if len(q)<3 or doc.count(q)!=1:continue
            ref=[i,q,1]
            try:_,loc=number(docs,ref,m.group().endswith(('%','％')))
            except ValueError:continue
            if loc!=f'材料{i}第{m.start()+1}字':continue
            key=f'E{len(refs)+1}'
            refs[key]=ref
            parts.extend([doc[pos:m.start()],'〔'+key+'〕',m.group()])
            pos=m.end()
        annotated.append(''.join(parts)+doc[pos:])
    return annotated,refs

def role(ref):
    q=ref[1]
    m=NUM.search(q)
    left=re.split(r'[。；，、]',q[:m.start()])[-1]
    right=re.split(r'[。；，、]',q[m.end():])[0]
    if re.match('年月|[年月日时分秒]',right):return '日期'
    if re.match('(?:人|名|位|个|家|站|所|户|件|台)(?:需要提示|需提示|靠提示|经提示|未通过|未完成|未测|缺测|不合格|未符合|未参加|未达|需协助|由他人代)',right) or re.search('未通过|未完成|未测|缺测|需要提示|不合格',left):return '未符合或缺测'
    if re.search('人次|签到',left+right):return '参与量'
    if re.search('至少|不低于|目标为',left):return '目标'
    if re.search('全体|总共|总数',left) or re.match('(?:人|名|位|个|家|站|所|户|件|台)[^，。]{0,12}中$',right):return '全体'
    if re.match('(?:人|名|位|个|家|站|所|户|件|台)(?:受测|完成考核|参加考核)',right):return '已测'
    if re.match('(?:人|名|位|个|家|站|所|户|件|台)(?:独立|通过|无提示|合格|符合)',right):return '符合'
    return '需读上下文'

def bind(m,refs,docs):
    def get(k):
        if type(k)!=str or k not in refs:raise FieldError('必须引用资料中存在的 E 编号。')
        return refs[k]
    if m.get('period') in refs:
        idx,q,_=get(m['period'])
        match=NUM.search(q)
        pos=docs[idx-1].index(q)+match.start()
        dates=[item.group() for item in re.finditer(r'(?<![0-9])[0-9]{1,2}月[0-9]{1,2}日',docs[0]) if item.start()<=pos<item.end()]
        if idx!=1 or len(dates)!=1:raise FieldError('截止日需要来自方案的确切月日。')
        m['period']=dates[0]
    seen=set()
    for g in m['goals']:
        if g['target']==g['total']:raise FieldError('最低目标和全体不能使用同一处证据。')
        if g['passed'] in (g['total'],g['tested']) and not re.search('全部|全员|均已|均通过|均符合',get(g['passed'])[1]):
            raise FieldError('初报通过数不能兼作全体或已测数，请另找完整范围。')
        for k in ('target','total','tested','passed'):
            typ=role(get(g[k]))
            if typ in ('日期','参与量','未符合或缺测') or (typ=='符合' and k in ('total','tested')) or (typ in ('目标','全体','已测') and k=='passed'):
                raise FieldError(f"{g[k]} 为{typ}，不能当作 {k}。")
            if k in ('target','passed'):
                if g[k] in seen:raise FieldError('目标或通过记录重复，需分开核验。')
                seen.add(g[k])
            g[k]=get(g[k])
        if g['correction'] is not None:
            c=g['correction']
            ref=get(c['amount'])
            idx,q,_=ref
            doc=docs[idx-1]
            start=doc.index(q)
            sentence=re.split('[。！？\n]',doc[:start])[-1]+q+re.split('[。！？\n]',doc[start+len(q):])[0]
            if re.search('补考后|辅导后|补教后|新增测量|重新考核后',sentence):
                raise FieldError('后续新测不得回填原期。')
            c['amount']=ref
    for f in m['facts']:f['value']=get(f['value'])
    if m.get('paired') is not None:
        m['paired']={k:get(v) for k,v in m['paired'].items()}
    return m
