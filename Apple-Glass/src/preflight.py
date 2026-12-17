from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import ConvexHull

ROOT = Path(__file__).resolve().parents[1]


def support() -> None:
    v = np.fromfile(ROOT / "build/verts.bin", dtype="<f4").reshape(-1, 8)
    p = v[np.isin(v[:, 6], [0, 20, 32, 6]), :3].astype("f8")
    hull = p[ConvexHull(p).vertices]
    np.save(ROOT / "build/stand.npy", hull, allow_pickle=False)
    print(f"Contact surface has {len(hull)} vertices.")


def lettering() -> None:
    fontpath = "/System/Library/Fonts/SFNS.ttf"
    f = ImageFont.truetype(fontpath, 1000)
    f.set_variation_by_axes([100, 96, 400, 601])
    canvas = Image.new("L", (5800, 1700), 0)
    draw = ImageDraw.Draw(canvas)
    draw.text((200, 1040), "", font=f, fill=255, anchor="ls")
    end = canvas.getbbox()[2]
    cursor = end + 76
    for glyph in "Glass":
        draw.text((cursor, 1040), glyph, font=f, fill=255, anchor="ls")
        cursor += f.getlength(glyph) - 14
    canvas = canvas.crop(canvas.getbbox())
    canvas.save(ROOT / "assets" / "wordmark.png")


if __name__ == "__main__":
    support()
    if not (ROOT / "assets/wordmark.png").exists():
        lettering()
