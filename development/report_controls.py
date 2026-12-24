"""Run independent positive and negative controls for the report contract."""
from report_check import POLICY, audit
from check import need
from playwright.sync_api import sync_playwright
def fixture():
    parts=[]
    for key,module in POLICY['modules'].items():
        fields=['finding','basis','next','assumptions','rubric','maturity','evidence','counterfactual','identity','policy','execution','citation']
        body=''.join(f'<p data-field="{f}">Synthetic {f}</p>' for f in fields)
        if key in ['l1','l2']:
            body+=f'<p data-score="6" data-max="{10 if key=="l1" else 100}">6</p>'
        for chart in module['views']:
            body+=f'<ol data-view="{chart}"><li>Start</li><li>End</li></ol>'
        parts.append(f'<section data-sia="{key}" data-state="assessed">{body}</section>')
    return ''.join(parts)
if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        p=browser.new_page(java_script_enabled=False,offline=True)
        s=fixture()
        p.set_content(s)
        need(not audit(p,POLICY['modules']),'positive control')
        for old,new,code in [('data-sia="d"','hidden','d.section'),('data-score="6"','data-score="99"','l1.range'),('data-view="outcomes"','','l2.outcomes'),('data-field="counterfactual"','','l3.counterfactual'),('data-state="assessed"','data-state="limited"','toc.expected')]:
            p.set_content(s.replace(old,new,1) if old!='data-field="counterfactual"' else s.replace(old,new))
            need(code in audit(p,POLICY['modules']),code)
            print('BLOCK',code)
        browser.close()
