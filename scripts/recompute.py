"""Validate SIA review notes and recompute minimum targets. No network or file writes."""
import json,re,sys
from decimal import Decimal
from pathlib import Path
P='project period need team action output short long assumption progress origin'
G='entity policy execution event frequency response citation'
M='name scope target unit base plan actual denom coverage source leads action'
def check(value):
    if not value:raise ValueError()
def keys(o,names):
    check(type(o)==dict and set(o)==set(names.split()))
def string(v):
    return type(v)==str and v==v.strip() and len(v.encode('utf-16-le'))<=10000
def fields(o,names):
    keys(o,names);check(all(map(string,o.values())))
def number(s):
    if not s:return None
    check(re.fullmatch(r'(0|[1-9][0-9]{0,8})(\.[0-9]{1,4})?',s))
    return Decimal(s)
def assess(m):
    fields(m,M)
    t,a,d=[number(m[k]) for k in ('target','actual','denom')]
    ratio=m['unit']=='%'
    check(m['coverage'] in ('待核','完整','冲突','缺证'))
    if ratio:
        check(t is None or t<=100)
        check(all(n is None or n==int(n) for n in (a,d)))
        check(a is None or d is None or a<=d)
    else:check(d is None)
    if m['coverage']=='冲突':return '冲突'
    if t is None or not all(m[k] for k in ('name','scope','unit','base')):return '待补设计'
    if m['coverage']!='完整' or not m['source'] or a is None or ratio and not d:return '缺证'
    return '达到' if (100*a>=t*d if ratio else a>=t) else '未达'
def validate(b,prior=False):
    keys(b,'format method profile governance design metrics history')
    check(b['format']=='sia-review/1' and b['method']=='3.5.0')
    fields(b['profile'],P);fields(b['governance'],G)
    check(b['profile']['project'] and b['profile']['period'])
    check(type(b['design'])==list and len(b['design'])==10 and all(map(string,b['design'])))
    check(type(b['metrics'])==list and 1<=len(b['metrics'])<=30)
    check(type(b['history'])==list and len(b['history'])<=(0 if prior else 10))
    for h in b['history']:
        validate(h,True)
        check(all(h['profile'][k]==b['profile'][k] for k in ('project','period')))
    return [assess(m) for m in b['metrics']]
def unique(pairs):
    check(len(dict(pairs))==len(pairs));return dict(pairs)
if __name__=='__main__':
    try:
        p=Path(sys.argv[1]);check(p.stat().st_size<=5000000)
        data=json.loads(p.read_bytes(),object_pairs_hook=unique)
        result=validate(data)
        print(json.dumps({'status':result,'prior': [validate(h,True) for h in data['history']]},ensure_ascii=False))
    except (ValueError,TypeError,KeyError,OSError,RecursionError,IndexError):
        sys.exit('Invalid or incomplete sia-review/1 file. No results issued.')
