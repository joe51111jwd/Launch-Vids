"""Create full-resolution monochrome title masks for the long-form compositor."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
COPY = {
    "invitation": ("Look closer.", 406, 545),
    "imager": ("One tiny camera.", 366, 540),
    "speaker": ("Open-ear sound.", 308, 520),
    "tints": ("Five shades of frost.", 296, 533),
}


def set_line(text: str, font: ImageFont.FreeTypeFont) -> Image.Image:
    # Pair kerning is retained as the display tracking is tightened.
    glyphs = Image.new("L", (8000, 768))
    pen = ImageDraw.Draw(glyphs)
    for i, char in enumerate(text):
        x = font.getlength(text[: i + 1]) - font.getlength(char)
        pen.text(
            (round(80 + x - i * font.size * 0.013), 547),
            char,
            font=font,
            anchor="ls",
            fill=255,
        )
    return glyphs.crop(glyphs.getbbox())


def build(path: Path) -> None:
    folder = ROOT / "assets/supers"
    folder.mkdir(parents=True, exist_ok=True)
    for key, (text, size, weight) in COPY.items():
        font = ImageFont.truetype(str(path), size)
        font.set_variation_by_axes([100, 96, 400, weight])
        glyphs = set_line(text, font)
        glyphs.save(folder / f"{key}.png", compress_level=7)
        print(key, glyphs.size)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--font", type=Path, default=Path("/System/Library/Fonts/SFNS.ttf")
    )
    build(cli.parse_args().font)
