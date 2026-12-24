function render(r){
 const root=document.getElementById('report')
 root.replaceChildren();bindPlan(r)
 function el(tag,text,parent=root,cls=''){
  const item=document.createElement(tag);item.textContent=text;item.className=cls;parent.append(item);return item
 }
 function budget(){
  if(!r.budgets?.length)return
  el('h3','表格小计核对 · 本机计算')
  el('p','只检查能识别的纵向求和与分项加总模式。单元格可能缺公式或缺缓存，也可能按约定排除。以下线索不能直接认定超支或实际损失。')
  for(const b of r.budgets){
   el('b','材料 '+b.doc)
   if(b.failed){el('p','本机核对未完成，请在原表中复核。');continue}
   el('p',b.groups?'检查了 '+b.groups+' 组小计，发现 '+b.rows.length+' 条待核线索。':'没有识别到支持的求和结构，暂不能判断。')
   for(const v of b.rows){
    const box=el('article','')
    el('b',v.sheet+' · '+v.subtotal+'（原表缓存 '+v.stored+'）',box)
    el('p',v.cell+' 缺少可读行合计。按相邻公式试算，'+v.parts+' = '+v.amount+'。',box)
   }
   if(b.rows.length)el('aside','建议财务负责人先核对分项是否应计入，在副本中刷新公式，再由第二人对照分类小计和季度总额。')
  }
 }
 if(r.offline){el('small','SIA　/　本机核对 · 未调用模型');el('h1','预算表复核记录');budget();return}
 if(r.gap){el('h2','还需补充材料');el('p',r.gap);budget();return}
 el('small','SIA　 /　项目社会影响力评估　　 '+new Date().toLocaleDateString('zh-CN'))
 el('h1',r.title)
 if(r.selectedMode){
  const steps=[r.selectedMode]
  for(const [part,label] of [[r.deliveryReview,'初稿检查'],[r.methodReview,'证据核查']]){
   if(part)steps.push(label+(part.unavailable?'未完成':'已完成'))
  }
  if(steps.length===1)steps.push('初稿，未追加复核')
  el('p',steps.join('　·　'))
 }
 if(r.formatFixes)el('small','结构检查已处理 '+r.formatFixes+' 处 JSON 分隔符，未补写数据。')
 if(r.deliveryReview){
  const review=r.deliveryReview
  if(review.unavailable)el('aside','交付复核未完成或修订未通过检查。以下保留初稿，请先核对关键判断。')
  else if(review.edits.length)el('small','AI 已复核并修订初稿。可在第六章查看修订范围和对应摘录，仍需团队核实。')
  else el('small','AI 复核未提出修改，仍需团队核实。')
 }
 if(r.editorialNote)el('aside',r.editorialNote)
 el('h2','01　项目回顾');el('p',r.review)
 el('h2','02　从行动到改变')
 el('p','沿时间顺序阅读。每一步都要核对下一步的前提，不能从完成活动直接推断长期影响。')
 r.paths.forEach((v,i)=>{
  const box=el('article','',root,'path')
  el('small',v.time,box);el('h3',v.stage,box)
  el('p','设计　'+v.plan,box);el('p','进展　'+v.fact,box)
  el('div',(i===r.paths.length-1?'核验　':'↓　')+v.bridge,box,'bridge')
 })
 function branchMap(){
  const branches=r.branches||[]
  if(!branches.length)return
  el('h3','并行路径 · 各自如何带来改变')
  el('p','箭头表示项目预期的作用机制。不同路径分别核对，不能用一条路径的交付证明另一条路径有效。')
  for(let i=0;i<branches.length;i+=2){
   const group=el('div','',root,'fork')
   el('strong','同一项目 · 分路径核验',group,'forkTitle')
   const lanes=el('div','',group,'lanes')
   for(const v of branches.slice(i,i+2)){
    const lane=el('div','',lanes,'lane')
    el('small',v.when,lane);el('h3',v.name,lane)
    for(const [caption,value] of [['行动',v.action],['预期机制',v.mechanism],['当前证据',v.outcome]]){
     const card=el('div','',lane,'step')
     el('b',caption,card);el('div',value,card)
    }
    const test=el('div','',lane,'hypothesis')
    el('b','关键假设与其他解释',test);el('div',v.risk,test)
    el('b','下一次怎样验证',test);el('div',v.test,test)
    sources(lane,v.refs)
   }
  }
 }
 function sources(where,refs){
  const block=el('div','',where,'sources')
  el('small','摘录 ',block)
  for(const n of [...new Set(refs)]){
   const link=el('a',String(n),block)
   link.href='#quote-'+n
   link.title=r.evidence[n-1]?.quote||'待核实'
   link.setAttribute('aria-label','查看摘录 '+n)
  }
 }
 function plot(box,g){
  if(!g)return
  const chart=el('div','',box,'chart')
  const format=n=>Number(n.toFixed(2))+g.unit
  const limit=g.scale
  const x=n=>Math.min(100,Math.max(0,100*n/limit))+'%'
  const legend=el('div','',chart,'legend')
  el('strong',g.label,legend)
  el('span','│ 最低目标 '+format(g.target),legend)
  const track=el('div','',chart,'track')
  const fill=el('div','',track,'filled')
  fill.style.width=x(g.low)
  if(g.high>g.low){
   const range=el('div','',track,'range')
   range.style.left=x(g.low);range.style.width=x(g.high-g.low)
  }
  el('div','',track,'threshold').style.left=x(g.target)
  const ends=el('div','',chart,'legend')
  el('small','0',ends)
  el('small',format(limit),ends)
  if(g.high>g.low)el('small','斜纹表示缺测带来的可能范围，不能当作已取得的成果。',chart)
 }
 function matrix(){
  const panel=el('div','',root,'matrix')
  el('h3','判断与证据对照',panel)
  el('small','选择问题可看理由，选择编号可回到原文。摘录数量不代表证据强度。',panel)
  const table=el('table','',panel)
  const header=el('tr','',table)
  for(const k of ['核对问题','判断','依据'])el('th',k,header)
  r.checks.forEach((v,i)=>{
   const row=el('tr','',table)
   const q=el('a',v.question,el('td','',row))
   q.href='#finding-'+i
   const verdict=el('td',v.verdict,row)
   verdict.className=v.verdict==='通过'?'good':v.verdict==='未通过'?'fail':'uncertain'
   sources(el('td','',row),v.refs)
  })
 }


 branchMap()
 el('h2','03　最重要的判断');
 if(r.calculations?.length){
  el('b','最低目标独立复算')
  for(const a of r.calculations){
   const box=el('article','')
   el('h3',a.name,box);plot(box,a.graph);el('div',a.text,box,'bridge');el('p',a.basis,box);sources(box,a.refs)
  }
  el('small','程序复算模型提取的数字。请核对分母、目标版本和测量时点。')
 }else if(r.calculation){el('b','最低目标独立复算');el('p',r.calculation)}const decisionBox=el('aside',r.decision)
 if(r.decisionRefs){el('p','还不能确定什么？'+r.boundary,decisionBox);sources(decisionBox,r.decisionRefs)}
 if(r.conflicts?.length)el('h3','不同材料说法不一致时，依据哪一份？')
 for(const v of r.conflicts||[]){
  const box=el('article','')
  el('b',v.issue,box);el('p',v.resolution,box)
  if(!v.unverified)el('div',v.impact,box,'bridge')
  sources(box,v.refs)
 }
 budget()
 el('h2','04　逐项评估')
 el('p','通过表示现有依据支持该项要求，部分通过表示仍有关键缺口，未通过表示已有反证或设计不满足标准。待核实表示资料不足。')
 matrix()
 r.checks.forEach((a,i)=>{
  const box=el('article','')
  box.id='finding-'+i
  el('b',a.verdict,box);el('h3',a.question,box);el('p',a.reason,box)
  sources(box,a.refs)
 })
 function methodDetails(){
  const m=r.methodReview
  if(!m)return
  if(m.unavailable){el('aside','材料与评估条件的对应关系尚未核实，本次不提供成熟度或分级判断。');return}
  const area=el('div','',root,'method')
  const heading=t=>el('h3',t,area,'methodTitle')
  const list=rows=>{
   for(const v of rows){
    const row=el('div','',area,'methodRow')
    const label=el('div','',row)
    el('b',v.title,label)
    el('div',v.state,label,'methodState')
    const detail=el('div',v.why,row)
    if(v.refs.length)sources(detail,v.refs)
   }
  }
  heading('项目设计走到了哪一步？')
  el('aside','设计成熟度初判　'+m.level,area)
  el('p','只有活动计划时需先明确受益方的改变。基础期要求有可以解释的改变路径，进阶期还需量化指标和采集体系。成熟期另需对照或基准支持归因。这里沿用本次完整体检的判断，不换算十题快检分。',area)
  list(m.logic)
  heading('项目还需要补强哪些环节？')
  el('p','“充分”表示所列条件有材料支持，“部分”表示还缺关键依据，“缺失”表示未识别到相应依据。未识别到的内容可用原件复核。这六项单独呈现，不加进成果得分。',area)
  list(m.modules)
  heading('成果证据能支持什么结论？')
  el('aside',m.gaps.length?'暂不作整体评分。请先补齐或核实以下内容：'+m.gaps.join('、')+'。':'已识别基本材料。仍需确认核心成果权重和各维度的评分依据，本次不出正式总分。',area)
  if(!m.financial)el('p','财务披露尚待核对。实际执行情况仍需查验凭据，这一缺口不直接扣减成果分。',area)
  if(m.outcomes.length)list(m.outcomes)
  else el('p','目前无法逐项判断成果证据。先提供带有对象、日期、测量方法和结果的记录。',area)
  el('p','证据等级衡量记录的支持力度。独立第三方因果对照为 A，前后追踪或第三方验证为 B，连续且可复算的内部记录为 C，单次描述为 D，未见有效成果证据为 E。重大方法瑕疵下调一级。前两级须人工复核。',area)
  el('p','完整评估还要核对指标质量（25 分）、证据强度（30 分）、改变路径的数据覆盖（25 分）和测量方法（20 分）。整体证据等级取权重最高的两项核心成果中较弱的一项，不能按达标比例推算。',area)
  heading('组织制度与执行分别有哪些凭据？')
  el('p','以下只核对提交的材料。编号对应文末摘录。项目记录不能代替组织层面的核验。缺少执行凭据不代表已经违规。',area)
  const table=el('table','',area,'gov')
  const h=el('tr','',table)
  for(const name of ['核对内容','制度依据','执行记录','需进一步核实'])el('th',name,h)
  for(const v of m.gov){
   const row=el('tr','',table);el('td',v.title,row)
   for(const ids of [v.policy,v.records]){
    const cell=el('td',ids.length?'':'待核',row)
    if(ids.length)sources(cell,ids)
   }
   el('td',v.note,row)
  }
  el('aside','引用限制　只可引用本项目、本期经确认的具体成果和相应证据。此次未作外部身份检索、组织评级或合作准入判断。建议先核对主体和授权，再查制度与执行记录，最后确认对外表述。',area)
 }
 methodDetails()


 el('h2','05　下一期优先做什么')
 if(r.actions.length)el('p','下列安排供团队讨论，时间、分工、资源调配和新增标准均须确认，不能回填为原有承诺。')
 if(r.designWarning)el('aside',r.designWarning)
 if(r.design){
  const v=r.design
  const area=el('section','',root,'design')
  area.id='design'
  el('small','下一年度试点建议 · 供团队讨论',area)
  el('h3',v.goal,area)
  el('p',v.problem,area)
  sources(area,v.refs)
  const choices=el('div','',area,'choices')
  for(const [title,key] of [['建议先试','first'],['另一种做法','other']]){
   const card=el('div','',choices)
   el('b',title,card)
   el('div',v[key],card)
  }
  for(const [title,key] of [['为何先试','tradeoff'],['资源怎么挪','capacity'],['谁来试、怎么比','pilot'],['看什么变化','measure'],['何时继续','keep'],['何时换方案或停下','switch']]){
   const row=el('div','',area,'planrow')
   el('b',title,row);el('span',v[key],row)
  }
  for(const note of r.actions[v.action-1].implementationNotes||[])el('aside',note,area)
  el('a','查看行动 '+v.action+' 的分工和验收办法',area).href='#action-'+v.action
 }
 if(r.planWarning)el('aside',r.planWarning)
 const items=discussionItems(r)
 if(items.length){
  const count=items.filter(x=>!x.hold).length
  el('p','共 '+items.length+' 项建议，其中 '+count+' 项可先准备，'+(items.length-count)+' 项暂缓。'+(count?'请先确认分工和取证方式，再决定是否实施。':'请先处理下面列出的待核问题。'))
  const first=items.find(x=>!x.hold)
  if(first)el('aside','建议先由'+first.a.who+'准备　'+first.a.how+'　验收时看什么？'+first.a.verify)
  for(const [i,x] of items.entries()){
   const row=el('p','')
   el('a','行动 '+(i+1)+' · '+x.status,row).href='#action-'+(i+1)
   el('span','　'+(x.hold||x.a.who+' · '+x.a.when),row)
  }
 }
 if(r.roadmap){
  const grid=el('div','',root,'roadmap')
  r.roadmap.forEach((v,i)=>{
   const q=el('div','',grid)
   el('b','建议第 '+(i+1)+' 季度',q)
   el('p',v.milestone,q)
   for(const n of v.actions)el('a','行动 '+n,q).href='#action-'+n
  })
 }
 r.actions.forEach((a,i)=>{
  const box=el('article','',root,'workplan')
  box.id='action-'+(i+1)
  if(items[i]?.hold){
   el('b','行动 '+(i+1)+'　'+items[i].status,box)
   el('aside',items[i].hold,box)
   return
  }
  if(a.periodHold){
   el('aside','行动 '+(i+1)+' 暂停。请先分清未测和未通过的对象，分别列出截止日记录和后续复测结果，再确定行动范围和对外说法。',box)
   return
  }
  if(a.privacyHold){
   el('b','行动 '+(i+1)+'　暂停执行',box)
   el('aside','本项需先核实资料使用权限，暂停执行。请由资料持有方在授权范围内完成统计，只提供无法识别个人的汇总结果。原建议已从行动表中隔离。',box)
   if(a.planState==='ready')sources(box,a.refs)
   return
  }
  el('b','行动 '+(i+1)+'　'+a.priority,box)
  el('h3',a.who+' · '+a.when,box)
  if(a.planState==='review'){
   el('aside','引用未能在材料中逐字核实。先核对来源，暂不执行这一项。',box)
   return
  }
  if(a.planState==='ready'){
   for(const note of a.implementationNotes||[])el('aside',note,box)
   if(a.cautions?.length)el('aside','执行前请先复核　'+a.cautions.join(' '),box)
   el('p',a.problem,box)
   el('div',a.how,box,'bridge')
   for(const [k,v] of [['方案比较',a.alternative],['资源取舍',a.resource],['衡量指标',a.indicator],[a.cautions?.length?'原拟口径':'判断口径',a.formula],['怎样取证',a.source],['验收依据',a.verify]]){
    const row=el('div','',box,'planrow')
    el('b',k,row);el('span',v,row)
   }
   const band=el('div','',box,'gates')
   for(const [k,v] of [['可以继续',a.proceed],['暂停或调整',a.pause]]){
    const item=el('div','',band)
    el('b',k,item);el('div',v,item)
   }
   sources(box,a.refs)
  }else{
   el('p',a.how,box);el('div','复核办法　'+a.verify,box,'bridge')
  }
 })

 el('h2','06　判断依据与限制')
 if(r.deliveryReview?.edits?.length){
  el('h3','交付前复核了哪些内容？')
  el('p','以下是复核建议涉及的位置。暂缓内容不会作为试点方案展示。原始摘录、量化目标和复算结果保持不变。摘录可定位，不代表推断已经得到证实。')
  const labels={summary:'项目回顾与管理判断',paths:'改变路径',checks:'评估问题',actions:'行动',design:'下一年度试点'}
  for(const x of r.deliveryReview.edits){
   const row=el('div','',root,'planrow')
   el('b',labels[x.section]+(['paths','actions','checks'].includes(x.section)?' '+x.index:''),row)
   sources(row,x.refs)
   if(x.section==='design'&&!r.design)el('small','方案仍待核实',row)
  }
 }
 el('p','材料序号按选择顺序排列，行号对应解析后的文字。程序检查引文是否出现，解读与计算仍需人工核实。')
 r.evidence.forEach((e,i)=>el('p','['+(i+1)+'] 材料 '+e.doc+(e.line?' · 第 '+e.line+' 行':'')+'　'+e.quote).id='quote-'+(i+1))
 el('small','SIA 3.5.0 方法框架 · '+(r.modelInfo||'本机模型 辅助分析')+'。仅供改进项目，不能替代审计、正式评级或因果认定。')
}


function discussionItems(r){
 if(r.roadmap||!r.planWarning||!r.actions?.length)return []
 const items=r.actions.map(a=>{
  if(a.privacyHold)return {status:'暂停 · 资料权限',hold:'先核实用途和授权。由资料持有方在本地统计，只提供无法识别个人的汇总结果。'}
  if(a.periodHold)return {status:'暂停 · 考核时点',hold:'分别列出截止日已通过、未通过和未测的记录。整改复测另列日期，不追认原期达标。'}
  if(a.planState==='review')return {status:'暂停 · 依据待核',hold:'请找到对应的原始记录，核实摘录及适用范围。'}
  if(a.planState!=='ready')return {status:'暂停 · 信息不全',hold:'先补齐负责人、行动步骤、验收办法和材料依据。'}
  return {a,status:a.cautions?.length?'可准备 · 口径待核':'可准备'}
 })
 if(items.some(x=>x.hold))for(const x of items){
  if(x.a&&/汇总.{0,30}(?:证据|结论|比较)|据此.{0,12}(?:决策|起草)|基于上述|依赖行动|待行动|完成行动[一二三四五六七八九十0-9]/.test(x.a.how)){
   x.status='暂缓 · 前置工作待核'
   x.hold='先确认汇总所需的资料是否涉及暂停事项。缺失部分单列，核实后再作综合决策。'
  }
 }
 return items
}
function bindPlan(r){
 const partial=document.querySelector('#partialTasks')
 if(partial){
  const items=discussionItems(r)
  partial.hidden=!items.some(x=>!x.hold)
  partial.onclick=partial.hidden?null:()=>{
   const rows=[['项目','行动编号','当前状态','下一步','建议负责人','建议时间','为什么做','如何验收','取证方式','指标口径或待核问题','报告摘录编号','团队决定','实际负责人','跟进日期']]
   items.forEach(({a,status,hold},i)=>{
    const row=[r.title,i+1,status,hold||a.how]
    if(!hold)row.push(a.who,a.when,a.problem,a.verify,a.source,[...(a.implementationNotes||[]),...(a.cautions?.length?a.cautions:[a.formula])].join(' '),a.refs.join('、'))
    while(row.length<rows[0].length)row.push('')
    rows.push(row)
   })
   saveRows(rows,'SIA-分项讨论清单.csv')
  }
 }
 const btn=document.querySelector('#tasks')
 if(!btn)return
 btn.hidden=true;btn.onclick=null
 if(!r.roadmap||!r.actions?.every(a=>a.planState==='ready'))return
 btn.hidden=false
 btn.onclick=()=>{
  const rows=[['项目','建议季度','阶段交付与决定','行动编号','优先级','建议负责角色','建议时间','问题','建议行动','方案比较','资源取舍','衡量指标','判断口径','取证方式','验收依据','继续条件','暂停或调整条件','报告摘录编号','团队确认人','确认日期','进展与调整记录']]
  r.roadmap.forEach((q,i)=>q.actions.forEach(n=>{
   const a=r.actions[n-1]
   if(a.privacyHold){
    const row=Array(rows[0].length).fill('')
    row[0]=r.title;row[1]='第'+(i+1)+'季度';row[3]=n;row[4]='暂停执行';row[8]='先核实资料使用权限，仅采用经授权的不可识别个人的汇总结果。'
    rows.push(row);return
   }
   rows.push([r.title,'第'+(i+1)+'季度',q.milestone,n,a.priority,a.who,a.when,a.problem,a.how,a.alternative,a.resource,a.indicator,(a.implementationNotes?.length?'【执行前核对】'+a.implementationNotes.join(' ')+' ':'')+(a.cautions?.length?'【待复核】'+a.cautions.join(' ')+' 原拟口径：':'')+a.formula,a.source,a.verify,a.proceed,a.pause,a.refs.join('、'),'','',''])
  }))
  saveRows(rows,'SIA-年度行动建议.csv')
 }
}
function saveRows(rows,filename){
  const cell=v=>{
   let text=String(v).replace(/[\u0000-\u001f\u007f]/g,' ').trim()
   if(/^[=+\-@＝＋－＠]/.test(text))text="'"+text
   return '"'+text.replaceAll('"','""')+'"'
  }
  const csv='\ufeff'+rows.map(row=>row.map(cell).join(',')).join('\r\n')
  const link=document.createElement('a')
  link.download=filename
  link.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}))
  link.click();setTimeout(()=>URL.revokeObjectURL(link.href),3000)
 }
