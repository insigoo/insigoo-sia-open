"""Trusted base only. Read event metadata, never run contributor text or code."""
import json,os,re,sys
from pathlib import Path
from urllib.request import Request,urlopen

def need(ok):
    if not ok:raise ValueError('请按贡献指南补齐本仓库 Issue、任务单关联和审核字段。')

def sections(body,labels,pledge):
    clean=re.sub(r'<!--.*?-->','',body or '',flags=re.S).replace('\r','')
    for label in labels:
        hits=re.findall(r'^### '+re.escape(label)+r'[ \t]*\n(.*?)(?=^#{1,6} |\Z)',clean,re.M|re.S)
        need(len(hits)==1 and hits[0].strip().split('\n')[0].strip().lower() not in ('','n/a','_no response_','待填','todo','无'))
    need(re.search(r'^- \[[xX]\] '+re.escape(pledge)+r'[ \t]*$',clean,re.M))

def issue(data,number):
    need('pull_request' not in data and data.get('number')==number and number>0)
    sections(data.get('body'),['产品和模块','现状与复现','预期行为','验收办法'],'仅使用独立虚构示例或不含案例，未附真实资料及衍生内容或凭证')

def pr(data,lookup,tasks):
    body=data.get('body') or ''
    ids=re.findall(r'^关联任务 #([1-9][0-9]*)[ \t]*\r?$',body,re.M)
    need(len(ids)==1)
    n=int(ids[0])
    sections(body,['变更范围','验证结果','风险和回退'],'已按开发框架核对范围和公开材料')
    branch=data['head']['ref']
    if branch.startswith('ai/'):
        key=branch[3:]
        need(re.fullmatch('[a-zA-Z0-9_-]+',key))
        ticket=json.loads((tasks/(key+'.json')).read_text('utf-8-sig'))
        need(type(ticket.get('issue')) is int and ticket['issue']==n)
    issue(lookup(n),n)

def main():
    event=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text('utf8'))
    if 'pull_request' in event:
        def lookup(n):
            url=os.environ['GITHUB_API_URL']+'/repos/'+os.environ['GITHUB_REPOSITORY']+'/issues/'+str(n)
            with urlopen(Request(url,headers={'Authorization':'Bearer '+os.environ['GH_TOKEN']}),timeout=15) as response:
                return json.load(response)
        pr(event['pull_request'],lookup,Path(__file__).parent/'tasks')
    else:issue(event['issue'],event['issue']['number'])

if __name__=='__main__':
    try:main()
    except Exception:sys.exit('贡献检查未通过。请核对表单、任务单、关联编号或仓库读取权限。')
    print('Contribution metadata OK. Independent review required.')
