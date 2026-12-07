#!/usr/bin/env python3
"""Generate libadwaita-1.9 theme data for the Catppuccin Mint-Y themes.

Linux Mint ships a patched libadwaita that loads
``<theme>/libadwaita-1.9/gtk.css`` when a theme provides it.  Without that
directory libadwaita apps (for example Velocitty) fall back to Adwaita's
built-in stylesheet, which is why their window controls look different.

This script takes the libadwaita stylesheet from Mint-Y (light) or
Mint-Y-Dark (dark), recolors its window/surface colors with the matching
Catppuccin palette, and writes the result into every theme directory.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SYSTEM_THEMES = Path("/usr/share/themes")
ADW_VERSION = "1.9"

# Standard Catppuccin palette values.
PALETTES = {
    "latte": {
        "base": "#eff1f5",
        "mantle": "#e6e9ef",
        "crust": "#dce0e8",
        "surface0": "#ccd0da",
        "surface1": "#bcc0cc",
        "surface2": "#acb0be",
        "overlay0": "#9ca0b0",
        "overlay1": "#8c8fa1",
        "overlay2": "#7c7f93",
        "text": "#4c4f69",
    },
    "frappe": {
        "base": "#303446",
        "mantle": "#292c3c",
        "crust": "#232634",
        "surface0": "#414559",
        "surface1": "#51576d",
        "surface2": "#626880",
        "overlay0": "#737994",
        "overlay1": "#838ba7",
        "overlay2": "#949cbb",
        "text": "#c6d0f5",
    },
    "macchiato": {
        "base": "#24273a",
        "mantle": "#1e2030",
        "crust": "#181926",
        "surface0": "#363a4f",
        "surface1": "#494d64",
        "surface2": "#5b6078",
        "overlay0": "#6e738d",
        "overlay1": "#8087a2",
        "overlay2": "#939ab7",
        "text": "#cad3f5",
    },
    "mocha": {
        "base": "#1e1e2e",
        "mantle": "#181825",
        "crust": "#11111b",
        "surface0": "#313244",
        "surface1": "#45475a",
        "surface2": "#585b70",
        "overlay0": "#6c7086",
        "overlay1": "#7f849c",
        "overlay2": "#9399b2",
        "text": "#cdd6f4",
    },
}


def parse_theme(name: str) -> tuple[str, Path] | None:
    """Return (flavor, base_theme_dir) for a theme directory name."""
    if name.startswith("Mint-Y-Catppuccin-Latte-"):
        return "latte", SYSTEM_THEMES / "Mint-Y"
    if name.startswith("Mint-Y-Dark-Catppuccin-"):
        rest = name[len("Mint-Y-Dark-Catppuccin-") :]
        flavor = rest.split("-", 1)[0].lower()
        if flavor in ("frappe", "macchiato", "mocha"):
            return flavor, SYSTEM_THEMES / "Mint-Y-Dark"
    return None


def accent_from_gtk4(theme_dir: Path) -> str:
    css = (theme_dir / "gtk-4.0" / "gtk.css").read_text(encoding="utf-8")
    match = re.search(r"caret-color:\s*(#[0-9a-fA-F]{6})", css)
    if not match:
        raise RuntimeError(f"could not find accent color in {theme_dir}/gtk-4.0/gtk.css")
    return match.group(1).lower()


def set_define(css: str, name: str, value: str) -> str:
    pattern = re.compile(rf"@define-color\s+{re.escape(name)}\s+[^;]+;")
    return pattern.sub(f"@define-color {name} {value};", css)


def recolor(css: str, palette: dict[str, str], accent: str, dark: bool) -> str:
    base = palette["base"]
    mantle = palette["mantle"]
    crust = palette["crust"]
    surface0 = palette["surface0"]
    surface1 = palette["surface1"]
    overlay0 = palette["overlay0"]
    text = palette["text"]

    # Popovers/dialogs sit one step above the window background.
    raised = surface0 if dark else base

    definitions = {
        "mint_header": mantle,
        "mint_button_hover": surface1,
        "mint_button_unfocused": overlay0,
        "window_bg_color": mantle,
        "window_fg_color": text,
        "view_bg_color": base,
        "view_fg_color": text,
        "headerbar_bg_color": mantle,
        "headerbar_fg_color": text,
        "headerbar_border_color": overlay0,
        "headerbar_backdrop_color": "@window_bg_color",
        "sidebar_bg_color": mantle,
        "sidebar_fg_color": text,
        "sidebar_backdrop_color": mantle,
        "secondary_sidebar_bg_color": raised,
        "secondary_sidebar_fg_color": text,
        "secondary_sidebar_backdrop_color": surface1 if dark else mantle,
        "card_bg_color": base,
        "card_fg_color": text,
        "dialog_bg_color": raised,
        "dialog_fg_color": text,
        "popover_bg_color": raised,
        "popover_fg_color": text,
        "thumbnail_bg_color": raised,
        "thumbnail_fg_color": text,
    }
    for name, value in definitions.items():
        css = set_define(css, name, value)

    # The accent color is used by libadwaita's window controls and selection.
    marker = "/* Mint-Y custom colors"
    if marker not in css:
        raise RuntimeError("unexpected libadwaita stylesheet layout")
    accent_defs = (
        f"@define-color accent_bg_color {accent};\n"
        f"@define-color accent_fg_color {base};\n"
    )
    css = css.replace(marker, accent_defs + marker, 1)

    # A few colors live in plain CSS variables rather than named colors.
    replacements = {
        "--active-toggle-bg-color: #ffffff;": f"--active-toggle-bg-color: {base};",
        "--active-toggle-fg-color: rgb(0 0 6 / 80%);": f"--active-toggle-fg-color: {text};",
        "--active-toggle-fg-color: #ffffff;": f"--active-toggle-fg-color: {text};",
        "--overview-bg-color: #f3f3f5;": f"--overview-bg-color: {surface0};",
        "--overview-bg-color: #28282c;": f"--overview-bg-color: {crust};",
        "--overview-fg-color: rgb(0 0 6 / 80%);": f"--overview-fg-color: {text};",
        "--overview-fg-color: #ffffff;": f"--overview-fg-color: {text};",
        "#505053": surface0,  # toast background
        "#7d7d83": overlay0,  # banner accent
        "#101013": crust,  # adaptive preview device
        "#959595": overlay0,  # file chooser sidebar accent
    }
    for old, new in replacements.items():
        css = css.replace(old, new)

    return css


def generate(theme_dir: Path, base_theme: Path, flavor: str) -> Path:
    base_adw = base_theme / f"libadwaita-{ADW_VERSION}"
    if not (base_adw / "gtk.css").is_file():
        raise RuntimeError(f"{base_adw}/gtk.css not found (is mint-themes installed?)")

    palette = PALETTES[flavor]
    accent = accent_from_gtk4(theme_dir)
    css = recolor(
        (base_adw / "gtk.css").read_text(encoding="utf-8"),
        palette,
        accent,
        dark=flavor != "latte",
    )

    target = theme_dir / f"libadwaita-{ADW_VERSION}"
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    header = f"/* Generated from {base_theme.name}/libadwaita-{ADW_VERSION} by generate-libadwaita.py */\n"
    (target / "gtk.css").write_text(header + css, encoding="utf-8")
    shutil.copytree(base_adw / "assets", target / "assets")
    return target


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "themes",
        nargs="*",
        metavar="THEME",
        help="only regenerate these theme directories (default: all)",
    )
    args = parser.parse_args()

    wanted = set(args.themes)
    themes = []
    for path in sorted(ROOT.iterdir()):
        if not path.is_dir():
            continue
        info = parse_theme(path.name)
        if info is None:
            continue
        if wanted and path.name not in wanted:
            continue
        themes.append((path, info))

    if wanted:
        missing = wanted - {path.name for path, _ in themes}
        if missing:
            print("unknown theme(s): " + ", ".join(sorted(missing)), file=sys.stderr)
            return 1
    if not themes:
        print("no theme directories found", file=sys.stderr)
        return 1

    for path, (flavor, base_theme) in themes:
        target = generate(path, base_theme, flavor)
        print(f"{path.name}: wrote {target.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
