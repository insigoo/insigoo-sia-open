'use strict';
const screening=(()=>{
 const rules=[
 ['邮箱',/[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}/gi],
 ['证件',/(?<!\d)\d{17}[\dxX](?!\d)/g],
 ['手机',/(?<!\d)(?:\+?86[ -]?)?1[3-9]\d[ -]?\d{4}[ -]?\d{4}(?!\d)/g],
 ['长号码',/(?<!\d)(?:\d[ -]?){14,18}\d(?!\d)/g],
 ['固定电话',/0\d{2,3}[- ]?\d{7,8}(?!\d)/g],
 ['地址',/((?:家庭住址|详细地址|居住地址|地址|住址)\s*[:：]\s*)(?!【)([^，,；;。\n]+)/g],
 ['人员',/((?:姓名|联系人|负责人|受益人|学员姓名|监护人|填表人)\s*[:：]\s*)([\u3400-\u9fff·]{2,12})(?=[\s，,；;。！、]|$)/g]
 ]
 function mask(docs){
  const aliases=new Map(),stats=new Map()
  function replace(kind,v){
   if(!aliases.has(kind))aliases.set(kind,new Map())
   const map=aliases.get(kind)
   if(!map.has(v))map.set(v,'【'+kind+String(map.size+1).padStart(3,'0')+'】')
   stats.set(kind,(stats.get(kind)||0)+1)
   return map.get(v)
  }
  const texts=docs.map(d=>{
   let text=d.text
   if(d.name.endsWith('.csv')){
    const lines=text.split('\n'),head=lines[0].split(',').map(s=>s.trim())
    const kinds=head.map(h=>/^(姓名|学员姓名|联系人|监护人|负责人|受益人姓名)$/.test(h)?'人员':/^(地址|住址|家庭住址|身份证号|电话|手机|银行卡号|账号)$/.test(h)?'隐私':null)
    if(kinds.some(Boolean)){
     if(text.includes('"'))throw Error('带引号的敏感表格请先在本地整理为简单 CSV。')
     text=[lines[0],...lines.slice(1).map(l=>{
      if(!l.trim())return l
      const cells=l.split(',')
      if(cells.length!==head.length)throw Error('请先核对表格行列。')
      return cells.map((v,i)=>kinds[i]&&v.trim()&&!/^【(人员|隐私)\d+】$/.test(v.trim())?replace(kinds[i],v.trim()):v).join(',')
     })].join('\n')
    }
   }
   for(const [kind,re] of rules)text=text.replace(re,(v,p,x)=>typeof p==='string'?p+replace(kind,x):replace(kind,v))
   return text
  })
  return {texts,stats:[...stats].map(([k,n])=>k+' '+n+' 处').join('、')}
 }
 return {mask}
})()
