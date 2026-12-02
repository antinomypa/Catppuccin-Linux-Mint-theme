Mint-Y + Catppuccin GTK3/GTK4/Cinnamon themes
================================================
Contains all four Catppuccin flavors and all 14 accents:

  Latte        (light)  -> Mint-Y-Catppuccin-Latte-<Accent>
  Frappe       (dark)   -> Mint-Y-Dark-Catppuccin-Frappe-<Accent>
  Macchiato    (dark)   -> Mint-Y-Dark-Catppuccin-Macchiato-<Accent>
  Mocha        (dark)   -> Mint-Y-Dark-Catppuccin-Mocha-<Accent>

Install all themes:

  ./install.sh

Then choose one in Cinnamon Settings -> Themes:
  * Applications: the GTK theme
  * Desktop:      the same theme (it also contains cinnamon/cinnamon.css)

Or manually set one:

  gsettings set org.cinnamon.desktop.interface gtk-theme 'Mint-Y-Dark-Catppuccin-Mocha-Blue'
  gsettings set org.cinnamon.theme name 'Mint-Y-Dark-Catppuccin-Mocha-Blue'
