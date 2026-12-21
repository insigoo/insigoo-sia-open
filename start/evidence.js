/* Candidate interface for counts at one endpoint. No scoring or network calls. */
(function(root){
"use strict";
function requireTrue(ok){if(!ok)throw Error("底稿字段或来源不完整，请核对原件")}
function assess(doc,answers){
 const {version,project,period,targets,sources}=doc;
 requireTrue(version==="sia-evidence/0.1" && project && period && Object.keys(targets).length && sources.length);
 const ids=new Set(), roles=["plan","approved","action","result"];
 for(const s of sources){
   requireTrue(Number.isSafeInteger(s.id)&&s.id>0&&!ids.has(s.id)&&s.file&&s.locator&&s.text&&s.period&&Object.hasOwn(targets,s.target));
   requireTrue([...roles,"baseline","draft"].includes(s.role)&&Number.isSafeInteger(s.count)&&s.count>=0);
   ids.add(s.id);
 }
 requireTrue(Object.keys(answers).length===Object.keys(targets).length);
 return Object.entries(targets).map(([id,title])=>{
   const proposal=answers[id];
   requireTrue(Array.isArray(proposal)&&proposal.length===5);
   const [original,revision,activity,outcome,claim]=proposal;
   requireTrue(Array.isArray(activity)&&Array.isArray(outcome)&&["达到","未达","冲突","缺证"].includes(claim));
   const cited=[[original],[revision],activity,outcome].map((xs,i)=>i<2&&xs[0]===0?[]:xs);
   const local=sources.filter(s=>s.target===id&&s.period===period);
   const lists=roles.map(role=>local.filter(s=>s.role===role));
   const [plans,changes,actions,results]=lists;
   const issues=[];
   for(const [i,xs] of cited.entries()){
     const wanted=lists[i].map(s=>s.id);
     if(new Set(xs).size!==xs.length)issues.push("重复引用");
     for(const x of xs)if(!wanted.includes(x))issues.push(ids.has(x)?"范围或用途不符":"编号不存在");
     if(wanted.some(n=>!xs.includes(n)))issues.push("漏引资料");
   }
   const goal=plans.length===1&&changes.length<=1?(changes[0]||plans[0]).count:null;
   const values=new Set(results.map(s=>s.count));
   const comparison=values.size>1?"冲突":!values.size||goal===null?"缺证":results[0].count>=goal?"达到":"未达";
   if(claim!==comparison)issues.push("判断与复算不符");
   const question=issues.length?"请核对引用与材料范围，暂不采用模型判断。":
     comparison==="冲突"?"请提供同一考核时点的去重明细，说明哪个版本有效。":
     goal===null?"请核实原目标和变更批准记录。":
     comparison==="缺证"?"请补充本期结业考核记录，出席和入学测验不能代替结业表现。":
     "请核实目标与考核使用相同人群和判定标准。";
   return {id,title,goal,claim,comparison,issues:[...new Set(issues)],question,
     status:issues.length?"拦截":comparison==="冲突"||comparison==="缺证"?"待补证":"待人工确认",
     evidence:lists.flat(),excluded:local.filter(s=>!roles.includes(s.role))};
 });
}
if(typeof module!=="undefined"&&module.exports)module.exports=assess;
else root.siaAssess=assess;
})(globalThis);
if(typeof module!=="undefined"&&typeof require==="function"&&require.main===module){
 const fs=require('node:fs');
 try{
  if(process.argv.length!==4)throw Error();
  const read=p=>JSON.parse(fs.readFileSync(p,'utf8').replace(/^\uFEFF/,''));
  const rows=module.exports(read(process.argv[2]),read(process.argv[3]));
  process.stdout.write(JSON.stringify(rows,null,2)+'\n');
  if(rows.some(r=>r.status==='拦截'))process.exitCode=2;
 }catch{console.error('请检查底稿和判断文件的路径、格式及来源字段。');process.exitCode=1}
}
