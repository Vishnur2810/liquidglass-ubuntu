#!/usr/bin/env bash
# LiquidGlass for Ubuntu (GNOME Shell 46-51; built and tested on Ubuntu 26.04 / GNOME 50)
#
# Installs, for YOUR user only (nothing under /usr is changed, no sudo):
#   - MacTahoe GTK + shell theme, Dark and Light   (github.com/vinceliuice/MacTahoe-gtk-theme)
#   - Liquid Glass extension, plus small patches     (github.com/ryohsuke1231/liquid-glass)
#   - the LiquidGlass theme layer, glass/blur/animation settings, a light/dark switch service,
#     auto-sorting app folders and a frosted terminal profile
# Everything is backed up first; ./uninstall.sh puts it back.
#
# Usage: ./install.sh [--dry-run] [--no-folders] [--no-terminal] [--no-extensions]
set -euo pipefail

# Tested upstream versions (pinned so a future upstream change can't break the install)
MACTAHOE_REPO=https://github.com/vinceliuice/MacTahoe-gtk-theme.git
MACTAHOE_COMMIT=1e45e19
LIQUIDGLASS_REPO=https://github.com/ryohsuke1231/liquid-glass.git
LIQUIDGLASS_COMMIT=daece89
LG_UUID=liquid-glass@thinkingcoding1231.gmail.com
EGO_EXTENSIONS=(
  user-theme@gnome-shell-extensions.gcampax.github.com
  blur-my-shell@aunetx
  just-perfection-desktop@just-perfection
  burn-my-windows@schneegans.github.com
  compiz-alike-magic-lamp-effect@hermes83.github.com
  rounded-window-corners@fxgn
)

DRY=0; FOLDERS=1; TERMINAL=1; EXTS=1
for a in "$@"; do
  case "$a" in
    --dry-run) DRY=1 ;;
    --no-folders) FOLDERS=0 ;;
    --no-terminal) TERMINAL=0 ;;
    --no-extensions) EXTS=0 ;;
    -h|--help) sed -n '2,13p' "$0"; exit 0 ;;
    *) echo "Unknown option: $a" >&2; exit 2 ;;
  esac
done

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
EXT_DIR="$HOME/.local/share/gnome-shell/extensions"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP="$HOME/.liquidglass-backup/$STAMP"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

say()  { printf '\033[1;36m==>\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m!!\033[0m %s\n' "$*"; }
run()  { if [ "$DRY" = 1 ]; then printf '   [dry-run] %s\n' "$*"; else "$@"; fi; }

# ---------- 0. checks --------------------------------------------------------
[ "$(id -u)" != 0 ] || { echo "Run this as your normal user, not root/sudo." >&2; exit 1; }
command -v gnome-shell >/dev/null || { echo "GNOME Shell not found." >&2; exit 1; }
SHELL_MAJOR="$(gnome-shell --version | grep -oE '[0-9]+' | head -1)"
if [ "$SHELL_MAJOR" -lt 46 ] || [ "$SHELL_MAJOR" -gt 51 ]; then
  echo "GNOME Shell $SHELL_MAJOR found; Liquid Glass supports 46-51." >&2; exit 1
fi
[ "$SHELL_MAJOR" = 50 ] || warn "Tested on GNOME 50; you have GNOME $SHELL_MAJOR. It should work, but it's untested."

missing=()
for c in git sassc glib-compile-resources xmllint python3 dconf gsettings gnome-extensions; do
  command -v "$c" >/dev/null || missing+=("$c")
done
python3 -c 'import gi' 2>/dev/null || missing+=("python3-gi")
if [ ${#missing[@]} -gt 0 ]; then
  echo "Missing: ${missing[*]}" >&2
  echo "On Ubuntu:  sudo apt install git sassc libglib2.0-dev-bin libxml2-utils python3-gi dconf-cli gnome-shell-extension-prefs" >&2
  exit 1
fi

say "LiquidGlass installer (GNOME $SHELL_MAJOR)$( [ "$DRY" = 1 ] && echo ', DRY RUN: nothing will change')"

# ---------- 1. backup --------------------------------------------------------
say "Backing up your current settings and theme files to $BACKUP"
if [ "$DRY" = 0 ]; then
  mkdir -p "$BACKUP"
  dconf dump /org/gnome/ > "$BACKUP/dconf-org-gnome.ini"
  gsettings get org.gnome.shell enabled-extensions > "$BACKUP/enabled-extensions.txt"
  for d in .config/gtk-3.0 .config/gtk-4.0 .config/burn-my-windows .themes/LiquidGlass .themes/LiquidGlass-Light; do
    [ -e "$HOME/$d" ] && { mkdir -p "$BACKUP/files/$(dirname "$d")"; cp -a "$HOME/$d" "$BACKUP/files/$d"; }
  done
  [ -d "$EXT_DIR/$LG_UUID" ] && echo yes > "$BACKUP/had-liquid-glass" || true
  ln -sfn "$BACKUP" "$HOME/.liquidglass-backup/latest"
fi

# ---------- 2. extensions from extensions.gnome.org ---------------------------
if [ "$EXTS" = 1 ]; then
  say "Installing extensions from extensions.gnome.org (GNOME asks you to confirm each one)"
  for u in "${EGO_EXTENSIONS[@]}"; do
    if gnome-extensions info "$u" >/dev/null 2>&1; then
      echo "   already installed: $u"
    else
      run gdbus call --session --dest org.gnome.Shell.Extensions --object-path /org/gnome/Shell/Extensions \
          --method org.gnome.Shell.Extensions.InstallRemoteExtension "$u" >/dev/null || warn "could not install $u (install it from Extension Manager)"
    fi
    run gnome-extensions enable "$u" 2>/dev/null || true
  done
  # Ubuntu ships Ubuntu Dock; elsewhere use Dash to Dock (same settings)
  if ! gnome-extensions info ubuntu-dock@ubuntu.com >/dev/null 2>&1 && ! gnome-extensions info dash-to-dock@micxgx.gmail.com >/dev/null 2>&1; then
    run gdbus call --session --dest org.gnome.Shell.Extensions --object-path /org/gnome/Shell/Extensions \
        --method org.gnome.Shell.Extensions.InstallRemoteExtension dash-to-dock@micxgx.gmail.com >/dev/null || warn "install Dash to Dock manually"
  fi
  # Compiz windows effect (wobbly) clashes with the window animations
  run gnome-extensions disable compiz-windows-effect@hermes83.github.com 2>/dev/null || true
fi

# ---------- 3. MacTahoe theme (Dark + Light) -----------------------------------
say "Installing MacTahoe theme (Dark + Light) at $MACTAHOE_COMMIT"
run git clone -q "$MACTAHOE_REPO" "$WORK/mactahoe"
run git -C "$WORK/mactahoe" checkout -q "$MACTAHOE_COMMIT"
# its installer needs TERM set, and -l writes the libadwaita (GTK4) css to ~/.config/gtk-4.0
if [ "$DRY" = 1 ]; then echo "   [dry-run] mactahoe install.sh -c dark -c light -o normal -l --round"
else (cd "$WORK/mactahoe" && TERM="${TERM:-xterm-256color}" ./install.sh -c dark -c light -o normal -l --round </dev/null >"$WORK/mactahoe.log" 2>&1) \
     || { tail -20 "$WORK/mactahoe.log"; echo "MacTahoe install failed" >&2; exit 1; }
fi

# ---------- 4. Liquid Glass extension + patches --------------------------------
say "Installing Liquid Glass extension at $LIQUIDGLASS_COMMIT"
run git clone -q "$LIQUIDGLASS_REPO" "$WORK/liquid-glass"
run git -C "$WORK/liquid-glass" checkout -q "$LIQUIDGLASS_COMMIT"
run mkdir -p "$EXT_DIR"
run rm -rf "$EXT_DIR/$LG_UUID"
run cp -a "$WORK/liquid-glass/$LG_UUID" "$EXT_DIR/"
say "Applying patches (per-app icon colour option, lighter app-grid glass)"
for p in per-app-icon-colour original-colours-on-glass light-glass-in-app-grid; do
  run python3 -I "$HERE/patches/$p.py" || warn "patch $p did not apply"
done
run gnome-extensions enable "$LG_UUID" 2>/dev/null || true
if [ "$DRY" = 0 ] && ! gsettings get org.gnome.shell enabled-extensions | grep -q "$LG_UUID"; then
  python3 -I - "$LG_UUID" <<'EOF'
import ast, subprocess, sys
raw = subprocess.check_output(['gsettings', 'get', 'org.gnome.shell', 'enabled-extensions'], text=True).replace('@as ', '')
cur = ast.literal_eval(raw); cur.append(sys.argv[1])
subprocess.run(['gsettings', 'set', 'org.gnome.shell', 'enabled-extensions', str(cur)], check=True)
EOF
fi
# optional: centre folder contents when App Grid Tuner is installed
[ -d "$EXT_DIR/app-grid-tuner@m-lab" ] && run python3 -I "$HERE/patches/app-grid-tuner-centre-folders.py" || true

# ---------- 5. LiquidGlass theme layer + settings -------------------------------
say "Building the LiquidGlass shell theme (dark + light)"
run python3 -I "$HERE/theme/build.py"

say "Applying glass, dock, animation and corner settings"
run dconf load /org/gnome/ < "$HERE/settings/dconf.ini"
run mkdir -p "$HOME/.config/burn-my-windows/profiles"
run cp "$HERE/settings/burn-my-windows-liquid-glass.conf" "$HOME/.config/burn-my-windows/profiles/liquid-glass.conf"
if [ -d "$EXT_DIR/blur-my-shell@aunetx" ] || [ -d /usr/share/gnome-shell/extensions/blur-my-shell@aunetx ]; then
  run python3 -I "$HERE/scripts/blur-my-shell-pipelines.py" || warn "Blur my Shell pipelines not set (is Blur my Shell installed?)"
fi
[ "$DRY" = 1 ] || gsettings set org.gnome.desktop.interface gtk-theme 'MacTahoe-Dark'

# ---------- 6. light/dark switch service ----------------------------------------
say "Installing the light/dark switch service (follows Quick Settings > Dark Style)"
run mkdir -p "$HOME/.local/bin" "$HOME/.config/systemd/user"
run install -m 755 "$HERE/scripts/liquidglass-scheme" "$HOME/.local/bin/liquidglass-scheme"
run install -m 644 "$HERE/systemd/liquidglass-scheme.service" "$HOME/.config/systemd/user/liquidglass-scheme.service"
run systemctl --user daemon-reload
run systemctl --user enable --now liquidglass-scheme.service

# ---------- 7. optional extras --------------------------------------------------
if [ "$FOLDERS" = 1 ]; then
  say "Creating auto-sorting app folders (AI, Social, Games, ...)"
  run python3 -I "$HERE/scripts/app-folders.py"
fi
if [ "$TERMINAL" = 1 ] && command -v ptyxis >/dev/null; then
  say "Adding a frosted 'LiquidGlass' Ptyxis terminal profile"
  if [ "$DRY" = 0 ]; then
    new="$(python3 -c 'import uuid; print(uuid.uuid4().hex)')"
    old="$(dconf read /org/gnome/Ptyxis/default-profile-uuid | tr -d "'")"
    [ -n "$old" ] && dconf dump "/org/gnome/Ptyxis/Profiles/$old/" | dconf load "/org/gnome/Ptyxis/Profiles/$new/"
    dconf write "/org/gnome/Ptyxis/Profiles/$new/label" "'LiquidGlass'"
    dconf write "/org/gnome/Ptyxis/Profiles/$new/opacity" 0.86
    python3 -I - "$new" <<'EOF'
import ast, subprocess, sys
out = subprocess.run(['dconf', 'read', '/org/gnome/Ptyxis/profile-uuids'], capture_output=True, text=True).stdout.strip()
cur = ast.literal_eval(out.replace('@as ', '')) if out else []
cur.append(sys.argv[1])
subprocess.run(['dconf', 'write', '/org/gnome/Ptyxis/profile-uuids', repr(cur)], check=True)
subprocess.run(['dconf', 'write', '/org/gnome/Ptyxis/default-profile-uuid', repr(sys.argv[1])], check=True)
EOF
  else echo "   [dry-run] new Ptyxis profile, opacity 0.86"; fi
fi

say "Done."
echo
echo "   Log out and back in (Wayland can't load new extensions live)."
echo "   Switch light/dark with Quick Settings > Dark Style."
echo "   Undo everything: ./uninstall.sh   (backup: $BACKUP)"
