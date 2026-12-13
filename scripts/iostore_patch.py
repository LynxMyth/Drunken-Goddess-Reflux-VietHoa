"""Vá container IoStore (khong nen) cua mod: thay du lieu export cua tung goi Zen, viet lai utoc/ucas.
Day la ban mau (reference) cho bo dong goi chay tren web (web/builder.js) - hai ben phai cho ra file y het.

Dinh dang (UE5, toc version 8, khong nen, khong ma hoa):
  utoc = header(144) + chunk ids(12*N) + offset/length(10*N, 5+5 byte big-endian)
       + compression blocks(12*M: offset 5B LE, csize 3B, usize 3B, method 1B)
       + directory index + chunk meta(24*N: 20 byte dau BLAKE3 + 4 byte 0)
  Moi chunk bat dau o moc 64 KiB trong khong gian logic; ucas xep cac block lien nhau.
  Goi Zen: header (HeaderSize) + du lieu export; CookedSerialSize o ExportMapOffset+8 = len(export) - 4.
"""
import struct, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', '_work'))
from blake3_ref import blake3

BLOCK = 65536


class Container:
    def __init__(self, utoc, ucas):
        t = utoc
        self.header = bytearray(t[:144])
        hs, n, nb, bes, cmnc, cmnl, bsz, dsz, pc = struct.unpack_from('<9I', t, 20)
        assert hs == 144 and bes == 12 and cmnc == 0 and bsz == BLOCK and t[80] & 2 == 0, 'container khong ho tro'
        seeds, _, nohash = struct.unpack_from('<IQI', t, 84)
        assert seeds == 0 and nohash == 0
        o = 144
        self.ids = [t[o + 12 * i:o + 12 * i + 12] for i in range(n)]; o += 12 * n
        offlen = [(int.from_bytes(t[o + 10 * i:o + 10 * i + 5], 'big'), int.from_bytes(t[o + 10 * i + 5:o + 10 * i + 10], 'big')) for i in range(n)]
        o += 10 * n
        blocks = [(int.from_bytes(t[o + 12 * i:o + 12 * i + 5], 'little'), int.from_bytes(t[o + 12 * i + 5:o + 12 * i + 8], 'little'))
                  for i in range(nb)]
        o += 12 * nb
        self.dirindex = t[o:o + dsz]; o += dsz
        self.metas = [t[o + 24 * i:o + 24 * i + 24] for i in range(n)]
        self.chunks = []
        for off, ln in offlen:
            data, b = b'', off // BLOCK
            while len(data) < ln:
                po, cs = blocks[b]; data += ucas[po:po + cs]; b += 1
            self.chunks.append(data[:ln])

    def write(self):
        offlen, blocks, ucas, metas = [], [], bytearray(), []
        logical = 0
        for data in self.chunks:
            offlen.append(logical.to_bytes(5, 'big') + len(data).to_bytes(5, 'big'))
            for i in range(0, max(len(data), 1), BLOCK):
                part = data[i:i + BLOCK]
                blocks.append(len(ucas).to_bytes(5, 'little') + len(part).to_bytes(3, 'little') + len(part).to_bytes(3, 'little') + b'\0')
                ucas += part
            logical += -(-max(len(data), 1) // BLOCK) * BLOCK
            metas.append(blake3(data)[:20] + b'\0' * 4)
        h = bytearray(self.header); struct.pack_into('<I', h, 28, len(blocks))
        utoc = bytes(h) + b''.join(self.ids) + b''.join(offlen) + b''.join(blocks) + self.dirindex + b''.join(metas)
        return utoc, bytes(ucas)


def zen_split(chunk):
    """-> (header, export_bytes, vi tri CookedSerialSize)"""
    hsize = struct.unpack_from('<I', chunk, 4)[0]
    export_map = struct.unpack_from('<i', chunk, 32)[0]
    return chunk[:hsize], chunk[hsize:], export_map + 8


def zen_join(header, export, size_pos):
    h = bytearray(header); struct.pack_into('<Q', h, size_pos, len(export) - 4)
    return bytes(h) + export


if __name__ == '__main__':
    # tu kiem: doc roi viet lai khong doi gi phai ra y het
    base = sys.argv[1]
    t, u = open(base + '.utoc', 'rb').read(), open(base + '.ucas', 'rb').read()
    c = Container(t, u)
    for i, ch in enumerate(c.chunks):
        if c.ids[i][11] == 1:
            h, e, p = zen_split(ch); assert zen_join(h, e, p) == ch
    t2, u2 = c.write()
    print('utoc giong:', t2 == t, '| ucas giong:', u2 == u)
