#!/usr/bin/env python3
"""iOS-style app folders that sort apps automatically.

Each folder lists desktop *categories*, so GNOME files new apps into it by
itself. An app that would land in several folders is kept only in the
highest-priority one (others get it in `excluded-apps`). Drag an app out of a
folder in the app grid and GNOME adds it to that folder's excluded-apps, so it
stays out. Re-run this script any time to re-sort (keeps your drag-outs).
Undo: dconf reset -f /org/gnome/desktop/app-folders/"""
import os, glob, configparser, subprocess, ast

# (id, name, categories, explicit apps) in PRIORITY order
FOLDERS = [
  ('ai',            'AI',            [], ['chatgpt.desktop', 'com.anthropic.Claude.desktop',
                                          'gemini-desktop_gemini-desktop.desktop',
                                          'neural0x-google-ai-studio_neural0x-google-ai-studio.desktop',
                                          'ai.opencode.desktop.desktop']),
  ('social',        'Social',        ['Chat', 'InstantMessaging', 'Email'],
                                     ['whatsapp-desktop-linux_whatsapp-desktop-linux.desktop']),
  ('games',         'Games',         ['Game'], []),
  ('entertainment', 'Entertainment', ['AudioVideo', 'Audio', 'Video'], []),
  ('productivity',  'Productivity',  ['Office'], []),
  ('creativity',    'Creativity',    ['Graphics'], []),
  ('developer',     'Developer',     ['Development'], []),
  ('internet',      'Internet',      ['Network', 'WebBrowser'], []),
  ('system',        'System',        ['System', 'Settings'], []),
  ('utilities',     'Utilities',     ['Utility'], []),
]
BASE = '/org/gnome/desktop/app-folders'
DIRS = [os.path.expanduser('~/.local/share/applications'), '/usr/share/applications',
        '/var/lib/snapd/desktop/applications', '/var/lib/flatpak/exports/share/applications',
        os.path.expanduser('~/.local/share/flatpak/exports/share/applications')]

def dread(key):
    out = subprocess.run(['dconf', 'read', key], capture_output=True, text=True).stdout.strip()
    return ast.literal_eval(out.replace('@as ', '')) if out else None

def dwrite(key, val):
    subprocess.run(['dconf', 'write', key, val if isinstance(val, str) else repr(val)], check=True)

apps = {}
for d in DIRS:
    for f in sorted(glob.glob(d + '/*.desktop')):
        i = os.path.basename(f)
        if i in apps: continue
        c = configparser.RawConfigParser(strict=False, interpolation=None)
        try: c.read(f, encoding='utf-8')
        except Exception: continue
        e = c['Desktop Entry'] if 'Desktop Entry' in c else {}
        if e.get('Type') != 'Application' or e.get('NoDisplay', '').lower() == 'true': continue
        apps[i] = set(x for x in e.get('Categories', '').split(';') if x)

placed = {}
for fid, name, cats, explicit in FOLDERS:
    for a, acats in apps.items():
        if a in placed: continue
        if a in explicit or acats & set(cats):
            placed[a] = fid

for fid, name, cats, explicit in FOLDERS:
    p = f'{BASE}/folders/{fid}/'
    user_out = set(dread(p + 'excluded-apps') or [])            # keep earlier drag-outs
    matches = [a for a, ac in apps.items() if a in explicit or ac & set(cats)]
    excl = sorted(user_out | {a for a in matches if placed.get(a) != fid})
    dwrite(p + 'name', repr(name))
    dwrite(p + 'translate', 'false')
    dwrite(p + 'categories', repr(cats) if cats else '@as []')
    dwrite(p + 'apps', repr(explicit) if explicit else '@as []')
    dwrite(p + 'excluded-apps', repr(excl) if excl else '@as []')
    print(f'{name:14} {sum(1 for v in placed.values() if v == fid):3d} apps')

dwrite(BASE + '/folder-children', repr([f[0] for f in FOLDERS]))
print('outside folders:', sorted(set(apps) - set(placed)) or 'none')
