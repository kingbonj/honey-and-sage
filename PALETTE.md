# Honey & Sage palette

![Honey & Sage swatches with names and hex codes](assets/palette.png)

Use grey for large surfaces, sage for navigation and selection context, and honey for the controls that need attention. The palette contains seven greens, seven yellows and eight neutral shades. [Palette definitions](honey-palette.json)

| Role | Light | Dark |
| --- | --- | --- |
| Main background | Chalk `#F5F6F3` | Charcoal `#292C27` |
| Surface | Cloud `#EBEDEA` | Olive Grey `#373B32` |
| Navigation sidebar | Sage Mist `#E9F0E3` | Olive Grey `#373B32` |
| Panel | Dove Grey `#DFE2DE` | Olive Grey `#373B32` |
| Border | Pebble `#D1D5CF` | Deep Sage `#415343` |
| Sage accent | Kale `#637B52` | Laurel `#9BA986` |
| Primary accent | Golden Honey `#E1B956` | Straw `#EED489` |
| Main text | Charcoal `#292C27` | Cloud `#EBEDEA` |

Pair Golden Honey or Straw fills with Charcoal text. Use the lighter greens around large surfaces and the darker greens for small marks on Light. GTK and Cinnamon derive hover states, borders and shadows from the swatches. The [Sass palette inputs](source/sass/_honey-palette.scss) hold those desktop colour roles.

The terminal profiles use exact swatches for text, backgrounds, cursor, selection and all 16 ANSI slots. Some slots share a swatch so ANSI text remains legible on the default background, especially in Light. [Terminal profile file](terminal/honey-and-sage.dconf)

The converter chooses a sage, honey or neutral ramp and interpolates by lightness to preserve shading. Use the hex values directly for exact flat colours.
