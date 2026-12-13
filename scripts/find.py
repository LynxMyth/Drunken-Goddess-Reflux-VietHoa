import sys, glob, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from locdata import parse, lp
pat = re.compile(sys.argv[2])
for f in sorted(glob.glob(lp(sys.argv[1]) + '\\*.uexp')):
    d = parse(open(f,'rb').read())
    for e in d['entries']:
        if pat.search(e['key']) or any(t and pat.search(t) for t in e['texts']):
            print(os.path.basename(f)[21:-5], e['key'], '| ja:', e['texts'][0], '| en:', e['texts'][1], '| tr:', e['texts'][13])
