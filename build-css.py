#!/usr/bin/env python3
"""Rebuild the Cinnamon and GTK stylesheets from the included Sass."""

import argparse
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
COMPONENTS = ("cinnamon", "gtk-3.0", "gtk-4.0", "gtk-4.16")
CHECK_MARK = re.compile(
    r'-gtk-recolor\(url\("(assets/scalable/(?:small-)?(?:checkbox|radio)-'
    r'(?:checked|mixed)-symbolic(?:@2)?\.svg)"\)\)'
)
ASSET_URL = re.compile(r'url\(["\']?([^\s)"\']+)')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sassc", default="sassc", help="path to the Sass compiler")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="honey-sage-css-") as temporary:
        stage = Path(temporary)
        builds = {}
        for mode in ("Dark", "Light"):
            for component in COMPONENTS:
                stem = "cinnamon" if component == "cinnamon" else "gtk"
                entry = ROOT / "source/main" / component / f"{stem}-{mode}.scss"
                output = stage / f"{mode}-{component}.css"
                destination = ROOT / "themes" / f"Honey-and-Sage-{mode}" / component
                subprocess.run([args.sassc, "-t", "expanded", entry, output], check=True)
                text = output.read_text(encoding="utf-8")
                if mode == "Light" and component == "gtk-3.0":
                    text, count = CHECK_MARK.subn(
                        lambda match: f'url("assets/scalable/honey-light-{Path(match[1]).name}")', text
                    )
                    if count == 0:
                        raise ValueError("The GTK 3 checked-control asset references have changed")
                    output.write_text(text, encoding="utf-8")
                for reference in ASSET_URL.findall(text):
                    if reference.startswith(("assets/", "../")) and not (destination / reference).is_file():
                        raise FileNotFoundError(destination / reference)
                builds[destination / f"{stem}.css"] = output
                if component != "cinnamon":
                    builds[destination / "gtk-dark.css"] = stage / f"Dark-{component}.css"

        for destination, stylesheet in builds.items():
            shutil.copyfile(stylesheet, destination)
    print(f"Rebuilt {len(builds)} stylesheets.")


if __name__ == "__main__":
    main()
