"""Read and write Wii data.bin save containers (SD card format).

The container is the format the Wii System Menu makes when you copy a save
to an SD card. It is a header (AES-CBC encrypted with the public SD key),
a plain file table, and the AES-CBC encrypted save files.

Pure Python AES is slow, so this module uses the `openssl` command line
tool for the AES-128-CBC blocks.
"""
from __future__ import annotations

import struct
import subprocess

SD_KEY = bytes.fromhex("ab01b9d8e1622b08afbad84dbfc2a55d")
SD_IV = bytes.fromhex("216712e6aa1f689f95c5a22324dc6a98")

HEADER_SIZE = 0xF0C0
BK_HEADER_SIZE = 0x80
FILE_HEADER_SIZE = 0x80
BLOCK = 0x40


def _aes_cbc(data: bytes, iv: bytes, decrypt: bool) -> bytes:
    cmd = ["openssl", "enc", "-aes-128-cbc", "-nopad", "-K", SD_KEY.hex(), "-iv", iv.hex()]
    if decrypt:
        cmd.append("-d")
    full = struct.pack("<I", 0)  # placeholder
    result = subprocess.run(cmd, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode != 0:
        raise RuntimeError("openssl failed: " + result.stderr.decode(errors="replace"))
    return result.stdout


def decrypt(data: bytes, iv: bytes) -> bytes:
    return _aes_cbc(data, iv, True)


def encrypt(data: bytes, iv: bytes) -> bytes:
    return _aes_cbc(data, iv, False)


def read_data_bin(path: str) -> dict[str, bytes]:
    """Return {inner file name: plain data} from a Wii data.bin."""
    with open(path, "rb") as f:
        blob = f.read()
    return read_data_bin_bytes(blob)


def read_data_bin_bytes(blob: bytes) -> dict[str, bytes]:
    """Like read_data_bin, but takes the raw file bytes."""
    header = decrypt(blob[:HEADER_SIZE], SD_IV)
    title_id = struct.unpack(">Q", header[:8])[0]
    banner_size = struct.unpack(">I", header[8:12])[0]
    banner = header[0x20:0x20 + banner_size] if banner_size else b""

    bk = blob[HEADER_SIZE:HEADER_SIZE + BK_HEADER_SIZE]
    if bk[4:6] != b"Bk":
        raise ValueError("not a Wii data.bin (no Bk header)")
    file_count = struct.unpack(">I", bk[0x0C:0x10])[0]
    game_id = bk[0x64:0x68].decode("ascii", errors="replace")

    files: dict[str, bytes] = {"__banner__": banner}
    pos = HEADER_SIZE + BK_HEADER_SIZE
    for _ in range(file_count):
        fh = blob[pos:pos + FILE_HEADER_SIZE]
        if fh[0:4] != b"\x03\xad\xf1\x7e":
            raise ValueError("bad file header magic")
        size = struct.unpack(">I", fh[4:8])[0]
        ftype = fh[0x0A]
        name = fh[0x0B:0x4B].split(b"\0")[0].decode("ascii", errors="replace")
        iv = fh[0x50:0x60]
        pos += FILE_HEADER_SIZE
        stored = (size + BLOCK - 1) & ~(BLOCK - 1)
        if ftype == 1:
            plain = decrypt(blob[pos:pos + stored], iv)[:size]
            files[name] = plain
        pos += stored
    files["__meta__"] = {"title_id": f"{title_id:016x}", "game_id": game_id, "banner_size": banner_size}
    return files


def write_data_bin(files: dict[str, bytes], title_id: int, game_id: str, banner: bytes = b"") -> bytes:
    """Build a Wii data.bin. Only the inner files and banner are used."""
    header = bytearray(HEADER_SIZE)
    struct.pack_into(">Q", header, 0, title_id)
    struct.pack_into(">I", header, 8, len(banner))
    header[0x20:0x20 + len(banner)] = banner
    out = bytearray(encrypt(bytes(header), SD_IV))

    names = [n for n in files if not n.startswith("__")]
    bk = bytearray(BK_HEADER_SIZE)
    struct.pack_into(">I", bk, 0, 0x70)
    bk[4:6] = b"Bk"
    struct.pack_into(">H", bk, 6, 1)
    struct.pack_into(">I", bk, 0x0C, len(names))
    gid = game_id.encode("ascii")[:4].ljust(4, b"\0")
    bk[0x64:0x68] = gid
    out += bk

    # each file needs a different IV; use a simple counter based IV
    counter = 1
    for name in names:
        data = files[name]
        fh = bytearray(FILE_HEADER_SIZE)
        struct.pack_into(">I", fh, 0, 0x03ADF17E)
        struct.pack_into(">I", fh, 4, len(data))
        fh[0x0A] = 1  # file
        nb = name.encode("ascii")[:0x44]
        fh[0x0B:0x0B + len(nb)] = nb
        iv = counter.to_bytes(16, "big")
        counter += 1
        fh[0x50:0x60] = iv
        out += fh
        stored = (len(data) + BLOCK - 1) & ~(BLOCK - 1)
        padded = data + b"\0" * (stored - len(data))
        out += encrypt(padded, iv)
    return bytes(out)
