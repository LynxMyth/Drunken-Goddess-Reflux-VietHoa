import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from locdata import parse, lp
d = parse(open(lp(sys.argv[1]), 'rb').read())
for e in d['entries'][int(sys.argv[2]):int(sys.argv[3])]:
    print(repr(e['key']), '\n  ja:', repr(e['texts'][0]), '\n  en:', repr(e['texts'][1]))
