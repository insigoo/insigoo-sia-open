"""Local SIA 3.5.0 evidence gates. Suggestions are never official ratings."""
import re
PROMPT="""
另在顶层增加 reviewBasis 对象，按下列结构提供核验线索。只返回有直接证据的字段。所有引用均为 evidence 的1起始序号，绝不为填满字段虚构材料。同一条摘录可多次引用。必要时增加短摘录。字段缺失请返回空数组。
signals 为对象，每个属性都是证据编号数组，含义如下：
category项目名称及所属领域，delivery执行台账，system自有指标体系或评估报告，financial财务披露；
goal明确可持续发展目标编号，indicator可追踪成果指标，timepoint有时点的实测结果，contribution谨慎贡献声明；
participation参与决策记录，feedback有响应规则的反馈渠道，external第三方核验文件；
need需求，fit选择干预理由，claim结果声明，baseline基线，comparison比较组，continuity退出后维持安排，owner维持责任方，resource维护资源；
harm项目导致的潜在负面风险，monitor风险监测办法，duty风险责任人。
outcomes 为核心成果数组，每项含 name、reason（为何可支持到这一步及如何补强）、refs（证据编号数组）、kind（independent独立第三方因果对照、paired基线末点或外部核验、series可复算跨期数据、snapshot单次描述统计、none未见有效成果证据）、flaw（布尔，仅严重方法瑕疵为true）。只列受益方改变，不把活动量当成果。仅缺资料不能判定没有成果。
governance 为对象，按 identity发起主体、mission宗旨与影响、leadership治理结构、integrity诚信、accountability透明问责、public传播核实、finance财务、delivery执行、impact成效管理、partner下游伙伴、event独立事件，各键值为对象，含 policy（制度证据编号数组）、records（执行记录编号数组）、note（25字内写明局限与下一步）。只列有相关证据的项目。传播草稿不是已发布事件。上述三个对象或数组都放在reviewBasis之内。"""
def evaluate(r,bad):
 data=r.pop('reviewBasis',{})
 if not data or not isinstance(data,dict) or not isinstance(data.get('signals'),dict):
  return {'unavailable':True}
 
 def obj(x):return x if isinstance(x,dict) else {}
 def refs(x):
  if not isinstance(x,list):return []
  return sorted({v for v in x if type(v)==int and 1<=v<=len(r['evidence']) and v not in bad})
 signals=obj(data.get('signals'))
 def quote(i):return r['evidence'][i-1]['quote']
 def sig(k):
  values=refs(signals.get(k))
  terms={'baseline':'基线|前测|起点','comparison':'比较组|对照组|对照','financial':'财务披露|财报|财务报告|审计报告|支出明细','external':'第三方|独立评估|外部核验'}
  if k=='goal':
   return [i for i in values if re.search(r'(?:SDG[s]?|可持续发展目标)\s*(?:第|目标|编号|#|：|:|\s)*\s*(?:1[0-7]|[1-9])(?!\d)',quote(i),re.I)]
  if k=='continuity':
   return [i for i in values if re.search('退出后|撤出后|结束后|持续运营|长期维护|后续维护|持续经费|常态运营',quote(i))]
  if k=='fit':
   return [i for i in values if re.search('因为|因此|从而|解决|回应|弥补|针对|通过',quote(i))]
  if k not in terms:return values
  return [i for i in values if re.search(terms[k],quote(i)) and not re.search(r'(?:无|缺少|没有|未|不设|缺乏|待补)[^，。；]{0,16}(?:'+terms[k]+r')|(?:'+terms[k]+r')[^，。；]{0,6}(?:缺失|未提供|尚无)',quote(i))]

 def row(title,state,why,ids):return dict(title=title,state=state,why=why,refs=ids)
 checks=r['checks']
 logic=[row(title,checks[i]['verdict'],checks[i]['reason'],refs(checks[i]['refs'])) for title,i in zip(['从投入到改变是否连贯','需求、行动与成效是否匹配','关键前提能否成立','受益方能否发声、风险如何处理'],[0,1,2,5])]
 level='待核实'
 first=logic[0]['state']
 if first in ('通过','部分通过') and (sig('indicator') or sig('claim')) and sig('need') and logic[0]['refs']:
  level='基础期及以上，具体阶段待核'
 if first=='通过' and logic[1]['state']=='通过' and sig('indicator') and sig('timepoint') and sig('system') and sig('need'):level='进阶期候选'
 modules=[]
 for title,keys,limit in [
 ('与可持续发展目标的联系','goal indicator timepoint contribution',4),
 ('参与与问责','participation feedback external',2),
 ('回应真实需求','need fit',2),
 ('成果是否有比较依据','claim baseline comparison timepoint',4),
 ('项目结束后能否持续','continuity owner resource',3),
 ('非预期风险追踪','harm monitor duty',3)]:
  labels=dict(goal='目标编号',indicator='成果指标',timepoint='实测时点',contribution='贡献边界',participation='参与决策',feedback='反馈响应',external='外部核验',need='需求',fit='干预理由',claim='成果声明',baseline='基线',comparison='比较组',continuity='维护安排',owner='责任主体',resource='维护资源',harm='新增风险',monitor='监测动作',duty='风险责任')
  ks=keys.split();hits=[k for k in ks if sig(k)]
  state='充分' if len(hits)>=limit else '部分' if hits and (ks[0] in hits or limit==2 and ks[0]=='participation') else '缺失'
  why='、'.join(labels[k]+('有线索' if k in hits else '待补') for k in ks)
  if ks[0]=='participation':why+='。至少两项有具体依据才判充分。'
  if ks[0]=='continuity' and not sig('continuity'):
   why='未核实项目退出后的维护安排。当前人员和设备不能直接证明后续资源已有保障。'
  modules.append(row(title,state,why,sorted({v for k in ks for v in sig(k)})))
 gaps=[label for k,label in [('category','项目名称与领域'),('delivery','执行数据'),('system','自有指标体系或评估报告')] if not sig(k)]
 if level=='待核实':gaps.insert(0,'设计完整性及成熟度依据')
 grades=['独立因果验证','前后追踪或第三方验证','跨期系统记录','描述性证据','未见有效成果证据']
 bands=['28–30','22–27','15–21','8–14','0–7']
 outcomes=[]
 items=data.get('outcomes')
 for o in items[:20] if isinstance(items,list) else []:
  if not isinstance(o,dict) or not all(type(o.get(k))==str and o[k].strip() for k in ('name','reason')):continue
  kind=o.get('kind');keys=['independent','paired','series','snapshot','none']
  ids=refs(o.get('refs'))
  why='先补充可核查的原始记录和适用范围。';state='待核实'
  if kind in keys and ids and len(ids)==len(o['refs']) and type(o.get('flaw'))==bool:
   i=keys.index(kind)
   if (i==0 and not(sig('external') and sig('comparison'))) or (i==1 and not (sig('external') or sig('baseline') and sig('timepoint'))):
    why='较高等级所需的对照、前后测或外部验证资料尚未对齐，先复核原件。'
   else:
    why=['核查评估方独立性、分组依据和可比性。','核对前后测口径、样本流失或外部验证范围。','核对连续各期原始台账、去重规则和异常值。','单次记录能描述当时的表现。要说明变化，还需同口径的基线或比较依据。','请提供能直接反映受益方改变的原始记录。'][i]
    base=i
    if o['flaw'] and i<4:
     i+=1
     why+=f' 初判为{grades[base]}，因模型提示重大方法瑕疵，按规则降一档。请人工复核瑕疵是否足以降级。'
    state=grades[i]+'（'+chr(65+i)+'）'
    if i!=base:state='降级后需复核（'+chr(65+i)+'）'
    if base<2:why+=' 需人工复核设计和来源。'
    if not gaps:why+=' 此档对应证据维度 '+bands[i]+' 分的参考范围。'
  outcomes.append(row(o['name'],state,why,ids))
 gov=[]
 for k,name in zip('identity mission leadership integrity accountability public finance delivery impact partner event'.split(),['发起主体','宗旨与影响','治理结构','诚信与利益冲突','透明与问责','沟通与传播','财务健康','执行效能','成效管理','合作伙伴','单次事件']):
  o=obj(obj(data.get('governance')).get(k))
  a=refs(o.get('policy'));b=refs(o.get('records'))
  if k=='partner' and not any(re.search('合作方|伙伴|下游|分包|联合资助|合同|合作协议',quote(i)) for i in a+b):continue
  if k in ('partner','event') and not (a or b):continue
  b=[i for i in b if i not in a and not re.search('未提供|未见|没有记录|缺少记录|尚无|未附|未获批准|未经批准|仅有制度|制度规定|计划开展|审批要求',quote(i))]
  note=o.get('note')
  gov.append(dict(title=name,policy=a,records=b,note=note if (a or b) and type(note)==str else '暂无可核依据'))
 return dict(logic=logic,level=level,modules=modules,gaps=gaps,outcomes=outcomes,gov=gov,financial=bool(sig('financial')))

