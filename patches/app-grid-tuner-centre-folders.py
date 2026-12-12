#!/usr/bin/env python3
"""App Grid Tuner: keep folder contents centred.
It sets the folder's vertical scrollbar to AUTOMATIC, and a visible scrollbar
takes width on the right, pushing the apps left. Make it an overlay scrollbar
(floats over the content, takes no space). Idempotent; re-run after updates."""
import os, sys
F = os.path.expanduser('~/.local/share/gnome-shell/extensions/app-grid-tuner@m-lab/extension.js')
s = open(F).read()
if 'LG-PATCH centre-folders' in s:
    sys.exit('already patched')
old = """              if (scrollView.set_policy) {
                scrollView.set_policy(St.PolicyType.NEVER, St.PolicyType.AUTOMATIC);
              }"""
new = """              if (scrollView.set_policy) {
                scrollView.set_policy(St.PolicyType.NEVER, St.PolicyType.AUTOMATIC);
              }
              // LG-PATCH centre-folders: scrollbar floats over the grid instead of taking width on the right
              if ('overlay_scrollbars' in scrollView)
                scrollView.overlay_scrollbars = true;"""
assert s.count(old) == 1, 'pattern not found'
if not os.path.exists(F + '.orig'):
    open(F + '.orig', 'w').write(s)
open(F, 'w').write(s.replace(old, new)); print('patched', F)
