#!/bin/sh
set -eu

cd -- "$(dirname -- "$0")"
data_dir=${XDG_DATA_HOME:-"$HOME/.local/share"}

for mode in Light Dark; do
    name="Honey-and-Sage-$mode"
    destination="$data_dir/themes/$name"
    if [ -L "$destination" ]; then
        printf 'Theme path is a symbolic link: %s\n' "$destination" >&2
        exit 1
    fi
    install -d -- "$destination"
    rsync -a --no-owner --no-group --delay-updates -- "themes/$name/" "$destination/"
done

install -D -m 644 -- assets/woodland-morning.png "$data_dir/backgrounds/honey-and-sage/woodland-morning.png"
printf '%s\n' 'Installed Honey & Sage Light, Dark and Woodland Morning.'
