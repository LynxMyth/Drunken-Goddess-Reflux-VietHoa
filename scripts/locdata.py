"""Doc/ghi file DA_LocalizeTextData_* (dang legacy .uasset/.uexp do retoc xuat ra).

Cau truc uexp (thuoc tinh unversioned cua UE):
  u16 header (01 05) -> 2 thuoc tinh: Cultures (TArray<FString>), Entries (TArray<struct>)
  i32 so culture, FString * n
  i32 so dong; moi dong: u16 header (00 05), FString Key, i32 n, FString * n (theo thu tu culture)
  phan con lai (tail) giu nguyen
"""
import struct, os, sys
sys.stdout.reconfigure(encoding="utf-8")

def lp(p):
    p = os.path.abspath(p)
    return p if p.startswith('\\\\?\\') or os.name != 'nt' else '\\\\?\\' + p

class R:
    def __init__(s, b): s.b, s.o = b, 0
    def u16(s): v = struct.unpack_from('<H', s.b, s.o)[0]; s.o += 2; return v
    def i32(s): v = struct.unpack_from('<i', s.b, s.o)[0]; s.o += 4; return v
    def fstr(s):
        n = s.i32()
        if n == 0: return None          # FString rong (khong co null)
        if n > 0:
            v = s.b[s.o:s.o+n-1].decode('latin-1'); s.o += n; return v
        n = -n; v = s.b[s.o:s.o+2*(n-1)].decode('utf-16le'); s.o += 2*n; return v

def w_fstr(v):
    if v is None: return struct.pack('<i', 0)
    try:
        b = v.encode('ascii'); return struct.pack('<i', len(b)+1) + b + b'\0'
    except UnicodeEncodeError:
        b = v.encode('utf-16le'); return struct.pack('<i', -(len(b)//2+1)) + b + b'\0\0'

def parse(uexp_bytes):
    r = R(uexp_bytes)
    h0 = r.u16()
    cultures = [r.fstr() for _ in range(r.i32())]
    entries = []
    for _ in range(r.i32()):
        h = r.u16(); key = r.fstr()
        texts = [r.fstr() for _ in range(r.i32())]
        entries.append({'h': h, 'key': key, 'texts': texts})
    return {'h0': h0, 'cultures': cultures, 'entries': entries, 'tail': uexp_bytes[r.o:]}

def build(d):
    out = [struct.pack('<H', d['h0']), struct.pack('<i', len(d['cultures']))]
    out += [w_fstr(c) for c in d['cultures']]
    out.append(struct.pack('<i', len(d['entries'])))
    for e in d['entries']:
        out += [struct.pack('<H', e['h']), w_fstr(e['key']), struct.pack('<i', len(e['texts']))]
        out += [w_fstr(t) for t in e['texts']]
    return b''.join(out) + d['tail']
