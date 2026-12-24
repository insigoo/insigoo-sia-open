"""Negative controls use only invented inputs and temporary files."""
from check import BASE,assets,scope,fingerprint,inventory,need
import tempfile,shutil,json
from pathlib import Path
def reject(label,fn):
    try:fn()
    except ValueError: print('BLOCK',label);return
    raise RuntimeError('escaped: '+label)

def run():
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)/'trusted'
        base.mkdir()
        (base/'development').mkdir()
        (base/'development/check.py').write_text('baseline')
        (base/'example.md').write_text('first')
        root=Path(tmp)/'candidate'
        shutil.copytree(base,root)
        ticket=dict(base=fingerprint(inventory(base)),goal='Synthetic test',products=['community'],paths=['example.md'])
        test=lambda:scope(base,root,ticket)
        need(test()==0,'preflight')
        f=root/'example.md'
        f.write_text('next')
        need(test()==1,'allowed change')
        f.unlink()
        reject('deletion',test)
        f.write_text('sk-'+'x'*26)
        reject('credential pattern',test)
        f.write_text('next')
        extra=root/'other.md'
        extra.write_text('escape')
        reject('out of scope',test)
        extra.unlink()
        (root/'development/check.py').write_text('weaken')
        ticket['paths'].append('development/check.py')
        reject('test rewrite',test)
        shutil.copytree(BASE,Path(tmp)/'assets',ignore=shutil.ignore_patterns('.git','__pycache__'))
        copy=Path(tmp)/'assets'
        assets(copy)
        weights=copy/'references/l2-scoring-machine-readable.json'
        data=json.loads(weights.read_bytes())
        data['scoring_framework']['D1']['weight']=26
        weights.write_text(json.dumps(data))
        reject('weight drift',lambda:assets(copy))
        shutil.copyfile(BASE/'references/l2-scoring-machine-readable.json',weights)
        (copy/'templates/sia-report.html').unlink()
        reject('missing template',lambda:assets(copy))
if __name__=='__main__':run()
