'use strict';
const el=k=>document.getElementById(k)
let model=null,revision=0
const demo='独立虚构示例 · 风车实验室\n社区孩子难以独立找出纸风车不转的原因。项目面向第一次接触风车的儿童。目标是到第四周，至少一半报名者能自己解决一个故障。导师计划每周带领一次拆装练习。由助教在第一周和第四周使用相同的任务卡测验。截至第二周，已完成两次练习。'
function invalidate(){
 closePreview();el('gaps').textContent='';revision++;model=null;el('assessment').hidden=true;el('brief').textContent='';el('review').hidden=true;el('cards').replaceChildren();el('status').textContent=''
}
function update(){
 const todo=[],quotes={}
 for(const [k,,q] of Intake.fields){
 const v=el(k).value
 const ok=v.trim()&&model.text.includes(v)
 if(!ok)el(k+'Ok').checked=false
 el(k+'Ok').disabled=!ok
 quotes[k]=el(k+'Ok').checked?v:''
 if(!quotes[k])todo.push(q)
 el(k+'Hint').textContent=ok?'请核对时间和上下文。':v?'未匹配原文，请逐字摘录。':'未选到原句，可以留空。'
 }
 el('gaps').textContent=todo.length?'以下内容还没有确认。先看原文，只补充确实缺少的信息。\n'+todo.join('\n'):'六项都有已选文字。请继续检查原文能否支持判断，摘录齐全不代表设计合格。'
 el('save').disabled=!Object.values(quotes).some(Boolean)
 return {format:model.format,text:model.text,quotes}
}
function show(x,fromSkill=false){
 invalidate();model=x;el('text').value=x.text;el('review').hidden=false
 el('source').textContent=fromSkill?'来自 Skill 的候选摘录，请与原件核对。':'本机按关键词提出候选，可能遗漏或选错。'
 for(const [k,t,q] of Intake.fields){
 const card=document.createElement('article');el('cards').append(card)
 card.innerHTML='<label for="'+k+'"></label><small></small><textarea rows="3" id="'+k+'"></textarea><small id="'+k+'Hint"></small><label><input type="checkbox" id="'+k+'Ok">确认用于快检</label>'
 card.children[0].textContent=t;card.children[1].textContent=q;el(k).value=x.quotes[k]
 el(k).oninput=()=>{el(k+'Ok').checked=false;update()};el(k+'Ok').onchange=update
 }
 update();el('review').scrollIntoView()
}
function canReplace(){return !el('text').value.trim()||confirm('替换当前文字和核对结果？')}
el('text').oninput=invalidate
el('clear').onclick=()=>{if(canReplace()){el('forget').click();invalidate();el('text').value=''}}
el('sample').onclick=()=>{if(canReplace())show(Intake.suggest(demo))}
el('file').onchange=async e=>{
 const f=e.target.files[0];e.target.value='';if(!f||!canReplace())return
 invalidate();const token=revision
 try{
 if(f.size>1000000||!/\.(json|txt|md)$/i.test(f.name))throw Error()
 const raw=new TextDecoder('utf-8',{fatal:true}).decode(await f.arrayBuffer()).replace(/\r\n?/g,'\n')
 if(token!==revision)return
 if(/\.json$/i.test(f.name)){
 const x=Intake.validate(JSON.parse(raw))
 if(x.text.includes('\r'))throw Error()
 el('text').value=x.text;await preview(false,x)
 }else {el('text').value=raw;await preview(false)}
 }catch{if(token===revision)el('status').textContent='文件未导入。请检查格式、大小、版本和原文摘录。'}
}
el('save').onclick=()=>{
 const a=document.createElement('a'),d=Intake.draft(update(),SIA)
 a.download='sia-l1-draft.json';a.href=URL.createObjectURL(new Blob([JSON.stringify(d,null,2)],{type:'application/json'}))
 a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
let cloud=false,provider='',editors=[],busy=false
if(!document.documentElement.hasAttribute('data-offline')&&location.hostname==='127.0.0.1'){
 fetch('/mode').then(r=>r.json()).then(x=>{
  if(!x.model)return
  cloud=x.cloud===true
  provider='本机模型 · '+x.model
  el('how').previousElementSibling.textContent='可选初评'
  el('how').textContent=provider+'。先检查文字，再决定是否发送。'
  el('aiRun').hidden=false;el('aiRun').textContent='检查文字并准备初评'
 }).catch(()=>{})
}
function revoke(){
 el('agree').checked=false;el('send').disabled=true
}
function closePreview(){
 editors=[];el('pairs').replaceChildren();el('privacy').hidden=true
 el('warning').textContent='';revoke()
}
function selected(){
 invalidate()
 const files=[...el('documents').files]
 el('names').replaceChildren()
 for(const f of files){const li=document.createElement('li');li.textContent=f.name;el('names').append(li)}
 el('merge').disabled=files.length<2||files.length>8
 el('status').textContent=files.length&&el('merge').disabled?'请选择 2 至 8 份文件。':''
}
el('documents').onchange=selected
el('forget').onclick=()=>{el('documents').value='';selected()}
el('merge').onclick=()=>preview(true)
el('scan').onclick=el('aiRun').onclick=()=>preview(false)
el('cancel').onclick=closePreview
el('agree').onchange=()=>{el('send').disabled=busy||!el('agree').checked}
async function preview(multi,skill=null){
 if(busy||model&&!confirm('重新检查会清除已有核对结果，继续吗？'))return
 invalidate()
 const token=revision
 try{
  const docs=multi?await Promise.all([...el('documents').files].map(async(f,i)=>{
   if(f.size>1000000||!/\.(txt|md|csv)$/i.test(f.name))throw Error('请选择不超过 1 MB 的 TXT、MD 或 CSV 文件。')
   return {name:'材料0'+(i+1)+f.name.slice(f.name.lastIndexOf('.')).toLowerCase(),text:new TextDecoder('utf-8',{fatal:true}).decode(await f.arrayBuffer()).replace(/\r\n?/g,'\n')}
  })):[{name:'材料01.txt',text:el('text').value}]
  if(token!==revision)return
  const limit=multi?18000:60000
  if(docs.some(d=>!d.text.trim()||d.text.includes('\0'))||docs.reduce((n,d)=>n+d.text.length,0)>limit)throw Error('每份资料都需有内容，合计不超过 '+limit+' 字。')
  const result=screening.mask(docs)
  el('stats').textContent=(result.stats?'已替换 '+result.stats:'未发现规则能识别的敏感信息')+'。请人工复查。'
  editors=docs.map(({name,text},i)=>{
   const label=document.createElement('label'),details=document.createElement('details'),orig=document.createElement('pre'),box=document.createElement('textarea')
   details.innerHTML='<summary>对照本地原文</summary>';orig.textContent=text;details.append(orig)
   label.textContent=name+' · 修改稿';box.rows=6;box.spellcheck=false;box.value=result.texts[i];box.oninput=revoke
   label.append(box);el('pairs').append(details,label)
   return {name,box,skill}
  })
  el('transfer').hidden=!provider
  el('targetInfo').textContent='发送至 '+provider+'，最多 18000 字。仅发送修改稿及通用编号，成功后替换原文。'+(cloud?'可能多次调用并计费。':'')
  el('privacy').hidden=false;el('privacy').scrollIntoView()
 }catch(e){if(token===revision)el('status').textContent=e instanceof TypeError?'读取失败，请检查文件是否为 UTF-8。':e.message}
}
el('applyMask').onclick=()=>finish(false)
el('send').onclick=()=>finish(true)
async function finish(send){
 if(busy||!editors.length||send&&(!provider||!el('agree').checked))return
 const docs=editors.map(({name,box})=>({name,text:box.value}))
 const multi=docs.length>1,text=docs.map(d=>multi?d.name+'\n'+d.text:d.text).join('\n\n')
 const token=++revision
 revoke()
 try{
  if(docs.some(d=>!d.text.trim()||d.text.includes('\0'))||text.length>(send||multi?18000:60000))throw Error('请检查空白内容或缩短材料。')
  if(screening.mask(docs).stats)throw Error('仍检测到敏感信息，请删除后重试。')
 }catch(e){el('warning').textContent=e.message;return}
 if(!send){
  const skill=editors[0].skill
  const preserve=skill&&skill.text===text
  const input=preserve?skill:Intake.suggest(text)
  el('forget').click();show(input,!!preserve);return
 }
 busy=true
 for(const {box} of editors)box.readOnly=true
 el('status').textContent='已发送修改稿，正在生成初评。'
 try{
  const payload=multi?{documents:docs}:{text}
  const res=await fetch('/review',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...payload,privacyReviewed:true,cloudConsent:cloud})})
  if(!res.ok)throw Error()
  const data=await res.json()
  if(token!==revision)return
  const input=Intake.validate(data.input)
  el('forget').click();show(input)
  el('source').textContent=provider+' 提取的候选原句，请核对。'
  el('brief').textContent=data.report;el('assessment').hidden=false;el('assessment').scrollIntoView()
 }catch{if(token===revision)el('status').textContent='初评未完成。请检查服务，或使用浏览器选句。'}
 finally{busy=false;for(const {box} of editors)box.readOnly=false;revoke()}
}
el('saveBrief').onclick=()=>{
 const link=document.createElement('a')
 link.href=URL.createObjectURL(new Blob([el('brief').textContent],{type:'text/plain;charset=utf-8'}))
 link.download='SIA-初评.txt';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),5000)
}
