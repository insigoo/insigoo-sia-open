'use strict';
const Intake=(()=>{
 const fields=[
 ['need','为什么要做？','谁遇到了什么困难？','A',/需求|困难|缺少|背景|不便|难以|不足|无法/],
 ['people','服务谁？','面向谁，有哪些参加条件？','B',/面向|服务对象|招募|参加者|针对/],
 ['goal','想看到什么改变？','到什么时候，希望谁能做到什么？','B',/目标|希望|力争|预期|至少/],
 ['action','准备怎样做？','有哪些活动，怎样帮助人们发生改变？','B',/计划|拟开展|安排|组织|通过|将开展|每周/],
 ['progress','实际做到了哪一步？','已有交付或测量记录吗？筹备期可以留空。','C',/已完成|已经|实际|截至|共开展|结课记录|实测|进展/],
 ['measure','怎样核实变化？','由谁、何时、按什么标准测量？','B',/测量|测验|前测|后测|考核|复测|判定标准/]
 ]
 const version='sia-intake/1',limit=60000
 function check(ok){if(!ok)throw Error('请检查文件版本、字段和摘录。每段摘录都须与原文逐字相符。')}
 function validate(x){
 check(x&&Object.keys(x).sort().join()==='format,quotes,text'&&x.format===version&&typeof x.text==='string'&&x.text.trim()&&x.text.length<=limit&&!x.text.includes('\0'))
 const q=x.quotes
 check(q&&Object.keys(q).sort().join()===fields.map(f=>f[0]).sort().join())
 fields.forEach(([k])=>check(typeof q[k]==='string'&&(!q[k]||q[k].trim()&&x.text.includes(q[k]))))
 return x
 }
 function suggest(text){
 const ss=text.match(/[^。！？\n]+[。！？]?/gu)||[]
 const quotes={}
 for(const [k,,,section,re] of fields){
 const pick=ss.find(s=>re.test(s)&&(section!=='C'||!/计划|预计|拟于|尚未|预期|希望|将于/.test(s)))
 quotes[k]=pick?pick.trim():''
 }
 return validate({format:version,text,quotes})
 }
 function draft(x,core){
 validate(x)
 const d=core.blank()
 for(const s of ['A','B','C']){
 const parts=fields.filter(f=>f[3]===s).map(f=>x.quotes[f[0]]).filter(Boolean)
 d.source[s]=[...new Set(parts)].sort((a,b)=>x.text.indexOf(a)-x.text.indexOf(b)).join('\n')
 }
 check(Object.values(d.source).some(Boolean));core.compute(d);return d
 }
 return {fields,version,validate,suggest,draft,limit}
})()
if(typeof module!=='undefined')module.exports=Intake
