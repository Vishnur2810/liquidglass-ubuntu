#!/usr/bin/env python3
"""Liquid Glass: cheaper glass icons in the app grid and its folders.
The clear look normally gives every icon live refracting glass (reads and bends
what is behind each icon), which lags with ~100 icons. With this patch, icons
in the app grid/folders use the look's light-added glass instead (rim light,
frost, white symbol; no backdrop reads). Dock and launcher keep the full glass.
Idempotent; re-run after updates."""
import os, sys
F = os.path.expanduser('~/.local/share/gnome-shell/extensions/liquid-glass@thinkingcoding1231.gmail.com/dist/iconStyle/iconStyler.js')
s = open(F).read()
if 'LG-PATCH light-grid' in s:
    sys.exit('already patched')
old = """        const clear = this._settings.get_string('icon-style-mode') === 'clear';
        let pipeline;"""
new = """        // LG-PATCH light-grid: live refracting glass only outside the app grid (dock, launcher)
        const clear = this._settings.get_string('icon-style-mode') === 'clear' && styled.surface !== 'app-grid';
        let pipeline;"""
assert s.count(old) == 1, 'pattern not found'
open(F, 'w').write(s.replace(old, new)); print('patched', F)
