"""A tiny top-left-origin TGA writer.

Pillow's TGA writer stores rows bottom-up and sets the origin bit to
"bottom left". Hearts of Iron IV ignores that bit and reads every TGA top-down,
so anything written by ``Image.save("*.tga")`` renders vertically flipped in
game. This writer stores the rows top-down and sets the origin bit to match, so
the file looks the same in the game, in ImageMagick and in any preview we cut
from it.
"""


def write_tga(img, path):
    """Write ``img`` (RGB or RGBA) as an uncompressed, top-down TGA."""
    img = img.convert("RGBA" if img.mode in ("RGBA", "LA") else "RGB")
    w, h = img.size
    bpp = 32 if img.mode == "RGBA" else 24
    header = bytearray(18)
    header[2] = 2                       # uncompressed true-colour
    header[12] = w & 0xFF
    header[13] = (w >> 8) & 0xFF
    header[14] = h & 0xFF
    header[15] = (h >> 8) & 0xFF
    header[16] = bpp
    header[17] = 0x20                   # top-left origin
    if bpp == 32:
        header[17] |= 0x08              # 8 alpha bits present
    # TGA true-colour stores blue first; row 0 first = top of the image
    raw = img.tobytes("raw", "BGRA" if bpp == 32 else "BGR")
    with open(path, "wb") as f:
        f.write(bytes(header))
        f.write(raw)


save_tga = write_tga
