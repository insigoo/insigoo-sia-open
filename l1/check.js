"use strict";
const fs=require("node:fs");
const sia=require("./core");
try{
  const [, ,file,format="json"]=process.argv;
  if(!file || !["json","en","zh"].includes(format))throw Error("node check.js draft.json [json|en|zh]");
  const draft=JSON.parse(fs.readFileSync(file,"utf8").replace(/^\uFEFF/,""));
  const s=sia.compute(draft);
  process.stdout.write(format==="json"?JSON.stringify(s,null,2)+"\n":sia.report(draft,format==="en"));
}catch(e){
  console.error(e instanceof SyntaxError?"Invalid JSON":e.message);
  process.exitCode=1;
}
