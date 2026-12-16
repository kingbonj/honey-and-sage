#!/usr/bin/python3
"""Install or verify Honey & Sage Light and Dark for GNOME Terminal."""

import argparse

from gi.repository import Gio, GLib

from colours import contrast
from hs_palette import HONEY, PALETTE_ROLES, SWATCHES

PROFILES = "org.gnome.Terminal.ProfilesList"
PROFILE = "org.gnome.Terminal.Legacy.Profile"
PROFILE_ROOT = "/org/gnome/terminal/legacy/profiles:/"

# Preserve the IDs used by existing Honey & Sage installations.
PROFILE_IDS = {
    "Light": "c20d4c0f-0e19-507a-85c4-0f4d0ae08d0d",
    "Dark": "034260fe-712a-59e8-a17e-7d527564a114",
}

# ANSI order is black, red, green, yellow, blue, magenta, cyan, white.
# Repeat tones where necessary to keep every slot readable on its default background.
ANSI_SWATCHES = {
    "Light": (
        "charcoal", "dark-honey", "deep-sage", "dark-honey",
        "olive-grey", "dark-honey", "deep-sage", "charcoal",
        "olive-grey", "dark-honey", "deep-sage", "dark-honey",
        "olive-grey", "dark-honey", "deep-sage", "charcoal",
    ),
    "Dark": (
        "laurel", "honey-oak", "laurel", "golden-honey",
        "silver-grey", "straw", "soft-sage", "dove-grey",
        "silver-grey", "golden-honey", "soft-sage", "straw",
        "dove-grey", "beeswax", "pale-sage", "chalk",
    ),
}


def profile_values(mode):
    colours = PALETTE_ROLES[mode]
    bg, fg, accent = (colours[key] for key in ("background", "foreground", "accent"))
    cursor = SWATCHES["dark-honey"] if mode == "Light" else accent
    ansi = [SWATCHES[name] for name in ANSI_SWATCHES[mode]]
    name = f"{HONEY} {mode}"

    cursor_ink = max((bg, fg), key=lambda ink: contrast(ink, cursor))
    selection_ink = max((bg, fg), key=lambda ink: contrast(ink, accent))
    pairs = [(ink, bg) for ink in (fg, cursor, *ansi)]
    pairs.extend(((cursor_ink, cursor), (selection_ink, accent)))
    if len(ansi) != 16 or any(contrast(ink, fill) < 4.5 for ink, fill in pairs):
        raise ValueError(f"{name} needs 16 ANSI colours and 4.5:1 contrast on its default surfaces.")

    return {
        "visible-name": name,
        "use-theme-colors": False,
        "foreground-color": fg,
        "background-color": bg,
        "bold-color-same-as-fg": True,
        "bold-color": fg,
        "cursor-colors-set": True,
        "cursor-background-color": cursor,
        "cursor-foreground-color": cursor_ink,
        "highlight-colors-set": True,
        "highlight-background-color": accent,
        "highlight-foreground-color": selection_ink,
        "palette": ansi,
    }


def profiles_to_install():
    return {profile_id: profile_values(mode) for mode, profile_id in PROFILE_IDS.items()}


def profile_settings(profile_id):
    return Gio.Settings.new_with_path(PROFILE, f"{PROFILE_ROOT}:{profile_id}/")


def verify(registry, profiles):
    registered = registry.get_strv("list")
    for profile_id, values in profiles.items():
        name = values["visible-name"]
        if registered.count(profile_id) != 1:
            raise ValueError(f"{name} should appear once in GNOME Terminal.")
        settings = profile_settings(profile_id)
        mismatched = [key for key in values if settings.get_value(key).unpack() != values[key]]
        if mismatched:
            raise ValueError(f"{name} has unexpected settings ({', '.join(mismatched)}).")


def install(registry, profiles):
    registered = registry.get_strv("list")
    names = {values["visible-name"]: profile_id for profile_id, values in profiles.items()}
    for profile_id in registered:
        name = profile_settings(profile_id).get_string("visible-name")
        if name in names and profile_id != names[name]:
            raise ValueError(f"An existing profile already uses the name {name!r} under a different ID.")

    if any(profile_id not in registered for profile_id in profiles) and not registry.is_writable("list"):
        raise ValueError("GNOME Terminal's profile list is read only.")

    for profile_id, values in profiles.items():
        settings = profile_settings(profile_id)
        for key, value in values.items():
            if settings.get_value(key).unpack() != value and not settings.is_writable(key):
                raise ValueError(f"{values['visible-name']} cannot write the {key} setting.")

    for profile_id, values in profiles.items():
        settings = profile_settings(profile_id)
        settings.delay()
        for key, value in values.items():
            current = settings.get_value(key)
            if current.unpack() != value and not settings.set_value(key, GLib.Variant(current.get_type_string(), value)):
                settings.revert()
                raise ValueError(f"{values['visible-name']} could not write the {key} setting.")
        settings.apply()
    Gio.Settings.sync()

    # Publish existing and new profiles together. Read again so profiles added
    # during preparation are kept. The default key is independent of the list.
    registered = registry.get_strv("list")
    additions = [profile_id for profile_id in profiles if profile_id not in registered]
    if additions and not registry.set_strv("list", registered + additions):
        raise ValueError("Could not register the theme profiles in GNOME Terminal.")
    Gio.Settings.sync()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="check existing profiles without editing settings")
    options = parser.parse_args()
    schema_source = Gio.SettingsSchemaSource.get_default()
    if schema_source is None or not all(schema_source.lookup(schema, True) for schema in (PROFILES, PROFILE)):
        parser.exit(1, "GNOME Terminal's GSettings profiles are unavailable.\n")

    try:
        profiles = profiles_to_install()
        registry = Gio.Settings.new(PROFILES)
        if not options.verify:
            install(registry, profiles)
        verify(registry, profiles)
    except (GLib.Error, KeyError, OSError, ValueError) as error:
        parser.exit(1, f"Terminal profiles: {error}\n")

    for values in profiles.values():
        print(f"Verified {values['visible-name']}")


if __name__ == "__main__":
    main()
