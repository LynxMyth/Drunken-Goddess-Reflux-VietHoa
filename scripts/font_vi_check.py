# Kiem tra font (.ufont = TTF/OTF) co du ky tu tieng Viet khong, doc bang cmap format 4/12
import sys, struct, glob, os
sys.stdout.reconfigure(encoding='utf-8')
VI = ('aàáảãạăằắẳẵặâầấẩẫậbcdđeèéẻẽẹêềếểễệghiìíỉĩịklmnoòóỏõọôồốổỗộơờớởỡợpqrstuùúủũụưừứửữựvxyỳýỷỹỵ')
VI = set(VI + VI.upper())
def cmap(b):
    n = struct.unpack_from('>H', b, 4)[0]
    tabs = {b[12+16*i:16+16*i]: struct.unpack_from('>II', b, 12+16*i+8) for i in range(n)}
    off, _ = tabs[b'cmap']; cps = set()
    nt = struct.unpack_from('>H', b, off+2)[0]
    for i in range(nt):
        pid, eid, so = struct.unpack_from('>HHI', b, off+4+8*i); s = off+so
        fmt = struct.unpack_from('>H', b, s)[0]
        if fmt == 4:
            segx2 = struct.unpack_from('>H', b, s+6)[0]; seg = segx2//2
            ends = struct.unpack_from(f'>{seg}H', b, s+14)
            starts = struct.unpack_from(f'>{seg}H', b, s+16+segx2)
            for a, z in zip(starts, ends): cps.update(range(a, z+1))
        elif fmt == 12:
            ng = struct.unpack_from('>I', b, s+12)[0]
            for g in range(ng):
                a, z, _ = struct.unpack_from('>III', b, s+16+12*g); cps.update(range(a, z+1))
    return cps
for f in sorted(glob.glob(sys.argv[1] + '/*.ufont')):
    b = open(f, 'rb').read()[4:]
    if len(b) < 12: print(os.path.basename(f), 'rong'); continue
    c = cmap(b)
    miss = sorted(ch for ch in VI if ord(ch) not in c)
    print(f"{os.path.basename(f):28} thieu {len(miss):3}/{len(VI)}  {''.join(miss[:40])}")
