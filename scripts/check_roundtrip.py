import sys, glob, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from locdata import parse, build, lp
tot = 0
for f in sorted(glob.glob(lp(sys.argv[1]) + '\\*.uexp')):
    b = open(f, 'rb').read(); d = parse(b); ok = build(d) == b
    hs = {e['h'] for e in d['entries']}; ns = {len(e['texts']) for e in d['entries']}
    tot += len(d['entries'])
    print(f"{os.path.basename(f):42} rows={len(d['entries']):4} roundtrip={ok} h0={d['h0']:#06x} rowh={[hex(x) for x in hs]} ntexts={ns} tail={d['tail'][:16].hex()} ({len(d['tail'])}B)")
print('total rows', tot); print('cultures', d['cultures'])
