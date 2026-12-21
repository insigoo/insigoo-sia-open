/* Candidate L2 checks for one binary endpoint. No identifiers or network required. */
(function(root){
"use strict";
const need=(v,msg)=>{if(!v)throw new Error(msg)};
function count(v,max=1e9){
 need(Number.isSafeInteger(v)&&v>=0&&v<=max,"人数缺失或相互矛盾，请检查是否为同一范围的去重人数。");
 return v;
}
const range=(lo,hi)=>{need(lo<=hi,"交叉人数与已知总数矛盾，请重新核对。");return [lo,hi]};
const exact=n=>[n,n];
const rate=(n,d)=>d?100*n/d:null;
const clip=(r,n)=>n==null?r:range(Math.max(r[0],count(n)),Math.min(r[1],n));
const text=s=>typeof s==="string"&&s.trim().length>0;
function attendance(m){
 const N=count(m.total),A=count(m.attended,N),T=count(m.tested,N),P=count(m.passed,T),M=N-T,F=T-P;
 const target=count(m.target,100);
 need(target>0,"本工具仅支持正整数百分比目标。");
 const c=m.cross??{};
 need(typeof c==="object"&&!Array.isArray(c)&&Object.keys(c).every(k=>["tested","passed","source"].includes(k)),"不支持的交叉字段。");
 if(c.tested!=null||c.passed!=null)need(text(c.source),"请说明已核实的交叉记录来自哪里。");
 // X=attended and passed, Y=attended and tested. 0<=Y-X<=F.
 const x=clip(range(Math.max(0,A+P-N),Math.min(A,P)),c.passed);
 const y=clip(range(Math.max(0,A-M),Math.min(A,T)),c.tested);
 const pass=range(Math.max(x[0],y[0]-F),Math.min(x[1],y[1]));
 const tested=range(Math.max(y[0],x[0]),Math.min(y[1],x[1]+F));
 const missing=[A-tested[1],A-tested[0]];
 const required=Math.ceil(N*target/100);
 const decision=(lo,hi,d)=>!d?"无分母":lo*100>=target*d?"达到":hi*100<target*d?"未达":"待核";
 const denom=m.denominator;
 need(["registered","attended","tested"].includes(denom),"请核实原定目标的分母。");
 // Extreme potential successes among attendees = A minus the fewest observed failures.
 const maxAttended=A-Math.max(0,tested[0]-pass[1]);
 const [lo,hi,d]=denom==="registered"?[P,P+M,N]:denom==="attended"?[pass[0],maxAttended,A]:[P,P,T];
 return {pass,tested,missing,confirmedRate:A?pass.map(n=>rate(n,A)):null,
  sampleRate:rate(P,T),registrationRate:N?[rate(P,N),rate(P+M,N)]:null,
  goal:{denominator:denom,size:d,required:denom==="registered"?required:Math.ceil(d*target/100),
   possibleCount:[lo,hi],possibleRate:d?[rate(lo,d),rate(hi,d)]:null,
   status:!d?"无分母":!T?"缺证":decision(lo,hi,d)}};
}
function compare(m,b){
 if(!b||b.mode==="none")return {mode:"none",message:"没有可比基线，不能判断能力是否提升。"};
 if(b.comparable!==true)return {mode:"stop",message:"先核实两次测量的指标、判定标准与对象范围，暂停比较。"};
 need(text(b.source),"需注明前测或配对汇总的出处。");
 const n=count(b.size),k=count(b.passed,n),T=m.tested,P=m.passed;
 need(["similar","paired"].includes(b.mode),"请确认前后测的对应关系。");
 if(!n||!T)return {mode:"stop",message:"至少一次没有实测对象，暂不计算变化。"};
 if(b.mode==="similar")return {mode:b.mode,points:rate(P,T)-rate(k,n),message:"仅描述可比群体通过率差异，不推断个人进步或失访人数。"};
 // Paired mode requires a complete baseline and every follow-up linked to it.
 need(n===m.total&&b.linked===true,"本模式须有全员基线，并确认每名后测者都与前测逐人对应。");
 const lost=n-T,base=count(b.retainedPassed,T);
 need(base<=k&&k-base<=lost,"配对者的前测通过人数与全员前测不相容。");
 const gain=clip(range(Math.max(0,P-base),Math.min(P,T-base)),b.gained);
 const decline=gain.map(x=>x+base-P);
 return {mode:b.mode,matched:T,lost,coverage:rate(T,n),points:rate(P-base,T),gain,decline,
  cohortPoints:[rate(P-k,n),rate(P+lost-k,n)],
  message:"只对配对者描述变化。全体范围分别假设失访者全部未通过或全部通过，不能据此认定因果。"};
}
function review(doc){
 need(doc?.schema==="sia-l2-groups/1"&&text(doc.scope)&&text(doc.source),"请注明项目、期次、资料出处和版本。");
 need(doc.samePopulation===true,"请先确认四项人数属于同一期、同一登记范围，且均已去重。");
 const m=doc.measure,stats=attendance(m),change=compare(m,doc.before);
 need((doc.notes==null||Array.isArray(doc.notes))&&(doc.claims==null||Array.isArray(doc.claims)),"请核实声明和文字列表。");
 const findings=[];
 function check(where,field,value,digits=1){
  const r=stats[field];
  need(["pass","tested","missing","confirmedRate"].includes(field)&&Number.isFinite(value)&&Number.isInteger(digits)&&digits>=0&&digits<=6,"不支持的声明类型或数值。");
  const unit=field==="confirmedRate"?"%":" 人";
  const fmt=v=>unit==="%"?Number(v.toFixed(digits)):v;
  if(!r||r[0]!==r[1]||fmt(r[0])!==value){
   findings.push({where,field,value,range:r,message:!r?"分母为零，不能报告比例。":
    r[0]===r[1]?"与已核实的人数不符，应为 "+fmt(r[0])+unit+"。":
    "现有记录只支持 "+fmt(r[0])+unit+" 至 "+fmt(r[1])+unit+"，不能写成确定值。"});
  }
 }
 for(const v of doc.claims??[]){need(text(v?.where),"请注明声明位置。");check(v.where,v.field,v.value,v.digits)}
 for(const [i,s] of (doc.notes??[]).entries()){
  need(text(s),"待核文字不能为空。");
  for(const clause of s.normalize("NFKC").split(/[，,。；;！？]/)){
   if(/假如|假设|如果|若|至多|至少|可能|不能|不足以|上限|下限|范围|最多|最少|不超过|至\d|[~–—]/.test(clause))continue;
   const pct=clause.match(/(?:出席者|参课者|上课学员)(?:口径|中的通过率|通过率)(?:为|是|达|约为)(\d+(?:\.\d+)?)%/);
   if(pct)check('第 '+(i+1)+' 句','confirmedRate',Number(pct[1]),(pct[1].split('.')[1]||'').length);
   const abs=clause.match(/(\d+)(?:名|位)(?:出席者|参课者|上课学员)(?:未测|缺测|未参加测验)/);
   if(abs)check('第 '+(i+1)+' 句','missing',Number(abs[1]));
  }
 }
 return {scope:doc.scope,stats,change,findings,status:findings.length?"待修订":"待人工复核"};
}
// Combine with the frozen v1 checker only when its registration denominator applies.
function combined(book,answer,options){
 const check=typeof module!=="undefined"&&module.exports?require("./review-check.js").review:root.siaReview;
 need(typeof check==="function","请先加载 review-check.js。");
 const prior=check(book,answer);
 const rates=book.measures.filter(m=>m.kind==="rate");
 need(options?.scope===book.scope&&rates.length===1&&rates[0].id===options.id&&options.denominator==="registered","旧版合并仅限同一版本的单一登记人数指标。");
 const m=rates[0];
 need(!m.denominator||m.denominator==="registered","原计划分母不一致。");
 const group=review({schema:"sia-l2-groups/1",scope:book.scope,source:options.source,
  samePopulation:options.samePopulation,measure:{...m,denominator:options.denominator,cross:options.cross},
  before:options.before,claims:options.claims,notes:answer.notes});
 const findings=prior.findings.concat(group.findings.map(f=>({...f,code:"group"})));
 return {...prior,groups:{stats:group.stats,change:group.change},findings,status:findings.length?"待修订":"待人工复核"};
}
const api={attendance,compare,review,combined};
if(typeof module!=="undefined"&&module.exports)module.exports=api;
else root.siaGroups=api;
})(globalThis);
if(typeof require==="function"&&typeof module!=="undefined"&&require.main===module){
 try{
  const read=f=>JSON.parse(require('node:fs').readFileSync(f,'utf8').replace(/^\uFEFF/,''));
  if(![3,5].includes(process.argv.length))throw Error();
  const file=read(process.argv[2]);
  const result=process.argv.length===5?module.exports.combined(file,read(process.argv[3]),read(process.argv[4])):module.exports.review(file.doc??file);
  console.log(JSON.stringify(result,null,2));
  if(result.findings.length)process.exitCode=2;
 }catch(e){console.error('请核对输入结构、人数范围与配对条件。');process.exitCode=1}
}
