import argparse
from pathlib import Path
import src.phase25.core_reference as core
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','nrsc','integrate','review']);p.add_argument('--root',type=Path,default=core.ROOT);a=p.parse_args();core.ROOT=a.root
 {'prepare':core.prepare,'nrsc':core.nrsc,'integrate':core.integrate,'review':core.review_package}[a.action]()
