"""Shared Honey & Sage swatches and desktop colour roles."""

import json
from pathlib import Path

HONEY = "Honey & Sage"
_palette = json.loads(Path(__file__).with_name("honey-palette.json").read_text(encoding="utf-8"))
RAMPS = _palette["ramps"]
SWATCHES = {name: colour for ramp in RAMPS.values() for name, colour in ramp.items()}
DESKTOP = {
    mode: {role: SWATCHES[swatch] for role, swatch in roles.items()}
    for mode, roles in _palette["desktop"].items()
}
