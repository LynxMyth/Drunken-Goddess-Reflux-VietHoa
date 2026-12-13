# Tim font TrueType/OpenType khong nen trong file .pak (dua vao bang so 'head'/'cmap' cua sfnt)
import sys, struct, mmap
f = open(sys.argv[1], 'rb'); m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
found = []
for sig in (b'\x00\x01\x00\x00', b'OTTO'):
    i = 0
    while True:
        i = m.find(sig, i)
        if i < 0: break
        n = struct.unpack_from('>H', m, i+4)[0]
        if 4 <= n <= 40:
            tags = [m[i+12+16*k:i+16+16*k] for k in range(n)]
            if all(len(t)==4 and all(32 <= c < 127 for c in t) for t in tags) and b'cmap' in tags and b'head' in tags:
                end = max(struct.unpack_from('>II', m, i+12+16*k+8)[0] + struct.unpack_from('>II', m, i+12+16*k+8)[1] for k in range(n))
                found.append((i, end, n))
        i += 1
print(len(found), 'fonts'); [print(x) for x in found]
