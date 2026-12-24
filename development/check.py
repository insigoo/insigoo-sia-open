"""Run from a trusted checkout. Python 3.10+ and Node 18+. No network required."""
from pathlib import Path
import argparse, hashlib, json, os, re, subprocess, sys, tempfile
BASE=Path(__file__).resolve().parents[1]
def need(ok,msg):
    if not ok: raise ValueError(msg)
def read(path):
    return json.loads(path.read_text('utf-8-sig'))
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
POLICY=read(BASE/'development/baseline.json')
def inventory(root):
    result={}
    for folder,dirs,files in os.walk(root,onerror=lambda e: (_ for _ in ()).throw(e)):
        if Path(folder)==root and '.git' in dirs: dirs.remove('.git')
        for n in dirs+files:
            p=Path(folder)/n
            need(not p.is_symlink() and not (getattr(p.lstat(),'st_file_attributes',0)&1024),'link rejected')
        for n in files:
            p=Path(folder)/n
            if p==root/'.git':continue
            need(p.is_file(),'non regular file')
            result[p.relative_to(root).as_posix()]=digest(p)
    return result
def fingerprint(index):
    return hashlib.sha256(json.dumps({n:h for n,h in index.items() if not n.startswith("development/tasks/")},sort_keys=True).encode()).hexdigest()
def scope(base,work,ticket):
    need(base!=work and not base.is_relative_to(work) and not work.is_relative_to(base),'separate baseline required')
    left,right=inventory(base),inventory(work)
    need(ticket.get('base')==fingerprint(left),'wrong baseline')
    need(ticket.get('goal','').strip() and ticket.get('products') and set(ticket['products'])<=set(['skill','community','web']),'missing task or products')
    allow=ticket.get('paths')
    need(type(allow)==list and allow and all(type(n)==str and not re.search(r'[*?\[\]\\]|(^|/)\.\.(/|$)',n) for n in allow),'exact paths required')
    delta={n for n in left.keys()|right.keys() if left.get(n)!=right.get(n)}
    need(not left.keys()-right.keys(),'deletion requires independent review')
    for n in delta:
        need(not re.search(r'(?i)^(development/|\.github/|references/|templates/|AGENTS\.md|METHOD\.md|TESTING\.md|LICENSE|l1/(core|example)|scripts/recompute|workbook/(core|blank)|server/calc)|check|test|\.env|\.(zip|pem|key|log|docx|xlsx|pdf|csv)$',n),'protected asset or private file')
        need(n in allow,'outside task scope')
        data=(work/n).read_bytes()
        need(b'\0' not in data and not re.search(rb'(?i)(?:sk-[a-z0-9_-]{20,}|gh[pousr]_[a-z0-9]{20,}|BEGIN [A-Z ]*PRIVATE KEY|[a-z]:[\\/]users[\\/])',data),'binary or sensitive pattern')
    return len(delta)
def assets(root):
    p=POLICY
    need(set(p['modules'])=={'toc','l1','l2','l3','d'},'module baseline')
    for n in p['community']+[n for v in p['modules'].values() for n in v['assets']]:
        f=root/n
        need(f.is_file() and f.stat().st_size>0 and not f.is_symlink(),'missing '+n)
    l2=read(root/'references/l2-scoring-machine-readable.json')['scoring_framework']
    need([l2['D'+str(i)]['weight'] for i in range(1,5)]==p['l2_weights']==[25,30,25,20],'L2 weights')
    d=read(root/'references/d-line-scoring-machine-readable.json')
    need(d['model_type']=='risk_graded_checklist' and {'D0','D1','D2'}<=d['scoring_framework'].keys(),'D risk framework')
    template=(root/'templates/sia-report.html').read_text('utf-8-sig')
    need(all(s in template for s in ['信息充分度','逻辑完整性','关键假设','受益方','成熟度','复诊']),'L1 template')
def cli(cmd,cwd):
    r=subprocess.run(cmd,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=25,env={**os.environ,'PYTHONUTF8':'1'})
    need(r.returncode==0,'runtime check failed')
    return json.loads(r.stdout)
def behavior(root):
    root=root.resolve()
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'synthetic.json'
        a=read(BASE/'l1/example.json')
        for unknown in [False,True]:
            if unknown:a['rows'][0]['score']=None
            f.write_text(json.dumps(a),'utf8')
            s=cli(['node',str(root/'l1/check.js'),str(f)],tmp)
            need(s['rules']==POLICY['method']+'-default' and s['publishable'] is False,'L1 version')
            need((s['low'],s['high'],s['pending'],s['tier'])==((5,6,[1],None) if unknown else (6,6,[],2)),'L1 missing or score')
        b=read(BASE/'workbook/blank.json')
        b['profile'].update(project='虚构练习',period='一期')
        m=b['metrics'][0]
        m.update(name='独立完成',scope='全组',unit='%',base='报名',target='80',actual='15',denom='20',coverage='完整',source='虚构考核')
        b['history']=[json.loads(json.dumps(b))]
        for cov,val,src,expected in [('完整','16','虚构更正','达到'),('完整','15','虚构考核','未达'),('冲突','16','记录冲突','冲突'),('完整','','','缺证'),('待核','16','待核','缺证')]:
            m.update(actual=val,coverage=cov,source=src)
            f.write_text(json.dumps(b),'utf8')
            result=cli([sys.executable,'-I','-B','-X','utf8',str(root/'scripts/recompute.py'),str(f)],tmp)
            need(result=={'status':[expected],'prior':[['未达']]},'outcome or history')
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--candidate',type=Path)
    parser.add_argument('--ticket',type=Path)
    parser.add_argument('--verify-tree',type=Path)
    parser.add_argument('--fingerprint',action='store_true')
    parser.add_argument('--preflight',action='store_true')
    arg=parser.parse_args()
    if arg.fingerprint:print(fingerprint(inventory(BASE)));return
    root=arg.verify_tree.resolve() if arg.verify_tree else BASE
    if arg.candidate:
        root=arg.candidate.resolve()
        need(arg.ticket and not arg.ticket.resolve().is_relative_to(root),'independent ticket required')
        ticket=read(arg.ticket)
        count=scope(BASE,root,ticket)
        before=fingerprint(inventory(root))
        if arg.preflight:
            need(count==0,'dirty start')
            print('PREFLIGHT OK');return
        need(count>0,'empty change')
    else:need(not arg.ticket and not arg.preflight,'candidate required')
    assets(root)
    behavior(root)
    if arg.candidate:
        scope(BASE,root,ticket)
        need(before==fingerprint(inventory(root)),'tree mutated during evaluation')
    print('PASS baseline assets + L1 + outcome history. Not release approval.')
if __name__=='__main__':main()

