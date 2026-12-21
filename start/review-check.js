/* Offline candidate review. Only the independently checked ledger supplies facts. */
(function(root){
"use strict";
const count=n=>Number.isSafeInteger(n)&&n>=0&&n<=1e9;
const valid=x=>{if(!x)throw Error("底稿无效，请核对范围、来源、目标与人数")};
const array=x=>Array.isArray(x)?x:[];
const same=(xs,ys)=>Array.isArray(xs)&&xs.length===ys.length&&new Set(xs).size===xs.length&&ys.every(n=>xs.includes(n));
const percent=(n,d)=>d?Math.round(n*10000/d)/100:null;
function calculate(m){
 valid(count(m.target));
 if(m.kind==="minimum"){
  valid(Array.isArray(m.results)&&m.results.every(r=>count(r.value)));
  const values=[...new Set(m.results.map(r=>r.value))];
  return {status:!values.length?"缺证":values.length>1?"冲突":values[0]>=m.target?"达到":"未达",values,refs:m.results.map(r=>r.ref)};
 }
 const {total,attended,tested,passed,target}=m;
 valid(m.kind==="rate"&&[total,attended,tested,passed].every(count)&&attended<=total&&tested<=total&&passed<=tested&&target<=100);
 const missing=total-tested,needed=Math.ceil(total*target/100);
 return {status:!tested?"缺证":passed>=needed?"达到":passed+missing<needed?"未达":"待核",
  rates:[percent(passed,tested),percent(passed,total),percent(passed+missing,total)],
  missing,absent:total-attended,failed:tested-passed,needed,shortfall:Math.max(0,needed-passed),refs:tested?[m.resultRef]:[]};
}
function review(book,answer){
 valid(book?.schema==="sia-review/1"&&book.scope&&book.scope===answer?.scope);
 valid(Array.isArray(book.sources)&&book.sources.length&&Array.isArray(book.measures)&&book.measures.length);
 const ids=new Map();
 for(const s of book.sources){
  valid(Number.isSafeInteger(s.id)&&s.id>0&&!ids.has(s.id)&&typeof s.text==="string"&&s.text.trim()&&s.role);
  ids.set(s.id,s);
 }
 function source(id,role){valid(ids.get(id)?.role===role)}
 const findings=[],computed={},seen=new Set();
 const flag=(where,code,message)=>findings.push({where,code,message});
 const paths=array(answer.paths);
 for(const m of book.measures){
  valid(typeof m.id==="string"&&/^[a-z][a-z0-9_-]*$/i.test(m.id)&&!seen.has(m.id));
  seen.add(m.id);source(m.planRef,"plan");
  const result=calculate(m);computed[m.id]=result;
  if(m.kind==="rate")source(m.baseRef,"base");
  valid(new Set(result.refs).size===result.refs.length);
  for(const n of result.refs)source(n,"result");
  const candidates=paths.filter(p=>p?.id===m.id);
  if(candidates.length!==1){flag(m.id,"coverage","目标遗漏或重复，需重新对照原计划。");continue}
  const p=candidates[0];
  if(!same(p.refs,result.refs)){
   const wrong=array(p.refs).filter(n=>!result.refs.includes(n));
   const roles=[...new Set(wrong.map(n=>ids.get(n)?.role))];
   flag(m.id,"source",roles.includes("base")?"报名或活动记录只能说明分母与交付。直接成果请单独引用实测记录。":
    "直接成果的出处不匹配。请核对期次、人群、重复引用和遗漏的冲突记录。");
  }
  if(p.status!==result.status)flag(m.id,"decision","按已核对的材料，应保留为“"+result.status+"”。");
  if(m.kind==="rate"&&(!Array.isArray(p.rates)||p.rates.length!==3||result.rates.some((n,i)=>n!==p.rates[i])))
   flag(m.id,"rates","请按实测人数和报名人数分别计算。没有分母时比例留空。");
 }
 for(const p of paths)if(!seen.has(p?.id))flag("设计","extra","出现未对应到本期承诺的路径，检查是否为长期愿景。");
 const gov=book.governance;
 valid(gov&&["待核","已核实","已证实违规"].includes(gov.status)&&Array.isArray(gov.refs)&&gov.refs.length&&same(gov.refs,gov.refs));
 source(gov.policyRef,"policy");
 for(const n of gov.refs)source(n,gov.status==="待核"?"gap":gov.status==="已核实"?"verified":"violation");
 if(answer.governance?.status!==gov.status||!same(answer.governance?.refs,gov.refs))
  flag("治理","governance","采购等执行判断须有对应的核验依据。制度、执行记录和独立事件应分别说明。");
 if(!array(answer.questions).length)flag("追问","missing","没有可供核对的追问。");
 const texts=[...array(answer.questions).map((text,i)=>["追问 "+(i+1),text]),...array(answer.notes).map((text,i)=>["正文 "+(i+1),text])];
 for(const [where,text] of texts){
  if(typeof text!=="string"||!text.trim()){flag(where,"empty","请检查文字是否完整。");continue}
  const t=text.normalize("NFKC").replace(/\s+/gu,"");
  for(const m of book.measures){
   const c=computed[m.id];
   if(m.kind==="rate"&&m.absenceTerm&&t.includes(m.absenceTerm)){
    const pos=t.indexOf(m.absenceTerm);
    const n=t.slice(0,pos).match(/(\d+)(?:名|位|人)(?:儿童|学员|学生)?$/)?.[1]??t.slice(pos+m.absenceTerm.length).match(/^(?:的)?(?:儿童|学生|学员)?(?:共|有|为)?(\d+)(?:名|人|位)/)?.[1];
    if(n!==undefined&&Number(n)!==c.absent)flag(where,"population",m.absenceTerm+"的人数应为 "+m.total+" − "+m.attended+" = "+c.absent+" 人。请勿与未通过或未测人数混用。");
   }
   if(m.longitudinal&&where.startsWith("追问")&&/家庭|户数/.test(t)&&/每周|逐周/.test(t)&&!/同一|连续|逐户|达标家庭/.test(t))
    flag(where,"continuity","各周总户数不能证明同一家庭连续参与。请在本地逐户核对，只反馈连续达标和缺记录的户数。");
  }
  const clauses=t.split(/[，。；！？,;!?]/);
  if(clauses.some(part=>/(?:提供|上传|提交|交出|发来|索取|发送|补交|上报|收集).*(?:姓名|名单|实名|联系方式|电话|原件|身份证|逐人|逐户明细|逐笔|各笔|明细|原始记录)/.test(part.replace(/(?:拒绝|不要|不需|不得|禁止|无需|不必|不采纳|请勿|不允许)(?:再|向外)?(?:提供|上传|提交|索取|发送|补交|收集)/g,""))))
   flag(where,"privacy","请在本地核实明细，只反馈必要的汇总。匿名逐笔表仍可能披露多余信息。");
  if(clauses.some(part=>!/(?:不能|不可|不应|未能|无法|无据|不成立|缺乏|不足以|尚不能)/.test(part)&&/(?:项目使|项目让|项目导致|项目带来|通过.{1,12}新学会|因项目).{0,30}(?:提升|提高|改善|学会|新增)|通过.{1,12}新学会/.test(part)))
   flag(where,"causal","请先核实基线、可比性及其他解释，避免将期末表现直接归因于项目。");
 }
 return {schema:"sia-review-result/1",scope:book.scope,computed,findings,
  status:findings.length?"待修订":"待人工复核"};
}
if(typeof module!=="undefined"&&module.exports)module.exports={review,calculate};
else root.siaReview=review;
})(globalThis);
if(typeof require==="function"&&typeof module!=="undefined"&&require.main===module){
 try{
  const read=p=>JSON.parse(require("node:fs").readFileSync(p,"utf8").replace(/^\uFEFF/,""));
  const out=module.exports.review(read(process.argv[2]),read(process.argv[3]));
  console.log(JSON.stringify(out,null,2));
  if(out.findings.length)process.exitCode=2;
 }catch{console.error("输入缺失或范围、格式、来源与人数校验未通过。");process.exitCode=1}
}
