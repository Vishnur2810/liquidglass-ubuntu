#!/usr/bin/env bash
# Undo ./install.sh: restore the settings and files saved in ~/.liquidglass-backup/<time>/.
# Usage: ./uninstall.sh [BACKUP_DIR] [--dry-run] [--keep-themes]
#   BACKUP_DIR defaults to ~/.liquidglass-backup/latest (the most recent install).
#   Your current files are moved to ~/.liquidglass-backup/pre-uninstall-<time>/, never deleted.
set -euo pipefail

DRY=0; KEEP_THEMES=0; BACKUP=""
for a in "$@"; do
  case "$a" in
    --dry-run) DRY=1 ;;
    --keep-themes) KEEP_THEMES=1 ;;
    -h|--help) sed -n '2,6p' "$0"; exit 0 ;;
    *) BACKUP="$a" ;;
  esac
done
BACKUP="${BACKUP:-$HOME/.liquidglass-backup/latest}"
BACKUP="$(readlink -f "$BACKUP" 2>/dev/null || echo "$BACKUP")"
[ -f "$BACKUP/dconf-org-gnome.ini" ] || { echo "No backup found at $BACKUP (pass the folder: ./uninstall.sh ~/.liquidglass-backup/<time>)" >&2; exit 1; }

EXT_DIR="$HOME/.local/share/gnome-shell/extensions"
LG_UUID=liquid-glass@thinkingcoding1231.gmail.com
ASIDE="$HOME/.liquidglass-backup/pre-uninstall-$(date +%Y%m%d-%H%M%S)"
say() { printf '\033[1;36m==>\033[0m %s\n' "$*"; }
run() { if [ "$DRY" = 1 ]; then printf '   [dry-run] %s\n' "$*"; else "$@"; fi; }
aside() { [ -e "$1" ] || [ -L "$1" ] || return 0; run mkdir -p "$ASIDE/$(dirname "${1#$HOME/}")"; run mv "$1" "$ASIDE/${1#$HOME/}"; }

say "Restoring from $BACKUP$( [ "$DRY" = 1 ] && echo ' (dry run)')"

say "Stopping the light/dark service"
run systemctl --user disable --now liquidglass-scheme.service 2>/dev/null || true
aside "$HOME/.config/systemd/user/liquidglass-scheme.service"
aside "$HOME/.local/bin/liquidglass-scheme"
run systemctl --user daemon-reload

say "Moving LiquidGlass files aside to $ASIDE"
aside "$HOME/.themes/LiquidGlass"
aside "$HOME/.themes/LiquidGlass-Light"
aside "$HOME/.config/burn-my-windows/profiles/liquid-glass.conf"
if [ ! -f "$BACKUP/had-liquid-glass" ]; then aside "$EXT_DIR/$LG_UUID"; fi
if [ "$KEEP_THEMES" = 0 ]; then
  for t in "$HOME"/.themes/MacTahoe-*; do aside "$t"; done
fi

say "Restoring GTK config folders"
for d in .config/gtk-3.0 .config/gtk-4.0; do
  aside "$HOME/$d"
  [ -e "$BACKUP/files/$d" ] && run cp -a "$BACKUP/files/$d" "$HOME/$d"
done

say "Restoring settings (dconf)"
run dconf reset -f /org/gnome/
if [ "$DRY" = 1 ]; then echo "   [dry-run] dconf load /org/gnome/ < $BACKUP/dconf-org-gnome.ini"
else dconf load /org/gnome/ < "$BACKUP/dconf-org-gnome.ini"; fi

say "Done. Log out and back in to finish."
