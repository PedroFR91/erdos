"""Read tables.bin (written by gen_tables.py)."""
import struct
import numpy as np

def load(fn='tables.bin'):
    with open(fn, 'rb') as f:
        G, NR, NMOD, NBIT = struct.unpack('<QQII', f.read(24))
        R = np.frombuffer(f.read(8 * NR), dtype='<u8').astype(np.int64)
        mods, allow = [], []
        for _ in range(NMOD):
            (m,) = struct.unpack('<I', f.read(4))
            mods.append(m)
            allow.append(np.frombuffer(f.read(m), dtype=np.uint8).astype(bool))
    return G, R, mods, allow, NBIT
