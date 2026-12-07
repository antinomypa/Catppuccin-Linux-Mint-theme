Mint-Y + Catppuccin GTK3/GTK4/Cinnamon themes
================================================
Contains all four Catppuccin flavors and all 14 accents:

  Latte        (light)  -> Mint-Y-Catppuccin-Latte-<Accent>
  Frappe       (dark)   -> Mint-Y-Dark-Catppuccin-Frappe-<Accent>
  Macchiato    (dark)   -> Mint-Y-Dark-Catppuccin-Macchiato-<Accent>
  Mocha        (dark)   -> Mint-Y-Dark-Catppuccin-Mocha-<Accent>

Install all themes for the current user:

  ./install.sh

Install all themes system-wide:

  sudo ./install.sh --system

Apps that run as root (Software Sources, Timeshift, Driver Manager, LightDM
settings, ...) can only load themes from system directories such as
/usr/share/themes and cannot see themes installed under your home directory.
If you want those apps themed too, install both:

  ./install.sh
  sudo ./install.sh --system

The user copy takes precedence for your normal desktop apps; the system copy
is what root apps see. Re-run the system install after editing the theme so
the two copies stay in sync. To remove the system copy:

  sudo rm -rf /usr/share/themes/Mint-Y-Catppuccin-* /usr/share/themes/Mint-Y-Dark-Catppuccin-*

GTK4 / libadwaita apps:
  Each theme includes libadwaita-1.9/, which Linux Mint's patched libadwaita
  uses for GTK4/libadwaita applications (Velocitty, many GNOME apps, ...).
  Without it those apps fall back to the stock Adwaita window controls.

  The libadwaita stylesheets are generated from Mint-Y/Mint-Y-Dark and
  recolored with the matching Catppuccin palette. Regenerate them after
  changing a theme's colors:

    python3 generate-libadwaita.py

  To regenerate only one theme:

    python3 generate-libadwaita.py Mint-Y-Dark-Catppuccin-Mocha-Blue

  (Requires the mint-themes package, which provides Mint-Y and Mint-Y-Dark.)

Then choose one in Cinnamon Settings -> Themes:
  * Applications: the GTK theme
  * Desktop:      the same theme (it also contains cinnamon/cinnamon.css)

Or manually set one:

  gsettings set org.cinnamon.desktop.interface gtk-theme 'Mint-Y-Dark-Catppuccin-Mocha-Blue'
  gsettings set org.cinnamon.theme name 'Mint-Y-Dark-Catppuccin-Mocha-Blue'
