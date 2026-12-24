"""Non-task PRs can propose governance or documentation only; require reviewer protection on the host."""
from check import BASE, inventory, need
import sys
from pathlib import Path
a=inventory(BASE)
b=inventory(Path(sys.argv[1]).resolve())
allowed={'README.md','CONTRIBUTING.md','README.en.md','CHANGELOG.md','AGENTS.md','TESTING.md','CODE_OF_CONDUCT.md'}
for n in a.keys()|b.keys():
    if a.get(n)!=b.get(n):
        need(n in allowed or n.startswith(('development/','.github/')),'product changes require an approved AI task or independent maintainer process')
print('Governance/documentation changes only. Independent maintainer review required.')
