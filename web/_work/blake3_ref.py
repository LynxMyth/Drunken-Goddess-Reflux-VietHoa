# BLAKE3 thuan Python (de doi chieu ma bam cua IoStore)
import struct
IV = [0x6A09E667,0xBB67AE85,0x3C6EF372,0xA54FF53A,0x510E527F,0x9B05688C,0x1F83D9AB,0x5BE0CD19]
PERM = [2,6,3,10,7,0,4,13,1,11,12,5,9,14,15,8]
CHUNK_START, CHUNK_END, PARENT, ROOT = 1, 2, 4, 8
M32 = 0xffffffff
def rotr(x, n): return ((x >> n) | (x << (32 - n))) & M32
def g(s, a, b, c, d, x, y):
    s[a] = (s[a] + s[b] + x) & M32; s[d] = rotr(s[d] ^ s[a], 16)
    s[c] = (s[c] + s[d]) & M32; s[b] = rotr(s[b] ^ s[c], 12)
    s[a] = (s[a] + s[b] + y) & M32; s[d] = rotr(s[d] ^ s[a], 8)
    s[c] = (s[c] + s[d]) & M32; s[b] = rotr(s[b] ^ s[c], 7)
def compress(cv, block, counter, blen, flags):
    m = list(struct.unpack('<16I', block))
    s = list(cv) + IV[:4] + [counter & M32, (counter >> 32) & M32, blen, flags]
    for r in range(7):
        g(s,0,4,8,12,m[0],m[1]); g(s,1,5,9,13,m[2],m[3]); g(s,2,6,10,14,m[4],m[5]); g(s,3,7,11,15,m[6],m[7])
        g(s,0,5,10,15,m[8],m[9]); g(s,1,6,11,12,m[10],m[11]); g(s,2,7,8,13,m[12],m[13]); g(s,3,4,9,14,m[14],m[15])
        if r < 6: m = [m[p] for p in PERM]
    return [s[i] ^ s[i+8] for i in range(8)] + [s[i+8] ^ cv[i] for i in range(8)]
def chunk_cv(data, counter, root):
    cv = IV; blocks = [data[i:i+64] for i in range(0, max(len(data),1), 64)] or [b'']
    for i, b in enumerate(blocks):
        flags = (CHUNK_START if i == 0 else 0) | (CHUNK_END if i == len(blocks)-1 else 0)
        if root and i == len(blocks)-1: flags |= ROOT
        cv = compress(cv, b.ljust(64, b'\0'), counter, len(b), flags)[:8]
    return cv
def blake3(data):
    chunks = [data[i:i+1024] for i in range(0, len(data), 1024)] or [b'']
    if len(chunks) == 1: return struct.pack('<8I', *chunk_cv(chunks[0], 0, True))
    stack = []
    for idx, c in enumerate(chunks[:-1]):
        cv = chunk_cv(c, idx, False); total = idx + 1
        while total & 1 == 0:
            cv = compress(IV, struct.pack('<16I', *(stack.pop() + cv)), 0, 64, PARENT)[:8]; total >>= 1
        stack.append(cv)
    cv = chunk_cv(chunks[-1], len(chunks)-1, False)
    while stack:
        left = stack.pop()
        flags = PARENT | (ROOT if not stack else 0)
        cv = compress(IV, struct.pack('<16I', *(left + cv)), 0, 64, flags)[:8]
    return struct.pack('<8I', *cv)
if __name__ == '__main__':
    import sys
    assert blake3(b'').hex() == 'af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262'
    d = open(sys.argv[1], 'rb').read(); print(blake3(d).hex())
