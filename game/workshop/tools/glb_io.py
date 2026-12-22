"""Read and write binary glTF (GLB 2.0): the JSON chunk and the one binary chunk.

Shared by the GLB tools (merge_pitch_meshes.py, author_foot_sources.py).
"""
import json
import struct
from pathlib import Path


def read(path):
    raw = Path(path).read_bytes()
    if len(raw) < 28 or struct.unpack_from('<III', raw) != (0x46546C67, 2, len(raw)):
        raise ValueError('Expected a complete GLB 2.0 file')
    chunks = {}; offset = 12
    while offset < len(raw):
        size, kind = struct.unpack_from('<II', raw, offset); offset += 8
        if offset + size > len(raw) or kind in chunks:
            raise ValueError('Invalid or duplicate GLB chunk')
        chunks[kind] = raw[offset:offset + size]; offset += size
    return json.loads(chunks[0x4E4F534A]), chunks.get(0x004E4942, b'')


def encode(data, binary):
    encoded = json.dumps(data, separators=(',', ':'), ensure_ascii=False).encode()
    encoded += b' ' * (-len(encoded) % 4)
    binary += b'\0' * (-len(binary) % 4)
    return (struct.pack('<III', 0x46546C67, 2, 28 + len(encoded) + len(binary)) +
            struct.pack('<II', len(encoded), 0x4E4F534A) + encoded +
            struct.pack('<II', len(binary), 0x004E4942) + binary)
