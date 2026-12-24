"""Verify explicit package inventory, checksums and candidate identity before extraction."""
import hashlib, re, zipfile, stat
from pathlib import Path,PurePosixPath
from check import need, digest, POLICY
def verify(file,expected,kind):
    need(kind in ('skill','community'),'product')
    need(expected==digest(file),'unexpected artifact digest')
    skill=kind=='skill'
    manifest='MANIFEST.sha256'+('.txt' if skill else '')
    with zipfile.ZipFile(file) as z:
        names=z.namelist()
        need(len(names)==len(set(n.casefold() for n in names)) and len(names)<500,'duplicates or size')
        need(sum(i.file_size for i in z.infolist())<64000000,'size')
        for i in z.infolist():
            p=PurePosixPath(i.filename)
            need(str(p)==i.filename and not p.is_absolute() and '..' not in p.parts and not stat.S_ISLNK(i.external_attr>>16),'unsafe name')
            need(not re.search(r'(?i)[:\\]|(^|/)(\.git/|\.env$|private/)|\.(pem|key|log|docx|xlsx|pdf|zip|csv)$',i.filename),'private file type')
        need(manifest in names and ('LICENSE.txt' if skill else 'LICENSE') in names,'license/manifest')
        lines=[l.split('  ',1) for l in z.read(manifest).decode('utf-8-sig').splitlines()]
        need(len(lines)==len(names)-1 and {n for h,n in lines}==set(names)-{manifest},'inventory mismatch')
        for h,n in lines:
            data=z.read(n)
            need(hashlib.sha256(data).hexdigest()==h,'digest mismatch')
            need(not re.search(rb'(?i)sk-[a-z0-9_-]{24,}|gh[pousr]_[a-z0-9]{28,}|BEGIN [A-Z ]*PRIVATE KEY|[a-z]:[\\/]users[\\/]',data),'private pattern')
        required={n for r in POLICY['modules'].values() for n in r['assets'] if not (skill and n.startswith('l1/'))}
        if not skill:required.update(POLICY['community'])
        need(required.union({'SKILL.md'})<=set(names),'missing assets: '+','.join(sorted(required-set(names))))
        return len(names)
if __name__=='__main__':
    import sys
    print('Package OK',verify(Path(sys.argv[1]),sys.argv[2],sys.argv[3]))
