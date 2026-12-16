"""Recolour raster images and SVG paints with the Honey & Sage palette."""

import argparse
from functools import cache, lru_cache
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from PIL import Image, ImageColor, ImageFilter, ImageOps

from hs_palette import RAMPS

RASTER = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
SUPPORTED = RASTER | {".svg"}
PAINT = re.compile(
    r"(?P<property>(?<![\w-])(?:fill|stroke|stop-color|flood-color|lighting-color|color)"
    r"\s*(?:=\s*['\"]\s*|:\s*))"
    r"(?P<value>\#[\da-f]{3,8}\b|rgba?\([^)]*\)|[a-z]+\b(?![\w(-]))",
    re.IGNORECASE,
)


def oklab(rgb):
    """Convert sRGB to OKLab for perceptual lightness and colour matching."""
    r, g, b = (channel / 255 for channel in rgb)
    r, g, b = (value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4
               for value in (r, g, b))
    l = (0.4122214708*r + 0.5363325363*g + 0.0514459929*b) ** (1/3)
    m = (0.2119034982*r + 0.6806995451*g + 0.1073969566*b) ** (1/3)
    s = (0.0883024619*r + 0.2817188376*g + 0.6299787005*b) ** (1/3)
    return (
        0.2104542553*l + 0.7936177850*m - 0.0040720468*s,
        1.9779984951*l - 2.4285922050*m + 0.4505937099*s,
        0.0259040371*l + 0.7827717662*m - 0.8086757660*s,
    )


_RAMP_STOPS = {
    name: sorted((oklab(rgb), rgb) for rgb in map(ImageColor.getrgb, colours.values()))
    for name, colours in RAMPS.items()
}
_ANCHORS = {rgb for stops in _RAMP_STOPS.values() for _, rgb in stops}


@lru_cache(maxsize=65536)
def map_rgb(rgb):
    if rgb in _ANCHORS:
        return rgb
    lightness, a, b = oklab(rgb)
    # Keep low-chroma surfaces neutral. Choose the closest chromatic ramp
    # for coloured material, then interpolate by lightness to retain shading.
    if a * a + b * b < .017 ** 2:
        ramp = "grey"
    else:
        ramp = min(
            ("sage", "honey"),
            key=lambda name: min(.16 * (lightness - l) ** 2 + (a - x) ** 2 + (b - y) ** 2
                                 for (l, x, y), _ in _RAMP_STOPS[name]),
        )
    stops = _RAMP_STOPS[ramp]
    if lightness <= stops[0][0][0]:
        return stops[0][1]
    for ((low, _, _), start), ((high, _, _), end) in zip(stops, stops[1:]):
        if lightness <= high:
            ratio = (lightness - low) / (high - low)
            return tuple(round(first + ratio * (second - first)) for first, second in zip(start, end))
    return stops[-1][1]


def recolour_svg(source):
    def replace(match):
        value = match["value"]
        try:
            r, g, b, alpha = ImageColor.getcolor(value, "RGBA")
        except ValueError:
            # This includes currentColor, none, and inherited paints.
            return match[0]
        paint = "#" + bytes(map_rgb((r, g, b))).hex()
        if alpha != 255:
            paint += f"{alpha:02x}"
        return match["property"] + paint

    return PAINT.sub(replace, source)


@cache
def raster_lut():
    def convert(r, g, b):
        return tuple(value / 255 for value in map_rgb((round(r * 255), round(g * 255), round(b * 255))))

    return ImageFilter.Color3DLUT.generate(33, convert)


def recolour_file(source, target):
    if source.suffix.lower() == ".svg":
        if target.suffix.lower() != ".svg":
            raise ValueError("SVG output needs an .svg extension")
        target.write_text(recolour_svg(source.read_text(encoding="utf-8")), encoding="utf-8")
        return
    if source.suffix.lower() not in RASTER or target.suffix.lower() not in RASTER:
        raise ValueError(f"Unsupported image format: {source.name} → {target.name}")
    with Image.open(source) as original:
        if getattr(original, "is_animated", False):
            raise ValueError(f"Animated images are currently unsupported: {source.name}")
        image = ImageOps.exif_transpose(original).convert("RGBA")
        result = image.convert("RGB").filter(raster_lut())
        alpha = image.getchannel("A")
        if alpha.getextrema()[0] != 255:
            if target.suffix.lower() in {".jpg", ".jpeg", ".bmp"}:
                raise ValueError("Use PNG, WebP or TIFF to preserve transparency")
            result.putalpha(alpha)
        result.save(target)


def recolour_tree(path, *, keep_symbolic=False):
    """Recolour a staged tree in place. Theme aliases are never followed."""
    converted = 0
    if (path / "index.theme").is_file():
        (path / "icon-theme.cache").unlink(missing_ok=True)
    for image in path.rglob("*"):
        if image.is_symlink() or image.suffix.lower() not in SUPPORTED or not image.is_file():
            continue
        if keep_symbolic and (image.stem.endswith("-symbolic")
                              or "symbolic" in image.relative_to(path).parts[:-1]):
            continue
        recolour_file(image, image)
        converted += 1
    return converted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Image, SVG or directory")
    parser.add_argument("output", type=Path, help="A new file or directory")
    parser.add_argument("--keep-symbolic", action="store_true",
                        help="Keep symbolic icons unchanged in directory conversions")
    args = parser.parse_args()
    source, target = args.input.resolve(), args.output.absolute()
    if target.exists() or target.is_symlink():
        parser.error(f"Output already exists: {target}")
    if source.is_dir() and target.resolve().is_relative_to(source):
        parser.error("Choose an output directory outside the input directory")

    try:
        with TemporaryDirectory(dir=target.parent, prefix=".hs-convert-") as temporary:
            staged = Path(temporary) / target.name
            if source.is_dir():
                shutil.copytree(source, staged, symlinks=True)
                count = recolour_tree(staged, keep_symbolic=args.keep_symbolic)
                # Reserve the name without replacing an existing output.
                target.mkdir()
                try:
                    staged.rename(target)
                except OSError:
                    target.rmdir()
                    raise
            else:
                recolour_file(source, staged)
                target.hardlink_to(staged)
                count = 1
    except (OSError, ValueError) as error:
        parser.exit(1, f"hs-convert: {error}\n")
    print(f"Converted {count} images to {target}")
