import sys
rom = bytearray(open(sys.argv[1], 'rb').read()); p = open(sys.argv[2], 'rb').read()
assert p[:5] == b'PATCH'; i = 5
while p[i:i+3] != b'EOF':
    off = int.from_bytes(p[i:i+3], 'big'); size = int.from_bytes(p[i+3:i+5], 'big'); i += 5
    if size == 0:
        rl = int.from_bytes(p[i:i+2], 'big'); data = p[i+2:i+3] * rl; i += 3
    else: data = p[i:i+size]; i += size
    if off + len(data) > len(rom): rom.extend(b'\0' * (off + len(data) - len(rom)))
    rom[off:off+len(data)] = data
i += 3
if len(p) >= i + 3: rom = rom[:int.from_bytes(p[i:i+3], 'big')]
open(sys.argv[3], 'wb').write(rom)
