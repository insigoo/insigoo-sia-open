"use strict";
const SIA = (() => {
  // Only default L1 quick checks. No alternate signal scoring or N/A.
  const version = "sia-l1/3", rules = "3.5.0-default";
  const questions = [
    ["受益群体是否明确？","列出服务地区、对象特征和筛选条件。单个故事不能代表整个群体。","Are beneficiaries clearly defined?","Describe location, eligibility and selection criteria beyond one story."],
    ["项目目标能否验证？","补充变化指标、目标值和验证时间，说明如何核实。","Can the goal be verified?","Specify the indicator, target, deadline and verification method."],
    ["能否区分产出与成果？","分别记录交付数量与受益方发生的变化。计划不能替代已有成效。","Are outputs distinct from outcomes?","Separate delivery counts from observed change. Plans cannot replace results."],
    ["行动如何带来成果？","解释活动、中间机制与成果的联系。问题成因不能代替项目机制。","How do actions lead to outcomes?","Connect activities, mechanisms and outcomes using the intervention itself."],
    ["核心假设是否写明？","说明干预生效的前提、参数和验证办法。预算合规条款不计入。","Are key assumptions explicit?","State conditions and parameters for success. Budget safeguards do not count."],
    ["目标、方法和行动是否一致？","为每个目标匹配方法和具体行动，检查遗漏。","Do goals, methods and activities align?","Map each goal to a method and concrete activities."],
    ["成果声明有证据吗？","提供本项目的测量记录或推论依据，区分外部数据。","Are outcome claims supported?","Identify project-specific measurements or reasoning separately from external data."],
    ["没有这个项目会怎样？","说明既有政策、替代服务以及仍未满足的需求。","What would happen without the project?","Check existing policies, alternative services and unmet needs."],
    ["受益方如何参与或反馈？","说明受益方参与决策或投诉响应流程。机构回访本身不足以证明参与。","How do participants have a voice?","Document decision roles or grievance response. Follow-up alone is insufficient."],
    ["是否识别潜在负面影响？","列出项目可能造成的伤害、监测办法和应对措施。","Are possible harms identified?","Identify adverse effects of the intervention, monitoring and mitigation."]
  ];
  const blankRow = () => ({task:null,extra:[],gap:"",section:"B",quote:"",reason:"",score:null,role:"",origin:"manual"});
  const blank = () => ({version,rules,source:{A:"",B:"",C:""},rows:questions.map((_,i)=>({...blankRow(),section:[2,6,9].includes(i)?"C":"B"}))});
  const tier = n => n>=6 ? 2 : n>=3 ? 1 : 0;
  const labels = [["暂不推荐","补充复评","优先推进"],["Defer","Revise and review","Prioritise"]];
  const mark = n => n===null ? "…" : ["❌","⚠️","✅"][n*2];
  function check(ok, msg="Invalid format / 格式错误") { if(!ok) throw Error(msg); }
  function shape(o, model) {
    check(o && typeof o==="object" && !Array.isArray(o) &&
      Object.keys(o).length===Object.keys(model).length && Object.keys(model).every(k=>Object.hasOwn(o,k)));
  }
  const gaps=["","no_field","not_disclosed","not_collected","unverified"];
  function upgrade(d){
    if(d?.version==="sia-l1/2"){
      check(Array.isArray(d.rows));
      return {...d,version,rows:d.rows.map(r=>{
        check(r && !Object.hasOwn(r,"task"));
        return {...r,task:null};
      })};
    }
    if(d?.version!=="sia-l1/1")return d;
    check(Array.isArray(d.rows));
    return {...d,version,rows:d.rows.map(r=>{
      shape(r,{section:0,quote:0,reason:0,score:0,role:0,origin:0});
      return {...r,extra:[],gap:"",task:null};
    })};
  }
  function citations(r){
    return [...(r.quote?[{section:r.section,quote:r.quote}]:[]),...r.extra];
  }
  function compare(before,after){
    before=upgrade(before);after=upgrade(after);
    const a=compute(before),b=compute(after);
    const changes=before.rows.map((r,i)=>{
      const next=after.rows[i];
      const keys=row=>citations(row).map(c=>JSON.stringify([c.section,c.quote]));
      const left=keys(r),right=keys(next);
      return {q:i+1,added:right.filter(x=>!left.includes(x)).length,
        removed:left.filter(x=>!right.includes(x)).length,
        gapBefore:r.gap,gapAfter:next.gap,from:r.score,to:next.score};
    });
    return {changes,delta:a.pending.length||b.pending.length?null:b.low-a.low,publishable:false};
  }
  function validateRow(r,i,source) {
    shape(r,blankRow());
    const msg="Q"+(i+1)+" · ";
    check(["A","B","C"].includes(r.section) && ["manual","candidate"].includes(r.origin));
    check([null,0,0.5,1].includes(r.score) && ["","self","peer"].includes(r.role));
    check([r.quote,r.reason].every(x=>typeof x==="string"));
    if(r.quote) check(r.quote.trim() && source[r.section].includes(r.quote),msg+"引文与原文不符 / Quote mismatch");
    check(gaps.includes(r.gap) && Array.isArray(r.extra));
    const seen=new Set();
    for(const c of citations(r)){
      shape(c,{section:0,quote:0});
      const key=JSON.stringify([c.section,c.quote]);
      check(["A","B","C"].includes(c.section) && typeof c.quote==="string" &&
        c.quote.trim() && source[c.section].includes(c.quote) && !seen.has(key),
        msg+"引文重复或不匹配 / Duplicate or unmatched quote");
      seen.add(key);
    }
    if(r.task!==null){
      const a=r.task;
      shape(a,{action:0,owner:0,due:0,need:0,state:0,proof:0});
      check(Object.values(a).every(v=>typeof v==="string") && a.action.trim() && a.need.trim() &&
        ["todo","doing","review","done"].includes(a.state),msg+"请填写行动和证据要求 / Action and evidence required");
      if(a.due) check(/^\d{4}-\d{2}-\d{2}$/.test(a.due) && Number.isFinite(Date.parse(a.due)) &&
        new Date(a.due).toISOString().slice(0,10)===a.due,msg+"日期无效 / Invalid date");
      if(["review","done"].includes(a.state))check(a.proof.trim() && a.owner.trim() && a.due,
        msg+"需责任人、期限和证据索引 / Owner, date and evidence required");
      if(a.state==="done")check(r.score!==null && r.quote.trim(),msg+"需先复核判分并附引文 / Review and cite first");
    }
    if(r.score===null) return;
    check(Object.values(source).some(v=>v.trim()),"缺少材料 / Missing source");
    check(r.role && r.reason.trim(),msg+"需要角色和理由 / Role and reason required");
    if(r.score>0) {
      check(r.quote.trim(),msg+"需要原文 / Quote required");
      const allowed=["B","AB","C","B",r.score===0.5?"AB":"B","B","C","AB","B","BC"];
      check(allowed[i].includes(r.section),msg+"请核对证据段 / Check source section");
    }
  }
  function compute(d) {
    d=upgrade(d);
    shape(d,blank()); shape(d.source,blank().source);
    check(d.version===version && d.rules===rules && Array.isArray(d.rows) && d.rows.length===10);
    check(Object.values(d.source).every(x=>typeof x==="string" && !x.includes("\r")));
    let low=0, pending=[], counts=[0,0,0];
    for(const [i,r] of d.rows.entries()){
      validateRow(r,i,d.source);
      if(r.score===null) pending.push(i+1);
      else { low+=r.score; counts[r.score*2]++; }
    }
    const high=low+pending.length;
    return {rules,low,high,pending,counts,crosses:tier(low)!==tier(high),
      tier:pending.length?null:tier(low),publishable:false};
  }
  function plan(input,en=false){
    const d=structuredClone(upgrade(input));
    compute(d);
    d.rows.forEach((r,i)=>{
      if(!r.task && (r.score!==1 || r.gap)){
        r.task={action:questions[i][en?3:1],owner:"",due:"",state:"todo",proof:"",
          need:(en?"Dated record and source for ":"注明日期与来源，提供核实记录 · ")+questions[i][en?2:0]};
      }
    });
    return d;
  }
  function candidates(d,list){
    check(Array.isArray(list) && list.length>0);
    const copy=structuredClone(upgrade(d)), seen=new Set();
    for(const item of list){
      shape(item,{q:0,section:"",quote:""});
      const {q,section,quote}=item;
      check(Number.isInteger(q) && q>=1 && q<=10 && !seen.has(q) && typeof quote==="string" && quote.trim());
      seen.add(q);
      const row=copy.rows[q-1];
      check(row.score===null && !row.quote && !row.extra.length && !row.reason,"已有记录 / Occupied Q"+q);
      Object.assign(row,{section,quote,origin:"candidate"});
    }
    compute(copy);
    return copy;
  }
  // Public-facing summary is built exclusively from fixed strings and validated scores.
  function report(d,en=false){
    const s=compute(d), lang=Number(en), t=(a,b)=>en?b:a;
    const lines=["# SIA L1 · "+t("项目自检","Project self-check"),rules+" · publishable=false",
      t("仅供内部改进。未披露不代表未开展。不得排名或单独用于资助决策。","Internal learning only. Missing disclosure does not establish absence. No ranking or funding decisions based on this alone."),
      s.tier===null ? s.low+"–"+s.high+" / 10 · "+t("待复核","Pending")+(s.crosses?t(" · 可能跨档"," · May cross tiers"):"") :
        s.low+" / 10 · "+labels[lang][s.tier],
      s.counts.map((n,i)=>mark(i/2)+" × "+n).join(" · ")];
    questions.forEach((q,i)=>{
      const n=d.rows[i].score;
      lines.push("## Q"+(i+1)+" "+mark(n)+" "+q[2*lang]);
      if(n!==1) lines.push(q[2*lang+1]);
    });
    return lines.join("\n\n")+"\n";
  }
  return {questions,blank,compute,candidates,report,mark,labels,gaps,compare,upgrade,plan};
})();
if(typeof module!=="undefined") module.exports=SIA;


