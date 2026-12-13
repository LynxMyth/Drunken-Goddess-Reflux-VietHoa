"""Doc file .pak (v11/v12, khong ma hoa) cua UE5 va giai nen file bang Oodle.
python pakread.py <pak> list [regex]
python pakread.py <pak> extract <regex> <outdir>
"""
import sys, struct, re, os, ctypes
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
OODLE = os.path.join(HERE, '..', 'tools', 'retoc', 'oo2core_9_win64.dll')

class R:
    def __init__(s, b, o=0): s.b, s.o = b, o
    def take(s, n): v = s.b[s.o:s.o+n]; s.o += n; return v
    def u8(s): return s.take(1)[0]
    def u32(s): return struct.unpack('<I', s.take(4))[0]
    def i32(s): return struct.unpack('<i', s.take(4))[0]
    def u64(s): return struct.unpack('<Q', s.take(8))[0]
    def i64(s): return struct.unpack('<q', s.take(8))[0]
    def fstr(s):
        n = s.i32()
        if n == 0: return ''
        if n > 0: return s.take(n).rstrip(b'\0').decode('latin-1')
        return s.take(-2*n)[:-2].decode('utf-16le')

def open_pak(path):
    f = open(path, 'rb'); f.seek(0, 2); size = f.tell()
    f.seek(size - 1024); tail = f.read()
    i = tail.rfind(struct.pack('<I', 0x5A6F12E1))
    ver, idx_off, idx_size = struct.unpack_from('<IQQ', tail, i+4)
    comp = [tail[i+44+32*k:i+76+32*k].split(b'\0')[0].decode() for k in range(5)]
    f.seek(idx_off); r = R(f.read(idx_size))
    mount = r.fstr(); num = r.i32(); r.u64()
    if r.u32(): r.i64(); r.i64(); r.take(20)
    has_full = r.u32(); fd_off = r.i64(); fd_size = r.i64(); r.take(20)
    enc = r.take(r.i32())
    f.seek(fd_off); d = R(f.read(fd_size))
    files = {}
    for _ in range(d.i32()):
        dname = d.fstr()
        for _ in range(d.i32()):
            fname = d.fstr(); off = d.i32()
            files[(mount + dname + fname).replace('../../../', '')] = off
    return f, enc, comp, files

def decode_entry(enc, off):
    r = R(enc, off); flags = r.u32()
    blk_size = (flags & 0x3f) << 11
    blk_count = (flags >> 6) & 0xffff
    encrypted = (flags >> 22) & 1
    method = (flags >> 23) & 0x3f
    offset = r.u32() if flags & (1 << 31) else r.i64()
    usize = r.u32() if flags & (1 << 30) else r.i64()
    csize = (r.u32() if flags & (1 << 29) else r.i64()) if method else usize
    blocks = []
    if blk_count and not (blk_count == 1 and not encrypted):
        blocks = [r.u32() for _ in range(blk_count)]
    elif blk_count == 1:
        blocks = [csize]
    if blk_size == (0x3f << 11):  # kich thuoc khoi dac biet
        blk_size = r.u32()
    return dict(offset=offset, usize=usize, csize=csize, method=method, blocks=blocks, blk_size=blk_size, encrypted=encrypted)

def read_file(f, comp, e):
    assert not e['encrypted']
    # header FPakEntry lap lai o dau du lieu
    hdr = 8 + 8 + 8 + 4 + 20 + (4 + 16 * len(e['blocks']) if e['method'] else 0) + 1 + 4
    if not e['method']:
        f.seek(e['offset'] + hdr); return f.read(e['usize'])
    name = comp[e['method'] - 1]
    assert name.lower() == 'oodle', name
    lib = ctypes.WinDLL(os.path.abspath(OODLE))
    fn = lib.OodleLZ_Decompress
    fn.restype = ctypes.c_longlong
    out = bytearray(); pos = e['offset'] + hdr
    for bsz in e['blocks']:
        f.seek(pos); src = f.read(bsz); pos += bsz
        want = min(e['blk_size'], e['usize'] - len(out))
        dst = ctypes.create_string_buffer(want)
        n = fn(src, ctypes.c_longlong(bsz), dst, ctypes.c_longlong(want), 1, 0, 0, None, 0, None, None, None, 0, 3)
        assert n == want, (n, want)
        out += dst.raw[:n]
    return bytes(out)

if __name__ == '__main__':
    pak, cmd = sys.argv[1], sys.argv[2]
    f, enc, comp, files = open_pak(pak)
    pat = re.compile(sys.argv[3] if len(sys.argv) > 3 else '.')
    for path, off in sorted(files.items()):
        if not pat.search(path): continue
        e = decode_entry(enc, off)
        if cmd == 'list':
            print(f"{e['usize']:>10} {path}")
        elif cmd == 'extract':
            out = os.path.join(sys.argv[4], os.path.basename(path))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            open(out, 'wb').write(read_file(f, comp, e)); print('->', path, e['usize'])
