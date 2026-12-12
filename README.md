# LiquidGlass for Ubuntu

A Liquid Glass desktop for Ubuntu / GNOME: a glass top bar, dock, menus, Control Centre, notifications and pop-ups, with smooth animations, a light/dark switch and iOS-style app folders that sort themselves. App windows stay solid, so text stays easy to read.

One script installs it for your user account. It needs no `sudo` for the theme itself, changes nothing under `/usr`, backs up your settings first, and can be undone in one step.

![Desktop, dark](screenshots/desktop-dark.jpg)

| Control Centre, dark | Control Centre, light |
|---|---|
| ![Quick Settings, dark](screenshots/quick-settings.jpg) | ![Quick Settings, light](screenshots/quick-settings-light.jpg) |

| Calendar & notifications | Light mode |
|---|---|
| ![Calendar](screenshots/calendar.jpg) | ![Desktop, light](screenshots/desktop-light.jpg) |

| App grid with auto folders | A folder |
|---|---|
| ![App grid](screenshots/app-grid.jpg) | ![Folder](screenshots/folder.jpg) |

## What you get

- **Glass top bar**: full width, with the clock in the middle. Its text switches between light and dark to stay readable on any wallpaper.
- **Floating glass dock** on the left.
- **Glass menus, Control Centre, notifications and volume/brightness pop-ups**, which open with a spring.
- **Light and dark mode**: flip *Dark Style* in Quick Settings and the bar, menus, glass strength and all app themes switch together.
- **App folders that sort themselves**: AI, Social, Games, Entertainment, Productivity, Creativity, Developer, Internet, System and Utilities. New apps file themselves in; drag one out and it stays out.
- **Smooth window motion**: glide open and close, magic-lamp minimise, 22 px rounded corners with soft shadows.
- **Frosted terminal**: a "LiquidGlass" Ptyxis profile, the only see-through app window.
- **Mac-style apps** through the MacTahoe theme (Dark and Light): traffic-light window buttons and pill controls.
- Your **wallpaper, icons, fonts and pinned apps are left as they are**.

## Requirements

- Ubuntu 24.04 or later, or another distro with **GNOME Shell 46–51**, on Wayland or X11. Built and tested on **Ubuntu 26.04 / GNOME 50**.
- These packages (Ubuntu):

```bash
sudo apt install git sassc libglib2.0-dev-bin libxml2-utils python3-gi dconf-cli gnome-shell-extension-prefs
```

## Install

```bash
git clone https://github.com/Vishnur2810/liquidglass-ubuntu.git
```

```bash
cd liquidglass-ubuntu && ./install.sh
```

GNOME asks you to confirm each extension it downloads from extensions.gnome.org. When the installer finishes, **log out and back in**.

To see every step without changing anything:

```bash
./install.sh --dry-run
```

Options:
- `--no-folders` skips the app folders.
- `--no-terminal` skips the terminal profile.
- `--no-extensions` skips downloading extensions, if you already manage them yourself.

## Uninstall

```bash
./uninstall.sh
```

This restores the settings and files saved at install time (`~/.liquidglass-backup/<time>/`). Anything it removes is moved to `~/.liquidglass-backup/pre-uninstall-<time>/`, never deleted. Log out and back in afterwards.

## What the installer does

1. Backs up your GNOME settings (`dconf`), GTK config and theme folders.
2. Installs these extensions from extensions.gnome.org, if missing: User Themes, Blur my Shell, Just Perfection, Burn My Windows, Compiz alike Magic Lamp, Rounded Window Corners Reborn, and Dash to Dock (not needed on Ubuntu, which has Ubuntu Dock). It turns off *Compiz windows effect* (wobbly windows), which clashes with the window animations.
3. Installs **MacTahoe** Dark and Light from its own repo, pinned to the tested commit.
4. Installs the **Liquid Glass** extension from its own repo, pinned to the tested commit, and applies the small patches in `patches/`.
5. Builds the **LiquidGlass** shell theme layer from `theme/`: MacTahoe plus a few details such as Inter, a red "today" in the calendar, green switches and the dock gap.
6. Loads the glass, dock, animation and corner settings from `settings/dconf.ini`, and sets up Blur my Shell for the overview, app folders and terminal.
7. Starts `liquidglass-scheme`, a small user service that follows the Dark Style switch.
8. Creates the app folders and the terminal profile (optional).

## Tweaking

| I want to… | Do this |
|---|---|
| Change glass strength per mode | Edit `LG_PROFILE` in `~/.local/bin/liquidglass-scheme`, then run `systemctl --user restart liquidglass-scheme` |
| Glass on the app icons too | Extension Manager → Liquid Glass → Glass icons. `clear`, `tinted` and `mono` looks are available; set the colour to `auto` to keep each app's own colours (added by this repo's patch) |
| Save battery | Turn off the top bar glass in Liquid Glass settings. It accounts for most of the idle cost (measured on an RTX 4060: about 2 W) |
| Re-sort app folders | `python3 scripts/app-folders.py` (keeps the apps you dragged out) |
| Change the theme layer | Edit `theme/build.py` or `theme/gnome-shell.src.css`, then `python3 theme/build.py --reload` |
| Clock, animation speed | Extension Manager → Just Perfection |

## Patches to Liquid Glass

Each patch is small, re-runnable and keeps the original file as `*.orig`:
- `per-app-icon-colour.py`: with `icon-style-color = auto`, each tinted glass icon uses its own app's main colour, not one colour for all.
- `original-colours-on-glass.py`: with `auto`, glass icons keep the icon's original colours: stained glass in the clear look, the original icon under glass light in the tinted look.
- `light-glass-in-app-grid.py`: the app grid and folders get a lighter version of the clear glass, without live refraction, so opening the app grid stays smooth with about 100 icons.
- `app-grid-tuner-centre-folders.py`: applied only if you use App Grid Tuner. It makes the folder scrollbar float over the content so the apps stay centred.

## Known limits

- GNOME can't blur behind pop-up menus with theme CSS alone; the glass on menus comes from the Liquid Glass extension.
- The glass is a shader approximation of Apple's Liquid Glass, not identical.
- After a Liquid Glass update, re-run the patches: `python3 patches/<name>.py`.

## Credits

- [MacTahoe GTK theme](https://github.com/vinceliuice/MacTahoe-gtk-theme) by vinceliuice (MIT), downloaded at install time.
- [Liquid Glass](https://github.com/ryohsuke1231/liquid-glass) GNOME extension by ryohsuke1231 (MIT), downloaded at install time.
- Blur my Shell, Just Perfection, Burn My Windows, Compiz alike Magic Lamp, Rounded Window Corners Reborn and Dash to Dock, by their authors, installed from extensions.gnome.org.

This is an unofficial fan project, not affiliated with Apple Inc.

## License

MIT for the files in this repo (see `LICENSE`). Upstream projects keep their own licenses.
