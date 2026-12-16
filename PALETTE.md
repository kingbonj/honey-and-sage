# Honey & Sage palette

![Honey & Sage swatches with names and hex codes](assets/palette.png)

Use grey for large surfaces, sage for selections and icon details, and honey for the controls that need attention. The palette contains seven greens, seven yellows and eight neutral shades. The desktop derives quieter window greys for the surfaces and dividers. [Palette definitions](honey-palette.json)

| Role | Light | Dark |
| --- | --- | --- |
| Main background | Chalk `#F5F6F3` | `#2B2D2B` |
| Surface | Cloud `#EBEDEA` | `#363837` |
| Navigation sidebar | `#EFF0EE` | `#323432` |
| Panel | `#E5E7E4` | `#303330` |
| Border | `#D6D8D5` | `#444744` |
| Sage accent | Kale `#637B52` | Laurel `#9BA986` |
| Primary accent | Golden Honey `#E1B956` | Straw `#EED489` |
| Main text | Charcoal `#292C27` | Cloud `#EBEDEA` |

Pair Golden Honey or Straw fills with Charcoal text. Use a light sage tint for selections and deeper sage for small marks on Light. GTK and Cinnamon derive hover states, borders and shadows from the palette. The [Sass palette inputs](source/sass/_honey-palette.scss) hold those desktop colour roles.

The terminal profiles use the main window background in each mode, Chalk in Light and `#2B2D2B` in Dark. Foreground, cursor, selection and ANSI colours come from the base palette and those window greys. Some ANSI slots share a swatch so text remains legible, especially in Light. [Terminal profile file](terminal/honey-and-sage.dconf)

The converter chooses a sage, honey or neutral ramp and interpolates by lightness to preserve shading. Use the hex values directly for exact flat colours.
