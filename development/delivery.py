"""Run three independent checks against real standalone exports from the same complete synthetic exercise."""
import argparse,sys
from report_check import inspect
from check import digest,need
from pathlib import Path
def main():
    parser=argparse.ArgumentParser()
    for product in ('skill','web','community'):
        parser.add_argument('--'+product,type=Path,required=True)
    parser.add_argument('--require',nargs='+',choices=['toc','l1','l2','l3','d'],default=['toc','l1','l2','l3','d'])
    args=parser.parse_args()
    failed=False
    for name in ['skill','web','community']:
        f=getattr(args,name)
        problems=inspect(f,args.require)
        print(name,digest(f),','.join(problems) if problems else 'STRUCTURE PASS')
        failed |= bool(problems)
    if failed:print('BLOCK full assessment release')
    else:print('Structural checks only. Compare scores and require independent acceptance.')
    return int(failed)
if __name__=='__main__':sys.exit(main())
