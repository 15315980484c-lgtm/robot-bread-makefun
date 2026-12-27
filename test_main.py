#!/usr/bin/env python3
import os, struct, subprocess, sys

def test_entry_png():
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([sys.executable, os.path.join(here, "main.py")],
                   cwd=here, check=True, capture_output=True)
    data = open(os.path.join(here, "entry.png"), "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    assert data[12:16] == b"IHDR", "missing IHDR"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (1024, 1024), f"wrong size {w}x{h}"
    assert 0 < len(data) <= 1024 * 1024, f"file too large: {len(data)}"

if __name__ == "__main__":
    test_entry_png()
    print("ok: entry.png is a 1024x1024 PNG within 1 MiB")
