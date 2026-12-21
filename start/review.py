"""Local preview CLI for a single fictional source. Writes only to new files."""
from pathlib import Path
import argparse,json,zipfile
from analysis_engine import assess,local_model

def extract(p):
    if p.stat().st_size>5000000:raise ValueError('请选择不超过 5 MB 的文件。')
    kind=p.suffix.lower()
    if kind in ('.txt','.md','.csv'):return p.read_text(encoding='utf-8-sig')
    if kind=='.docx':
        from xml.etree import ElementTree as ET
        with zipfile.ZipFile(p) as z:
            item=z.getinfo('word/document.xml')
            if item.file_size>8000000:raise ValueError('Word 正文过大。')
            raw=z.read(item)
        if b'<!DOCTYPE' in raw or b'<!ENTITY' in raw:raise ValueError('不支持含有实体声明的文档。')
        w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
        return '\n'.join(''.join(t.text or '' for t in para.iter(w+'t')) for para in ET.fromstring(raw).iter(w+'p'))
    if kind=='.pdf':
        from pypdf import PdfReader
        reader=PdfReader(p)
        if len(reader.pages)>40:raise ValueError('请提供 40 页内的文本 PDF。')
        pages=[page.extract_text() for page in reader.pages]
        if not pages or not all(x and x.strip() for x in pages):raise ValueError('存在无法提取文字的页面，请先核对文字版。')
        return '\n'.join(pages)
    raise ValueError('需要 TXT、MD、DOCX 或文本 PDF。')

def render(d):
    out=['SIA 项目初评 · '+d['model'],'仅供自查。原句由模型归类，模型推测单列，初步判断由规则生成。未核实原件，不给分。','']
    if 'files' in d:
        from portfolio import timekey
        out+=['合并材料　'+'、'.join(d['files']),'请核对是否同一项目、同一期次。行号按提取文本计算，CSV 从第一条数据起算。','']
    titles=dict(need='项目要解决的问题',people='服务对象',goal='原定目标',action='计划活动',measure='测量安排',mechanism='原文提到的改变过程',delivery='交付记录',outcome='成果记录（待核）',voice='反馈',risk='风险提示',policy='制度线索',execution='执行依据（待核）',conflict='需要核对的计数')
    for k,items in d['evidence'].items():
        if items and k!='conflict':out.append(titles[k])
        if k=='conflict':continue
        for x in items:
            origin=x['file']+' · ' if 'file' in x else ''
            out.append('第%d句（%s第%d行）　%s'%(x['id'],origin,x.get('localLine',x['line']),x['quote']))
    if d.get('timeline'):
        out+=['','实施与测量时间线 · 未知时点另列，需核对先后']
        for x in d['timeline']:out.append('%s · 第%d句 · %s'%(timekey(x['quote']),x['id'],x['quote']))
    if d.get('comparison'):out+=['','原承诺与实测对照',*d['comparison']]
    elif 'files' in d:out+=['','尚未找到能直接对照的最低人数目标，请核对指标、目标值和时间。']
    if d.get('goalReviews'):
        out+=['','逐项目标复核 · 请先确认引用的活动和测量是否对应']
        for goal,item in zip(d['evidence']['goal'],d['goalReviews']):
            out+=['','第%d句　%s'%(item['goal'],goal['quote']),*item['notes'],'改进建议 · '+item['suggestion']]
    h=d.get('hypothesis')
    if h:out+=['','改变路径推测 · 需向项目组确认，依据第'+'、'.join(map(str,h['refs']))+'句','可能怎样起作用　'+h['path'],'依赖的条件　'+h['condition'],'建议怎样检验　'+h['test']]
    out+=['','当前判断与改进建议']+[' · '.join(x) for x in d['checks']]
    if d['questions']:out+=['','优先核对']+d['questions']
    if 'sources' in d:
        used={x['id'] for group in d['evidence'].values() for x in group}
        other=[x for x in d['sources'] if x['id'] not in used]
        if other:out+=['','另请对照未分类的原文位置']+['第%d句（%s · 第%d行）'%(x['id'],x['file'],x['localLine']) for x in other]
    else:out+=['','另有 %d 句没有归类，请对照原文。'%d['unclassified']]
    return '\n'.join(out)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('source',type=Path,nargs='+');a.add_argument('dest',type=Path)
    a.add_argument('--model',default='qwen2.5:7b')
    args=a.parse_args()
    from portfolio import combine
    docs=[dict(name=p.name,text=extract(p)) for p in args.source]
    args.dest.mkdir(exist_ok=False,parents=True)
    with local_model(args.model) as model:
        d=combine(docs,model) if len(docs)>1 else assess(docs[0]['text'],model)
    text=d['intake']['text']
    for name,x in [('intake',d['intake']),('review',d)]:
        (args.dest/(name+'.json')).write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf8')
    (args.dest/'review.txt').write_text(render(d),encoding='utf8')
    (args.dest/'source.txt').write_bytes(text.encode('utf8'))
