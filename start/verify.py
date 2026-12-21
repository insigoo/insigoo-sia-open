"""Compare Skill output against the independently supplied original, without logging content."""
from pathlib import Path
import json,sys
def load(path):
    p=Path(path)
    if p.stat().st_size>1000000:raise ValueError()
    return p.read_text(encoding='utf-8-sig')
def verify(text,data):
    if not isinstance(data,dict) or set(data)!={'format','text','quotes'} or data['format']!='sia-intake/1':return False
    if not text.strip() or '\0' in text or len(text.encode('utf-16-le'))>120000 or data['text']!=text:return False
    quotes=data['quotes']
    return isinstance(quotes,dict) and set(quotes)=={'need','people','goal','action','progress','measure'} and all(isinstance(s,str) and (not s or s.strip() and s in text) for s in quotes.values())
if __name__=='__main__':
    try:
        ok=len(sys.argv)==3 and verify(load(sys.argv[1]),json.loads(load(sys.argv[2])))
    except (ValueError,OSError,RecursionError):
        ok=False
    print('Exact source and quotes match. Review meaning manually.' if ok else 'Check source, format and extracts. Usage: python verify.py source.txt intake.json')
    sys.exit(0 if ok else 1)
