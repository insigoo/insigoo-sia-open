'use strict'
const $=id=>document.getElementById(id)
const profile={project:'项目名称或代号',period:'本次评估期间',need:'谁遇到了什么困难？',team:'谁提供服务？有哪些投入？',action:'什么时候开展什么行动？',output:'原计划交付什么？',short:'短期希望发生什么变化？',long:'后续何时核实什么影响？',assumption:'改变发生需要哪些前提？',progress:'实际进展、调整和意外情况',origin:'原计划出处与重构假设（请分别注明）'}
const governance={entity:'组织代号和主体核对情况',policy:'制度、适用范围及出处',execution:'执行凭据、日期和出处',event:'单次事件或尚待核实的线索',frequency:'发生频率、严重程度与核实范围',response:'异议、处理与整改复查时间',citation:'可引用的项目、期间与限制'}
const metric={name:'指标与定义',scope:'对象、组别和测量时点',target:'最低目标（比例填 0–100）',unit:'单位（比例选 %）',base:'目标出处、版本与变更',plan:'怎样测量？怎样去重、处理失访？',actual:'实际值或符合标准的人数',denom:'比例分母（目标人群总人数）',coverage:'目标人群是否核实完整？',source:'结果原句、出处与版本',leads:'补证线索与已失效记录',action:'谁在何时核实或改进？'}
const coverage=['待核','完整','冲突','缺证']
const fields=obj=>Object.fromEntries(Object.keys(obj).map(k=>[k,'']))
const blankMetric=()=>({...fields(metric),unit:'人',coverage:'待核'})
const blank=()=>({format:'sia-review/1',method:'3.5.0',profile:fields(profile),governance:fields(governance),design:Array(10).fill(''),metrics:[blankMetric()],history:[]})
let book=blank(),serial=0
function node(p,t,s=''){const e=document.createElement(t);e.textContent=s;p.append(e);return e}
function requireOK(ok,msg='底稿格式或数值不正确。请核对资料。'){if(!ok)throw Error(msg)}
function quantity(s){if(s==='')return null;requireOK(/^(0|[1-9]\d{0,8})(\.\d{1,4})?$/.test(s),'请输入非负数，最多四位小数。');return Number(s)}
function assess(m){
 const pct=m.unit==='%',t=quantity(m.target),a=quantity(m.actual),d=quantity(m.denom)
 requireOK(coverage.includes(m.coverage))
 if(pct)requireOK(t<=100&&(a===null||Number.isInteger(a))&&(d===null||Number.isInteger(d))&&(d===null||a===null||a<=d),'比例目标最高 100，人数为整数，分子不能超过分母。')
 else requireOK(d===null,'数量指标请清空分母。')
 if(m.coverage==='冲突')return '冲突 · 请核对版本和相反记录，暂停判断'
 if(!m.name||!m.scope||!m.unit||t===null||!m.base)return '待补设计 · 写清指标、对象、时点、门槛和出处'
 if(m.coverage!=='完整'||a===null||!m.source||pct&&!d)return '缺证 · 补充同一口径的完整实测记录，不把未知填成零'
 const need=pct?Number((BigInt(d)*BigInt(Math.round(t*10000))+999999n)/1000000n):t
 const amount=pct?a+' / '+d+'（'+Number((100*a/d).toFixed(4))+'%）':a+' '+m.unit
 return (a>=need?'达到':'未达')+' · '+amount+'，最低目标 '+t+m.unit+(a<need?'，还差 '+Number((need-a).toFixed(4))+(pct?' 人':m.unit):'')
}
function validate(b,nested=false){
 function exact(obj,keys){requireOK(obj&&typeof obj==='object'&&!Array.isArray(obj)&&Object.keys(obj).sort().join('|')===Object.keys(keys).sort().join('|'))}
 function strings(obj,keys){exact(obj,keys);for(const v of Object.values(obj))requireOK(typeof v==='string'&&v.length<=5000&&v===v.trim())}
 exact(b,blank());requireOK(b.format==='sia-review/1'&&b.method==='3.5.0')
 strings(b.profile,profile);strings(b.governance,governance)
 requireOK(Array.isArray(b.design)&&b.design.length===10&&b.design.every(x=>typeof x==='string'&&x.length<=5000))
 requireOK(Array.isArray(b.metrics)&&b.metrics.length>=1&&b.metrics.length<=30)
 for(const m of b.metrics){strings(m,metric);assess(m)}
 requireOK(Array.isArray(b.history)&&b.history.length<=(nested?0:10))
 for(const h of b.history){validate(h,true);requireOK(h.profile.project===b.profile.project&&h.profile.period===b.profile.period,'历史项目或期间不一致。')}
}
function reset(){serial++;$('sheet').replaceChildren();$('sheet').hidden=true;$('review').checked=false;$('download').disabled=$('print').disabled=$('build').disabled=true;document.body.classList.remove('ready');$('msg').textContent=''}
function field(p,obj,k,label,id,changed){
 const box=node(p,'label',label)
 const small=['project','period','unit','target','actual','denom'].includes(k)
 const e=node(box,k==='coverage'?'select':small?'input':'textarea')
 if(k==='coverage')coverage.forEach(s=>e.add(new Option(s,s)))
 else e.maxLength=5000
 if(k==='unit'){e.setAttribute('list','units');e.placeholder='人、场、件或 %'}
 if(k==='denom'||k==='actual'||k==='target')e.inputMode='decimal'
 if(book.history.length&&['period','project'].includes(k))e.readOnly=true
 e.id=id;e.value=obj[k];e.oninput=()=>{obj[k]=e.value.trim();reset()
 if(changed&&['actual','denom','source','scope','unit','name'].includes(k)&&obj.coverage==='完整'){
  obj.coverage='待核';$(id.slice(0,-k.length)+'coverage').value='待核'
  $('msg').textContent='记录已改变，请重新确认目标人群是否核实完整。'
 }
 if(changed)changed()}
}
function group(p,obj,labels){p.replaceChildren();p.className='grid';for(const k in labels)field(p,obj,k,labels[k],k)}
function metrics(){
 $('suggestions').replaceChildren()
 $('metrics').replaceChildren()
 book.metrics.forEach((m,i)=>{
  const panel=node($('metrics'),'article');node(panel,'b','指标 '+(i+1))
  const grid=node(panel,'div');grid.className='grid'
  const result=node(panel,'div');result.className='result'
  const refresh=()=>{try{result.textContent=assess(m)}catch(e){result.textContent=e.message}}
  for(const k in metric)field(grid,m,k,metric[k],'m'+i+k,refresh)
  refresh()
  if(book.metrics.length>1)node(panel,'button','移除此项').onclick=()=>{if(confirm('从当前版本移除此项？')){book.metrics.splice(i,1);reset();metrics()}}
 })
}
function clearRaw(){for(const id of ['raw','safe','files'])$(id).value='';$('preview').hidden=true;$('suggestions').replaceChildren()}
function show(b){
 validate(b);book=b;reset();clearRaw();group($('profile'),b.profile,profile);group($('governance'),b.governance,governance)
 $('questions').replaceChildren()
 SIA.questions.forEach(([q,h],i)=>{field($('questions'),b.design,i,q,'q'+i);node($('questions'),'small',h)})
 metrics();$('msg').textContent=b.history.length?'已保留 '+b.history.length+' 版。项目与期间已锁定。':''
}
function safe(fn){return async()=>{try{await fn()}catch(e){$('msg').textContent=e.message}}}
function save(name,data,type){const a=document.createElement('a');a.download=name;a.href=URL.createObjectURL(new Blob([data],{type}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)}
function ensure(){validate(book);requireOK(book.profile.project&&book.profile.period,'请填写项目名称和评估期间。');requireOK(JSON.stringify(book).length<1200000,'底稿过大，请分项目保存。')}
function report(){
 ensure()
 const p=$('sheet'),b=book
 p.replaceChildren();node(p,'small','SIA · 发展性自查　/　方法 '+b.method+'　/　第 '+(b.history.length+1)+' 版')
 node(p,'h1',b.profile.project);node(p,'b',b.profile.period)
 const line=(where,label,v)=>{node(where,'b',label);node(where,'p',v||'待核实')}
 node(p,'h2','项目为什么开展？')
 for(const k of ['need','team'])line(p,profile[k],b.profile[k])
 node(p,'h2','改变路径与时间安排')
 node(p,'p','按设计阅读以下四步。预期变化仍需用实际记录验证。')
 const path=node(p,'div');path.className='path'
 ;['action','output','short','long'].forEach((k,i)=>line(node(path,'div'),['1　行动','2　交付','3　短期变化','4　长期影响'][i],b.profile[k]))
 for(const k of ['assumption','progress','origin'])line(p,profile[k],b.profile[k])
 node(p,'h2','设计核对与改进')
 SIA.questions.forEach(([q,h],i)=>line(p,q,b.design[i]||'待补。'+h))
 node(p,'h2','目标、实际结果与补证')
 node(p,'p','仅比较完整记录与最低目标。比例按符合人数除以目标人群总数计算。相似人群可以比较总体，未逐人对应不能说明个人进步。')
 b.metrics.forEach((m,i)=>{
  const a=node(p,'article');node(a,'h3',m.name||'待设计指标 '+(i+1))
  node(a,'div',assess(m)).className='result'
  line(a,'最低目标',m.target?m.target+' '+m.unit:'')
  line(a,'填报记录（尚待核对时仅作线索）',m.actual?(m.unit==='%'?m.actual+' / '+(m.denom||'待补'):m.actual+' '+m.unit):'')
  line(a,'人群覆盖核对',m.coverage)
  for(const k of ['scope','base','plan','source','leads','action'])line(a,metric[k],m[k])
 })
 node(p,'h2','组织治理与核验')
 for(const k in governance)line(p,governance[k],b.governance[k])
 if(!b.governance.execution)node(p,'aside','缺少执行凭据，暂不能核实实际执行情况。制度设计单独评价，不能据此认定违规。')
 if(b.history.length){
  node(p,'h2','版本记录')
  ;[...b.history,b].forEach((v,i)=>{node(p,'h3','第 '+(i+1)+' 版');for(const m of v.metrics)node(p,'p',(m.name||'待命名')+' · '+m.scope+'　'+assess(m)+'　'+m.source)})
 }
 node(p,'aside','本报告基于填写人与所选材料，不是审计、正式评级或因果认定。价值评估另需核对归因、持续时间和估值依据。')
 p.hidden=false;$('download').disabled=$('print').disabled=false;document.body.classList.add('ready');p.scrollIntoView()
}
$('review').onchange=()=>{if(!$('review').checked)reset();else $('build').disabled=false}
$('build').onclick=safe(report)
$('download').onclick=()=>save('SIA-review.html','<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\';style-src \'unsafe-inline\'"><title>SIA 自查报告</title>'+document.querySelector('style').outerHTML+'<body class="ready"><main>'+$('sheet').outerHTML+'</main>','text/html')
$('print').onclick=()=>window.print()
$('draft').onclick=safe(()=>{ensure();save('SIA-review.json',JSON.stringify(book,null,2),'application/json')})
$('revision').onclick=safe(()=>{ensure();requireOK(book.history.length<10,'请先归档历史版本。');const next=structuredClone(book);next.history.push({...structuredClone(book),history:[]});show(next)})
$('open').onclick=()=>$('json').click()
$('json').onchange=safe(async()=>{const f=$('json').files[0];$('json').value='';if(!f)return;requireOK(f.size<=5000000);const b=JSON.parse(await f.text());validate(b);if(confirm('用这份底稿替换当前页面？未保存的信息会丢失。'))show(b)})
$('clear').onclick=()=>{if(confirm('清空本页？已下载的文件仍会保留。'))show(blank())}
$('go').onclick=()=>$('design').scrollIntoView()
$('more').onclick=()=>{if(book.metrics.length<30){book.metrics.push(blankMetric());reset();metrics()}else $('msg').textContent='每份底稿可记录 30 项。'}
$('demo').onclick=()=>{if(!confirm('载入独立虚构示例，替换当前内容？'))return
 const b=blank()
 Object.assign(b.profile,{project:'虚构示例 · 纸艺小站',period:'第一期',need:'初学者难以独立完成纸艺作品',team:'指导员提供材料和示范',action:'前两周小组练习',output:'两次示范课',short:'结课时能独立折出纸盒',long:'一个月后仍能独立完成',assumption:'课后有材料可继续练习',progress:'20 人参加考核，15 人独立完成',origin:'虚构方案第 1 页，长期路径为待验证假设'})
 Object.assign(b.metrics[0],{name:'独立完成率',scope:'第一期结课受测者',target:'80',unit:'%',base:'虚构方案第 2 页，至少八成受测者独立完成',plan:'现场按同一任务逐人核实',actual:'15',denom:'20',coverage:'完整',source:'虚构考核表第 1 行，20 人受测，15 人独立完成',action:'指导员下周核查未独立完成的原因'})
 b.governance.policy='虚构制度要求双人核对考核表'
 show(b)}
const units=node(document.body,'datalist');units.id='units';['%','人','场','件','人次'].forEach(u=>node(units,'option',u))
show(blank())
function stale(){serial++;$('safe').value='';$('preview').hidden=true;$('suggestions').replaceChildren()}
$('discard').onclick=()=>{serial++;clearRaw()}
$('files').onchange=stale;$('raw').oninput=stale;$('safe').oninput=()=>$('suggestions').replaceChildren()
$('mask').onclick=safe(async()=>{
 stale();const id=serial,files=Array.from($('files').files),docs=[]
 requireOK(files.length<=8&&!(files.length&&$('raw').value.trim()),'请选文件或粘贴文字，二选一。')
 for(const [i,f] of files.entries()){
  const ext=f.name.split('.').pop().toLowerCase()
  requireOK(f.size<=12000000&&['txt','md','csv','pdf','docx','xlsx'].includes(ext),'请检查文件格式及大小。')
  const text=['txt','md','csv'].includes(ext)?new TextDecoder('utf-8',{fatal:true}).decode(await f.arrayBuffer()):await (await import('./read.mjs')).read(f)
  docs.push({name:'材料0'+(i+1)+'.'+ext,text})
 }
 if(id!==serial)return
 if(!docs.length)docs.push({name:'材料01.txt',text:$('raw').value})
 requireOK(docs.every(d=>d.text.trim())&&docs.reduce((a,d)=>a+d.text.length,0)<=60000,'请提供可读取的资料，合计不超过六万字。')
 const out=screening.mask(docs)
 $('stats').textContent=(out.stats?'已替换 '+out.stats:'未发现规则可识别的敏感项')+'。请人工检查并改写，尤其是姓名、地点和小群体信息。'
 $('safe').value=out.texts.map((t,i)=>docs[i].name+'\n'+t).join('\n\n')
 $('preview').hidden=false
})
$('suggest').onclick=safe(()=>{
 const raw=$('safe').value
 requireOK(raw.trim()&&raw.length<=65000&&!screening.mask([{name:'draft.txt',text:raw}]).stats,'修改稿为空、过长或仍存在敏感信息。')
 const panel=$('suggestions');panel.replaceChildren()
 const rows=raw.split('\n');let file='',n=0
 const labels={...profile,...governance}
 const select=node(panel,'select');select.setAttribute('aria-label','选句用途')
 for(const k of Object.keys(labels))select.add(new Option(labels[k],k))
 book.metrics.forEach((m,i)=>{for(const k of ['base','source','leads','plan'])select.add(new Option('指标 '+(i+1)+' · '+metric[k],'m'+i+k))})
 node(panel,'small','先选用途，再采用原句。计划和结果分开记录。修改指标数量后请重新查看原句。')
 const list=node(panel,'div');list.style.maxHeight='340px';list.style.overflow='auto'
 for(const row of rows){
  if(/^材料0\d\.\w+$/.test(row)){file=row;n=0;continue}n++
  if(!row.trim())continue
  const quote=file+' 第'+n+'行　'+row.trim()
  const line=node(list,'p',quote)
  const use=node(line,'button','采用');use.className='use'
  use.onclick=safe(()=>{
   const dest=$(select.value)
   requireOK(dest&&!dest.readOnly,'请重新选择用途。')
   const value=(dest.value+'\n'+quote).trim()
   requireOK(value.length<=5000,'该栏超过 5000 字，请缩短。')
   dest.value=value;dest.dispatchEvent(new Event('input',{bubbles:true}));use.textContent='已采用'
  })
 }
})
