"""Fail closed on missing delivery evidence. Inspect rendered HTML in a network-blocked browser."""
import argparse, sys
from pathlib import Path
from check import POLICY,need

def audit(page,required=()):
    # Evaluate visible content only. Read no project text into logs.
    return page.evaluate("""([rules,required]) => {
      const shown = e => e && e.getClientRects().length && getComputedStyle(e).visibility==='visible' && getComputedStyle(e).opacity!=='0'
      const find=(root,sel)=>Array.from(root.querySelectorAll(sel)).filter(shown)
      const rich = e => shown(e) && e.innerText.trim().length>=6
      const problems=[]
      const field=(root,name)=>find(root,'[data-field="'+name+'"]').some(rich)
      for (const [id,rule] of Object.entries(rules)){
        const nodes=find(document,'[data-sia="'+id+'"]')
        if(nodes.length!==1){problems.push(id+'.section');continue}
        const node=nodes[0], state=node.dataset.state
        if(required.includes(id) && state!=='assessed')problems.push(id+'.expected')
        const has=k=>field(node,k)
        if(!['assessed','limited','blocked'].includes(state))problems.push(id+'.state')
        for(const k of ['finding','basis','next'])if(!has(k))problems.push(id+'.'+k)
        if(state!=='assessed'){
           if(!has('gap')) problems.push(id+'.gap')
           if(find(node,'[data-score],[data-money]').length)problems.push(id+'.unsupported')
        }else{
           for (const v of rule.views){
             const charts=find(node,'[data-view="'+v+'"]')
             if(!charts.some(c=>find(c,'svg path,svg rect,td,li,meter,progress,[data-point]').length>=2 && (rich(c)||c.getAttribute('aria-label'))))problems.push(id+'.'+v)
           }
           if(id==='l1'||id==='l2'){
              if(!has('rubric'))problems.push(id+'.rubric')
              const scores=find(node,'[data-score]')
              if(scores.length!==1)problems.push(id+'.score')
              else {
               const s=scores[0], val=s.dataset.score,max=s.dataset.max
               if(!/^[0-9]+([.][0-9]+)?$/.test(val)||!(+val>=0 && +val<=+max)||!s.innerText.includes(val)||
                 !(id==='l2'?max==='100':['10','100'].includes(max)))problems.push(id+'.range')
              }
           }
           const required={toc:['assumptions'],l1:['maturity'],l2:['evidence'],l3:['counterfactual'],d:['identity','policy','execution','citation']}
           for(const k of required[id])if(!has(k))problems.push(id+'.'+k)
           if(id==='l3'&&find(node,'[data-money]').length&&(!has('sensitivity')||!has('attribution')))problems.push('l3.money')
        }
      }
      return problems
    }""",[POLICY['modules'],list(required)])

def inspect(file,required=()):
    from playwright.sync_api import sync_playwright
    need(file.is_file() and file.stat().st_size<8000000,'expected a local standalone HTML report')
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        page=browser.new_page(java_script_enabled=False,offline=True)
        page.route('**/*',lambda route:route.abort())
        page.set_content(file.read_text('utf-8-sig'),timeout=8000)
        problems=set()
        for w in [390,1280]:
            page.set_viewport_size(dict(width=w,height=820))
            problems.update(audit(page,required))
            if page.evaluate('document.documentElement.scrollWidth>innerWidth+1'):problems.add('layout')
        browser.close()
        return sorted(problems)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('report',type=Path)
    p.add_argument('--require',nargs='+',choices=list(POLICY['modules']),default=[])
    args=p.parse_args()
    failures=inspect(args.report,args.require)
    print('BLOCK '+','.join(failures) if failures else 'STRUCTURE PASS. Content review still required.')
    sys.exit(bool(failures))
