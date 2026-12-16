# Honey & Sage

Honey & Sage is a Light and Dark Cinnamon and GTK theme. Light uses a chalk workspace and soft grey window chrome. Dark uses charcoal greys. Sage marks selections and honey yellow highlights active controls in both appearances.

![Honey & Sage palette, showing the sage, honey and grey ramps](assets/palette.png)

[Palette guide](PALETTE.md) · [Machine-readable palette](honey-palette.json) · [Tidal Reach wallpaper](assets/tidal-reach.png)

## Desktop previews

The previews show Papirus folder artwork recoloured with `hs-convert`. Games and Pictures start from Papirus’s yellow alternatives, and Projects starts from its brown alternative, so the previews show both the sage and honey ramps.

| Light | Dark |
| --- | --- |
| ![Honey & Sage Light with sage, honey and grey recoloured folders](screenshots/desktop-light.png) | ![Honey & Sage Dark with sage, honey and grey recoloured folders](screenshots/desktop-dark.png) |

## Install on Cinnamon

The prebuilt styles cover Cinnamon 6.6, GTK 3, GTK 4 and GTK 4.16. Install as your desktop user with `rsync` available.

```sh
git clone https://github.com/kingbonj/honey-and-sage.git
cd honey-and-sage
./install.sh
```

In **System Settings → Themes → Advanced settings**, select **Honey-and-Sage-Light** or **Honey-and-Sage-Dark** for **Applications** and **Desktop**. The installer also puts Tidal Reach in `~/.local/share/backgrounds/honey-and-sage/` by default. Add it in **Backgrounds** to use it on the desktop.

For the one-click **Style** entry, install Papirus and Adwaita cursors first. On Debian-based systems the packages are `papirus-icon-theme` and `adwaita-icon-theme`. The preset uses Papirus for Light, Papirus Dark for Dark and Adwaita for the pointer.

```sh
sudo install -D -m 644 cinnamon/honey-and-sage.styles /usr/share/cinnamon/styles.d/honey-and-sage.styles
```

Reopen **Themes**, select **Honey & Sage** from **Style**, then select **Light** or **Dark**. To use recoloured folders, convert a local copy of your icon theme and select it under **Themes → Advanced settings → Icons**.

## GNOME Terminal

The screenshots show the same Python snippet and ANSI swatches in both profiles. The syntax highlighter uses the terminal’s ANSI colours.

| Light | Dark |
| --- | --- |
| ![Syntax-highlighted Python and ANSI swatches in Honey & Sage Light](screenshots/terminal-light.png) | ![Syntax-highlighted Python and ANSI swatches in Honey & Sage Dark](screenshots/terminal-dark.png) |

Install the two profiles with GNOME Terminal and Python’s PyGObject bindings available. The installer registers the profiles alongside your existing ones and leaves your default profile selection in place.

```sh
./terminal.py
./terminal.py --verify
```

Choose **Honey & Sage Light** or **Honey & Sage Dark** from the new-tab menu. The profiles match the greyer desktop backgrounds. [Portable dconf profile file](terminal/honey-and-sage.dconf)

## Recolour images with hs-convert

`hs-convert` maps SVG paints and raster colours onto the Honey & Sage ramps while retaining shading. It requires Python 3 and Pillow. PNG, WebP, TIFF and SVG retain transparency. Raster inputs also include JPEG and BMP.

```sh
./hs-convert photo.png photo-honey.png
./hs-convert folder.svg folder-honey.svg
./hs-convert --keep-symbolic /path/to/input-icons ./honey-icons
```

The output path must be new. Directory conversion preserves symlink aliases. `--keep-symbolic` preserves symbolic icon paints. If the output is an icon theme, run `gtk-update-icon-cache -f ./honey-icons` afterwards.

## Stylesheet source

The ready-to-use CSS and its widget artwork are in [themes](themes). The [Sass source](source) includes the palette inputs, layouts and Honey & Sage overrides. To regenerate the CSS, install `sassc` and run:

```sh
./build-css.py
```

[Credits and licensing](CREDITS.md)
