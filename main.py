"""A tiny robot baker, hoisting its lopsided sourdough like a trophy.

The judged picture ships beside this program as ``picture.jpg`` — a
1024x1024 scene of a flour-dusted kitchen robot, eyes squeezed shut in
pride, lifting a loaf whose one side stands tall while the other sags
in a comical droop. This program validates the picture against the
gate (whole JPEG, 1024x1024, at most 1 MiB) and writes it to
``/output/entry.png``, where the gate accepts PNG or JPEG bytes.

Standard library only, no network, deterministic.
"""

import os
import shutil
import struct
from pathlib import Path

MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a JPEG's start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("picture.jpg is not a JPEG")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG marker stream")
        marker = data[pos + 1]
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no start-of-frame segment found")


def resolve_output() -> Path:
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR")
    return Path(raw) if raw else Path("/output")


def main() -> None:
    here = Path(__file__).resolve().parent
    source = here / "picture.jpg"
    data = source.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, gate is {MAX_BYTES}")
    size = jpeg_size(data)
    if size != EXPECTED:
        raise ValueError(f"picture is {size[0]}x{size[1]}, gate is 1024x1024")
    folder = resolve_output()
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, folder / "entry.png")
    print(f"wrote entry.png ({size[0]}x{size[1]}, {len(data)} bytes)")


if __name__ == "__main__":
    main()
