#!/usr/bin/env python3
"""Phase 1: add LiquidGlass pipelines to Blur my Shell v78 and assign them.
Adds three pipelines (keeps every existing one), then points the panel,
dock, app folders and overview at them. Undo: ./uninstall.sh restores your dconf backup."""
import os
from gi.repository import Gio, GLib

EXT = os.path.expanduser('~/.local/share/gnome-shell/extensions/blur-my-shell@aunetx/schemas')
src = Gio.SettingsSchemaSource.new_from_directory(EXT, Gio.SettingsSchemaSource.get_default(), False)
def S(sub=''):
    sid = 'org.gnome.shell.extensions.blur-my-shell' + ('.' + sub if sub else '')
    return Gio.Settings.new_full(src.lookup(sid, False), None, None)

TINT = '(0.071, 0.082, 0.110, 1.0)'   # DESIGN.md tint 18,21,28

def refr(i, **p):
    base = dict(strength=0.9, blur_radius=2.0, edge_size=26.0, rim_width=4.8, falloff=1.4,
                refraction_style=0.35, rgb_fringing=0.35, gloss=0.8, fresnel_angle=-30.0,
                fresnel_width=1.5, fresnel_two_sided=True, specular_strength=0.25,
                edge_shadow=0.45, edge_glow=0.55, tint=0.05, backdrop_zoom=1.04, shadow=0.2)
    base.update(p)
    parts = []
    for k, v in base.items():
        if isinstance(v, bool): parts.append(f"'{k}': <{'true' if v else 'false'}>")
        else: parts.append(f"'{k}': <{float(v)}>")
    parts.append(f"'tint_color': <{TINT}>")
    return f"<{{'type': <'refraction'>, 'id': <'{i}'>, 'params': <{{{', '.join(parts)}}}>}}>"

def lum(i, sat, mult=1.0):
    return (f"<{{'type': <'luminosity'>, 'id': <'{i}'>, 'params': <{{"
            f"'saturation_multiplicator': <{sat}>, 'brightness_multiplicator': <{mult}>}}>}}>")

def kawase(i, r, b):
    return (f"<{{'type': <'dual_kawase_blur'>, 'id': <'{i}'>, 'params': <{{"
            f"'unscaled_radius': <{r}>, 'brightness': <{b}>}}>}}>")

NEW = {
  # .clear: controls (dock, top bar). Barely any blur, strong edge lens, RGB fringe.
  'pipeline_lg_clear': ('LiquidGlass Clear', [lum('lg_clear_lum', 1.3, 0.78), refr('lg_clear_refr')]),
  # .frost: text panels (app folders). Real blur, saturated, slightly bright, softer lens.
  'pipeline_lg_frost': ('LiquidGlass Frost', [kawase('lg_frost_blur', 24, 1.0), lum('lg_frost_lum', 1.6, 1.08),
                         refr('lg_frost_refr', strength=0.5, blur_radius=0.0, edge_size=22.0,
                              rgb_fringing=0.2, tint=0.14, backdrop_zoom=1.0)]),
  # Overview backdrop: wallpaper blurred and dimmed (no lens; it's full screen).
  'pipeline_lg_overview': ('LiquidGlass Overview', [kawase('lg_ov_blur', 40, 0.72), lum('lg_ov_lum', 1.35)]),
}

root = S()
cur = root.get_value('pipelines')
txt = cur.print_(False)[:-1]   # strip only the final '}'
existing = cur.unpack()
NEW = {k: v for k, v in NEW.items() if k not in existing}   # re-runs keep the existing copies
add = ', '.join(f"'{k}': {{'name': <'{n}'>, 'effects': <[{', '.join(e)}]>}}" for k, (n, e) in NEW.items())
if add:
    root.set_value('pipelines', GLib.Variant.parse(cur.get_type(), txt + ', ' + add + '}', None, None))

for sub, pipe in (('panel', 'pipeline_lg_clear'), ('dash-to-dock', 'pipeline_lg_clear'),
                  ('appfolder', 'pipeline_lg_frost'), ('overview', 'pipeline_lg_overview')):
    s = S(sub)
    s.set_string('pipeline', pipe); s.set_string('pipeline-dark', pipe)
    s.set_boolean('pipeline-auto-mode', False)
    s.set_boolean('blur', True)
S('panel').set_int('corner-radius', 0)
# Frosted terminal: blur behind Ptyxis only; every other window stays solid.
a = S('applications'); a.set_boolean('blur', True); a.set_boolean('enable-all', False)
a.set_strv('whitelist', ['org.gnome.Ptyxis']); a.set_string('pipeline', 'pipeline_lg_frost'); a.set_int('corner-radius', 22)
Gio.Settings.sync()
print('pipelines now:', sorted(root.get_value('pipelines').unpack().keys()))
