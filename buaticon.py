import struct, zlib
def png(path, n, bg=(31,58,77), fg=(227,166,47)):
    rows = bytearray()
    cx = cy = n / 2
    r = n * 0.32
    for y in range(n):
        rows.append(0)
        for x in range(n):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            c = fg if d < r else bg
            rows += bytes(c)
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    sig = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", n, n, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(rows), 9)
    with open(path, "wb") as f:
        f.write(sig + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b""))
png("icon-192.png", 192)
png("icon-512.png", 512)
