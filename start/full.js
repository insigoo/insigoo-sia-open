"use strict";
const $=id=>document.getElementById(id);
let files=[], url, generation=0, ready=false, destination=null;
function reset(){
  generation++;
  if(url) URL.revokeObjectURL(url);
  url=null; $("download").hidden=true; $("download").removeAttribute("href");
  $("state").textContent=""; $("run").disabled=true;
}
function ordered(){return [...files].sort((a,b)=>Number(b===files[$("plan").selectedIndex])-Number(a===files[$("plan").selectedIndex]));}
function show(){
  reset();
  $("order").replaceChildren(...ordered().map(f=>{let li=document.createElement("li");li.textContent=f.name;return li;}));
  $("run").disabled=!ready||files.length<2;
}
$("plan").onchange=show;
$("docs").onchange=()=>{
  reset(); $("choice").hidden=true; $("plan").replaceChildren(); $("order").replaceChildren();
  files=Array.from($("docs").files);
  if(!files.length)return;
  if(files.length<2||files.length>8||files.some(f=>!f.size||f.size>1e7||!/[.](docx|xlsx|pdf|md|txt|csv)$/i.test(f.name))||files.reduce((a,f)=>a+f.size,0)>2e7){
    $("state").textContent="请核对文件数量、格式和大小，再一起选择。";return;
  }
  files.forEach(f=>$("plan").add(new Option(f.name)));
  $("plan").selectedIndex=Math.max(0,files.findIndex(f=>/项目书|计划书|申请书|方案|签批书/.test(f.name)));
  $("choice").hidden=false;show();
};
$("clear").onclick=()=>{const pending=$("docs").disabled&&ready;$("docs").value="";$("docs").onchange();if(pending)$("state").textContent="已清空页面。正在进行的本机计算结束后会丢弃结果。";};
async function encode(f){
  const data=new Uint8Array(await f.arrayBuffer());let str="";
  for(let i=0;i<data.length;i+=16384)str+=String.fromCharCode(...data.subarray(i,i+16384));
  return {ext:f.name.split(".").pop().toLowerCase(),data:btoa(str)};
}
$("run").onclick=async()=>{
  if(!ready||files.length<2||$("run").disabled)return;
  if(destination&&!confirm("确认将脱敏后的全部文字发送至 "+destination+" 生成报告？最多调用两次，可能产生费用。请确认你有权发送，且接受该服务的数据处理条款。"))return;
  reset();const id=generation;
  $("docs").disabled=$("plan").disabled=true;
  $("state").textContent="正在提取文字并核对目标和考核记录。模型可能需要几分钟，请保持页面打开。";
  try{
    const batch=await Promise.all(ordered().map(encode));if(id!==generation)return;
    const res=await fetch("/full",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({files:batch,privacyReviewed:true,...(destination?{cloudConsent:true,destination}:{})})});
    const text=await res.text();if(id!==generation)return;
    if(!res.ok){$("state").textContent=res.status===422?text:res.status===409?"本机正在处理另一份报告，请稍后再试。":"未生成报告，请检查本机服务。";return;}
    url=URL.createObjectURL(new Blob([text],{type:"text/html;charset=utf-8"}));
    $("download").href=url;$("download").hidden=false;
    $("state").textContent="报告已生成。请按上方材料顺序核对引用和评分，再决定是否分享。";
  }catch{if(id===generation)$("state").textContent="读取失败或本机服务中断，请检查文件和服务。";}
  finally{$("docs").disabled=$("plan").disabled=false;$("run").disabled=!files.length;}
};
fetch("/mode").then(r=>r.json()).then(m=>{
  if(m.cloud){
    if(!m.destination||!m.model)throw Error();
    destination=m.destination;
    $("status").textContent="云端评估 · "+destination+"。选文件不会发送。确认后将发送提取的全部文字，可能计费。数据留存由服务商决定。敏感资料请改用离线模式。";
    $("run").textContent="确认发送并生成报告";
    ready=true;$("docs").disabled=false;return;
  }
  ready=!!m.model&&!m.cloud;$("docs").disabled=!ready;
  $("status").textContent=ready?"本机模型已就绪 · "+m.model:"本机模型未开启。请用 python start/serve.py --ai 启动，也可以直接手动自查。";
}).catch(()=>{$("status").textContent="请从社区版本机服务打开本页。";});
