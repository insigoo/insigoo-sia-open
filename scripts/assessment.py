"""Render structured host judgments separately from verified target arithmetic."""
import re
from html import escape
from verified_report import FieldError

QUESTIONS=[["受益群体是否明确？","列出服务地区、对象特征和筛选条件。单个故事不能代表整个群体。"],["项目目标能否验证？","补充变化指标、目标值和验证时间，说明如何核实。"],["能否区分产出与成果？","分别记录交付数量与受益方发生的变化。计划不能替代已有成效。"],["行动如何带来成果？","解释活动、中间机制与成果的联系。问题成因不能代替项目机制。"],["核心假设是否写明？","说明干预生效的前提、参数和验证办法。预算合规条款不计入。"],["目标、方法和行动是否一致？","为每个目标匹配方法和具体行动，检查遗漏。"],["成果声明有证据吗？","提供本项目的测量记录或推论依据，区分外部数据。"],["没有这个项目会怎样？","说明既有政策、替代服务以及仍未满足的需求。"],["受益方如何参与或反馈？","说明受益方参与决策或投诉响应流程。机构回访本身不足以证明参与。"],["是否识别潜在负面影响？","列出项目可能造成的伤害、监测办法和应对措施。"]]
GRADES={'A':'独立团队用可比对照检验了因果关系','B':'有可比的前后记录或第三方验证的内部数据','C':'有可复核的连续内部记录','D':'只有单次或描述性记录','E':'未找到可核查的成果证据'}
LIMITS={'A':(28,30),'B':(22,27),'C':(15,21),'D':(8,14),'E':(0,7)}
MAX=[25,30,25,20]
CSS="""
[data-view="governance"],[data-view="value"]{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr));gap:12px}
[data-sia] [data-view="governance"] li,[data-sia] [data-view="value"] li{background:#edf5f0;padding:12px}
[data-sia] h2{border-left:4px solid #22806a;padding-left:.6em}
[data-sia] ol{margin:0;padding:0;list-style:none}
[data-sia] li{padding:.55em 0;border-bottom:1px solid #dae7e1;break-inside:avoid}
[data-sia] meter{width:100%;height:1.35em;accent-color:#127467}
[data-sia] .field-title{font-weight:700}
[data-sia] strong{color:#8e4017}
[data-sia] .track{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;overflow:visible}
[data-sia] .track li{background:#edf5f0;padding:12px;border-top:3px solid #428378}
[data-sia] .track b{display:block;color:#115d51}
[data-sia] .number{font-size:1.4em;font-weight:700;color:#115d51}
@media screen and (max-width:760px){[data-sia] .track{grid-template-columns:1fr}}
@media print{[data-sia] .track li{padding:5px}[data-sia] li{padding:4px 0}[data-sia] p{margin:6px 0}}
"""
def require(test,why):
    if not test:raise FieldError(why)
def text(v):
    require(type(v)==str and 1<=len(v.strip())<=1200,'评估说明须为非空短句。')
    v=re.sub(r'^(?:受益者及实际价值|没有项目可能怎样|其他影响因素|下一步如何验证|可对外引用的结论|指标层次及定义|证据等级与来源|关键转化覆盖|样本工具频次与复核)[：:]\s*','',v.strip())
    v=re.sub(r'D[1-4]\s*(?:给|得|计|为)?\s*\d+\s*分[，、：:]?', '',v)
    return escape(v)
def seq(v,n,key):
    require(type(v)==list and len(v)==n,f'{key} 需要 {n} 项。')
    return v
def field(k,s):
    body=text(s)
    label,sep,rest=body.partition('　')
    if sep and len(label)<=32:
        sub=re.match(r'(逻辑完整性|目标方法一致性|假设风险|受益方视角)[：:]',rest)
        end=sub.end() if sub else 0
        body='<b class="field-title">'+label+sep+rest[:end]+'</b>'+rest[end:]
    return '<p data-field="'+k+'">'+body+'</p>'
def meter(v,m):
    return f'<meter min="0" max="{m}" value="{v}">{v}/{m}</meter>'
def panel(key,state,title,body):
    return f'<section data-sia="{key}" data-state="{state}"><h2>{title}</h2>{body}</section>'
def score(n,maxval):
    return f'<p class="number" data-score="{n:g}" data-max="{maxval}">{n:g} / {maxval} 分</p>'

def render(a,rows,goals):
    require(type(a)==dict,'需 assessment 对象。')
    required='path assumptions maturity checks review evidence points reasons value governance'
    missing=[k for k in required.split() if k not in a]
    require(not missing,'assessment 缺 '+','.join(missing))
    path=seq(a['path'],5,'path')
    labels=['投入','行动','交付','近期变化','长期影响']
    toc='<ol class="track" data-view="pathway">'+''.join(f'<li data-field="{key}"><b>{i}　{k}</b>{text(v)}</li>' for i,(k,v,key) in enumerate(zip(labels,path,['resources','action','basis','finding','next']),1))+'</ol>'
    times=seq(a.get('timeline',[path[1],path[3],path[4]]),3,'timeline')
    toc+='<h3>项目进展</h3><ol data-view="timeline">'+''.join(f'<li><b>{k}　</b>{text(v)}</li>' for k,v in zip(['计划','执行','后续'],times))+'</ol>'
    toc+=field('assumptions','需要验证的假设　'+a['assumptions'])
    toc=panel('toc','assessed','项目怎么帮助参与者发生改变？',toc)
    stage,why=seq(a['maturity'],2,'maturity')
    require(stage in ['萌芽期','基础期','进阶期','成熟期','待核'],'成熟度请使用手册的阶段名称。')
    reviews=seq(a['review'],4,'review')
    checks=seq(a['checks'],10,'checks')
    values=[]; detail=''
    for i,(q,pair) in enumerate(zip(QUESTIONS,checks),1):
        v,note=seq(pair,2,'checks 每题')
        require(v is None or (type(v) in (float,int) and v in [0,.5,1]),'设计快检只接受 0、0.5、1 或 null。')
        values.append(v)
        detail+=f'<li><b>{i}. {text(q[0])}</b>　'+('待核' if v is None else f'{v:g} 分 {meter(v,1)}')+f'<br>{text(note)}<br><small>核对标准　{text(q[1])}</small></li>'
    done=None not in values and stage!="待核"
    total=sum(v or 0 for v in values)
    tier='优先推进' if total>=6 else '补充复评' if total>=3 else '暂不推荐'
    l1=score(total,10)+field('finding','设计快检建议'+tier+'。') if done else field('gap','有题目尚待核对，暂不合计。')+field('finding','请先核实标为待核的项目。')
    l1+=field('rubric','设计快检只评材料能否说明设计。满分项建议由项目负责人核实。明确得 1 分，部分说明得 0.5 分，按判据不符合得 0 分。6 分起优先推进，3 至 5.5 分补充复评，低于 3 分暂不推荐。')
    l1+=field('maturity','项目成熟度建议为'+stage+'。'+why)
    for k,v in zip(['从活动到改变','目标与做法','容易失效的假设','参与者的看法'],reviews):
        l1+=field('basis',k+'　'+v)
    l1+=field('next','优先补充　'+next((v for n,v in checks if n is None or n==0),a['assumptions']))+'<ol data-view="design">'+detail+'</ol>'
    l1=panel('l1','assessed' if done else 'limited','设计质量如何？',l1)
    allowed=stage in ('基础期','进阶期','成熟期') or (done and (total>=6 or total>=3 and min(values[i] for i in [2,3,6])>=.5))
    ev=seq(a['evidence'],len(goals),'evidence 每目标')
    chart='';grades=[]
    for g,row,e in zip(goals,rows,ev):
        grade,reason=seq(e,2,'evidence 每项')
        require(grade in [*GRADES,'待核'],'逐目标证据等级 A 至 E 或待核。')
        if grade=='C':
            require(re.search(r'季度|逐季|每季|各季|季报|年度|逐年|每年|跨年|年报|[0-9]年|[Qq][1-4]',reason) and not re.search(r'无连续|未连续|缺少连续|仅一次|仅单次|无逐季|缺少逐季',reason),'C 级要有跨季度或年度的系统记录。复核和勘误不增加测量次数。请回看原件核实适用范围。')
        grades.append(grade)
        chart+=f'<li><b>{text(g["name"])}</b>　{row[5]} / {row[3]} {text(g["unit"])} · 目标 {text(row[2])} {meter(row[5],row[3])}'
        chart+=f'<p data-field="evidence">证据判断　{grade}　{GRADES.get(grade,"缺少判断依据")}。{text(reason)}</p></li>'
    reasons=seq(a['reasons'],4,'reasons')
    pts=a['points']
    rated=pts is not None
    grade=None
    if rated:
        require(allowed,'设计检查未满足成果评分条件。请改用 points:null 并说明原因。')
        core=a.get('core',[1,2] if len(grades)==2 else None)
        seq(core,2,'核心成果序号 core')
        require(all(type(i)==int and 1<=i<=len(grades) and grades[i-1]!='待核' for i in core) and core[0]!=core[1],'需两项不同且已定级的核心成果。')
        grade=max(grades[i-1] for i in core)
        pts=seq(pts,4,'points')
        require(all(type(v)==int and 0<=v<=m for v,m in zip(pts,MAX)),'四维分值超限。')
        require(LIMITS[grade][0]<=pts[1]<=LIMITS[grade][1],'证据分与较弱一项的等级不符。')
        if a.get('coverage') is not None:
            hits,count=seq(a['coverage'],2,'coverage')
            require(type(hits)==type(count)==int and count>0 and 0<=hits<=count,'重新核查覆盖节点数。')
            index=min(4,hits*5//count)
            low,high=[(0,5),(6,10),(11,15),(16,20),(21,25)][index]
            require(low<=pts[2]<=high,f'按覆盖比例第三维应在 {low} 至 {high} 分，请按原件核实。')
        n=sum(pts)
        rank='A' if n>=85 else 'B' if n>=70 else 'C' if n>=50 else 'D'
        if grade=='E':rank=max(rank,'C')
        title={'A':'深度验证','B':'量化可信','C':'指标初建','D':'需重新检查设计和测量'}[rank]
        head=score(n,100)+field('finding',f'成果评估初判为 {rank} 级，{title}。两项核心成果按较弱证据 {grade} 级判断。')
        head+=field('rubric','85 分起为 A，70 分起为 B，50 分起为 C，其余为 D。证据为 E 时最高为 C。临界值请人工复核，存在争议时从严取低。')
    else:
        head=field('finding','当前只核对各项目标，暂不合计成果分。')+field('gap',reasons[1])
    head+=field('rubric','评分衡量的是成果能否被可靠证明。项目完成率不直接换算成分数。各项分值由宿主按手册提出，程序复算合计和证据上限，需对照原件复核。')
    head+='<ol data-view="outcomes">'+chart+'</ol>'
    for i,(name,desc) in enumerate([('成果指标','量的是否是参与者的改变'),('证据强度','记录能否核实、比较'),('过程覆盖','关键环节有多少能用记录证明'),('测量方法','取样、工具、频次和复核是否可靠')]):
        lead=f'{pts[i]} / {MAX[i]} 分' if rated else f'满分 {MAX[i]} 分'
        head+=field('basis',f'{name} · {lead}　{desc}？'+reasons[i])
        if rated:head+=meter(pts[i],MAX[i])
    head+=field('next','复评时请保留测量日期、对象和原始记录，分别核对新进展与旧记录的更正。')
    if a.get('coverageRange'):
        h,top,n,low,high=a['coverageRange']
        require(not rated and a.get('coverage') is None,'待核时不能输出单一评分。')
        head+='<h3>还需要确认哪些记录？</h3>'
        head+=f'<p>共 {n} 个环节，已有 {h} 个能确认，另有 {top-h} 个待核。若这些记录都能确认，最多覆盖 {top} 个环节。</p>'
        head+=f'<p>按现有记录，过程覆盖对应 {low[0]}–{low[1]} 分。若全部核实，对应 {high[0]}–{high[1]} 分。暂不合计成果分。</p>'
        head+='<ol data-view="coverage">'+''.join('<li><b>'+text(label)+'</b>　'+text('需要补充对应的服务记录' if src=='待核' else src or '未找到本期记录')+'</li>' for label,src in a['linkRows'])+'</ol>'
    if rated and a.get('linkRows'):
        links=a['linkRows']
        count=sum(source is not None for _,source in links)
        require([count,len(links)]==a['coverage'],'覆盖清单与计分依据不一致。')
        head+='<h3>哪些环节有记录可查？</h3>'
        head+=f'<p>共列出 {len(links)} 个关键环节，其中 {count} 个有记录支持，覆盖率 {count/len(links):.1%}。这表示记录的完整程度，不能据此认定因果关系。</p>'
        head+='<ol data-view="coverage">'
        for label,source in links:
            head+='<li><b>'+text(label)+'</b><br>'+('缺少可核实的记录' if source is None else text(source))+'</li>'
        head+='</ol><small>请对照下方取数位置，核实环节划分和材料是否对应。遗漏或重复计算环节会影响分数。</small>'
    l2=panel('l2','assessed' if rated else 'limited','成果有多少证据支持？',head)
    value=seq(a['value'],4,'value')
    l3='<ol data-view="value">'+''.join('<li>'+field(k,t+v)+'</li>' for k,t,v in zip(['finding','counterfactual','basis','next'],['谁受益　','如果没有项目　','其他影响　','下一步验证　'],value))+'</ol>'
    l3+=field('gap','本节只讨论可能的贡献。没有完成归因、价值换算依据与敏感性复核，本页不计算投资回报。')
    gov=seq(a['governance'],5,'governance')
    d='<ol data-view="governance">'+''.join('<li>'+field(k,t+v)+'</li>' for k,t,v in zip(['identity','policy','execution','citation','next'],['主体与授权　','制度要求　','执行记录与事件　','可对外说明　','下一步核查　'],gov))+'</ol>'
    d=d.replace('<li><p data-field="citation">','<li data-field="finding"><p data-field="citation">').replace('<li><p data-field="execution">','<li data-field="basis"><p data-field="execution">')
    d+=field('gap','本次依据项目材料作初查，未独立核实主体和完整治理记录，不给机构背书。')
    summary='<aside><b>评估速览</b>　设计快检 '+(f'{total:g} / 10' if done else '待核')+'　｜　成熟度 '+text(stage)+'　｜　成果评估 '+(f'{n} / 100' if rated else '暂不合计')+'<br><small>各分数分别评价设计和成果证据，不能相加。按 SIA 3.5.0 方法初评，请对照材料复核。</small></aside>'
    return summary+toc,l1+l2+panel('l3','limited','项目可能创造了哪些社会价值？',l3)+panel('d','limited','组织如何执行承诺？哪些成果可以引用？',d)
