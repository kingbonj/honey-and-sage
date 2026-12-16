"""Colour maths for desktop themes, terminal profiles and icons."""


def rgb(hex_colour):
    return tuple(int(hex_colour[index:index + 2], 16) for index in (1, 3, 5))


def blend(base, toward, amount):
    return "#" + "".join(f"{round(a + (b - a) * amount):02x}"
                         for a, b in zip(rgb(base), rgb(toward), strict=True))


def luminance(colour):
    linear = (channel / 12.92 if channel <= 0.04045 else ((channel + .055) / 1.055) ** 2.4
              for channel in (value / 255 for value in rgb(colour)))
    return sum(channel * weight for channel, weight in zip(linear, (.2126, .7152, .0722), strict=True))


def contrast(a, b):
    low, high = sorted((luminance(a), luminance(b)))
    return (high + .05) / (low + .05)


def readable(colour, ink, surfaces, *, minimum=4.5):
    for step in range(101):
        candidate = blend(colour, ink, step / 100)
        if all(contrast(candidate, surface) >= minimum for surface in surfaces):
            return candidate
    raise ValueError(f"No readable text colour for {surfaces}")


def better_ink(fill, dark, light):
    preferred = max((dark, light), key=lambda colour: contrast(colour, fill))
    limit = "#000000" if preferred == dark else "#ffffff"
    return readable(preferred, limit, (fill,))
