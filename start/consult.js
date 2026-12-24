'use strict'
const by=id=>document.getElementById(id)
const input=by('files'), msg=by('status'), nav=document.querySelector('nav'), root=by('report')
fetch('/mode').then(res=>res.json()).then(({model})=>{
 if(model){
  by('mode').textContent='当前使用本机模型 '+model+'。仅选择同一项目和期次的脱敏资料。选择文件即确认已脱敏，并开始分析，复核各多运行一次本机模型。'
  input.disabled=false
 }
}).catch(()=>{msg.textContent='请通过社区版本机服务打开此页。'})
input.onchange=async()=>{
 if(!input.files.length)return
 const files=[...input.files], audit=by('audit'), deep=by('deep')
 input.disabled=audit.disabled=deep.disabled=true
 nav.hidden=true
 root.replaceChildren()
 bindPlan({})
 let timer
 try{
  if(files.length>8)throw Error()
  msg.textContent='正在本机读取…'
  const docs=[]
  for(const [i,f] of files.entries()){
   if(f.size>12000000)throw Error()
   const text=/\.(txt|md|csv)$/i.test(f.name)?new TextDecoder('utf-8',{fatal:true}).decode(await f.arrayBuffer()):await (await import('../workbook/read.mjs')).read(f)
   if(!text.trim())throw Error()
   docs.push({name:'doc'+i+'.txt',text})
  }
  const texts=screening.mask(docs).texts
  if(texts.join('').length>6000)throw Error()
  const start=Date.now()
  const tick=()=>msg.textContent='本机分析中，已等待 '+Math.floor((Date.now()-start)/1000)+' 秒。请勿重复提交。'
  timer=setInterval(tick,1000);tick()
  const res=await fetch('/consult',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({texts,privacyReviewed:true,audit:audit.checked,deep:deep.checked})})
  if(res.status===409){msg.textContent='已有分析正在进行，请等待。';return}
  if(!res.ok)throw Error()
  const r=await res.json()
  render(r)
  nav.hidden=false
  msg.textContent=r.gap?'请补充材料。':r.deliveryReview?.unavailable||r.methodReview?.unavailable?'部分复核未完成，请先核对初稿。':'报告已生成，请先核对证据再使用。'
 }catch{
  msg.textContent=timer?'模型未能生成可核对的报告。可缩短资料或回到工作簿手工评估。未自动重试。':'请核对文件格式及文字长度。图片或扫描页请先在本机转成文字。'
 }finally{
  clearInterval(timer)
  input.disabled=audit.disabled=deep.disabled=false
  input.value=''
 }
}

document.querySelector('#clear').onclick=()=>{root.replaceChildren();bindPlan({});nav.hidden=true;msg.textContent=''}
document.querySelector('#print').onclick=()=>window.print()
document.querySelector('#download').onclick=()=>{
 const link=document.createElement('a')
 link.href=URL.createObjectURL(new Blob(['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src \'none\';style-src \'unsafe-inline\'"><title>SIA 项目咨询报告</title>'+document.querySelector('style').outerHTML+'<main>'+root.outerHTML+'</main></html>'],{type:'text/html'}))
 link.download=root.textContent.includes('本机核对 · 未调用模型')?'SIA-预算表复核.html':'SIA-咨询报告.html';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),3000)
}

