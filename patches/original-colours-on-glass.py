#!/usr/bin/env python3
"""Patch Liquid Glass so glass icons keep the ORIGINAL colours of each icon.

Needs per-app-icon-colour.py applied first. With icon-style-color = "auto",
each glass icon is the ORIGINAL icon in its own colours on a glass tile,
with only the glass light on top (rim, shine, gloss). No white symbol, no
flat tint. Where the tile is wider than the icon, the app's main colour. Idempotent."""
import os, sys
EXT = os.path.expanduser('~/.local/share/gnome-shell/extensions/liquid-glass@thinkingcoding1231.gmail.com')
FRAG = f'{EXT}/shaders/icon-style.frag'
COL = f'{EXT}/dist/iconStyle/styleColors.js'
STY = f'{EXT}/dist/iconStyle/iconStyler.js'

def patch(path, pairs, marker):
    s = open(path).read()
    if path == FRAG and marker in s and os.path.exists(path + '.orig'):
        s = open(path + '.orig').read()          # re-patch the shader from the original
    elif marker in s:
        print('already patched', path); return
    if not os.path.exists(path + '.orig'):
        open(path + '.orig', 'w').write(s)
    for old, new in pairs:
        assert s.count(old) == 1, f'{os.path.basename(path)}: expected once: {old[:70]!r} (found {s.count(old)})'
        s = s.replace(old, new)
    open(path, 'w').write(s); print('patched', path)

if 'LG-PATCH per-app-colour' not in open(STY).read():
    sys.exit('run per-app-icon-colour.py first')

patch(FRAG, [
    ("uniform float opacity;\n",
     "uniform float opacity;\n// LG-PATCH original-colours: 1 = draw the original icon, glass only on top.\nuniform float own_colors;\n"),
    ("    float inside = step(0.0, uv.x) * step(0.0, uv.y) * step(uv.x, 1.0) * step(uv.y, 1.0);\n    c *= inside;\n",
     """    float inside = step(0.0, uv.x) * step(0.0, uv.y) * step(uv.x, 1.0) * step(uv.y, 1.0);
    c *= inside;

    // LG-PATCH original-colours: the icon in its own colours on the glass tile, and only the glass's light on top
    // (rim, shine from the top, a soft gloss band). Where the tile is wider than the icon, the app's main colour.
    {
        vec3 own = icon.a > 0.0 ? clamp(icon.rgb / icon.a, 0.0, 1.0) : vec3(0.0);
        vec3 tileCol = vec3(tint_r, tint_g, tint_b);
        float cov = coverage(field(m.r));
        vec3 fill = mix(tileCol, own, clamp(icon.a, 0.0, 1.0));
        fill = clamp(fill * (1.0 + 0.35 * sheen * (0.5 - at.y)), 0.0, 1.0);
        vec4 og = vec4(fill, 1.0) * cov;
        og = over(og, plate(field(m.r), gradient(l, r, u, b, 0), vec3(0.0), 0.0));
        float gloss = 0.16 * (1.0 - smoothstep(0.05, 0.55, at.y)) * cov;
        og = over(og, vec4(vec3(gloss), gloss));
        c = mix(c, og * inside, clamp(own_colors, 0.0, 1.0));
    }
"""),
    ("        float cover = max(outerCover, max(firstCover, deeperCover));\n        vec4 g = vec4(glass * cover, cover);\n        g = over(g, vec4(0.0, 0.0, 0.0, symbol_shadow * shadowMask * symbol.a));\n        g = over(g, vec4(symbol.rgb, 1.0) * (symbol.a * m.a));\n",
     """        float cover = max(outerCover, max(firstCover, deeperCover));
        // LG-PATCH original-colours (clear look): see-through glass stained with the icon's own colours. The light
        // the glass adds (rim, glare) is kept on top; the symbol keeps its original colour too.
        vec3 ownC = icon.a > 0.0 ? clamp(icon.rgb / icon.a, 0.0, 1.0) : vec3(tint_r, tint_g, tint_b);
        float ownOn = clamp(own_colors, 0.0, 1.0);
        vec3 lightAdded = max(glass - seen, vec3(0.0));
        vec3 stained = mix(seen, ownC, 0.58 * clamp(icon.a, 0.0, 1.0)) + lightAdded;
        glass = mix(glass, stained, ownOn);
        vec3 symCol = mix(symbol.rgb, ownC, ownOn);
        vec4 g = vec4(glass * cover, cover);
        g = over(g, vec4(0.0, 0.0, 0.0, symbol_shadow * shadowMask * symbol.a));
        g = over(g, vec4(symCol, 1.0) * (symbol.a * m.a));
"""),
], 'LG-PATCH original-colours')

patch(COL, [
    ("        ['edge_shade', colors.edgeShade], ['symbol_shadow', colors.symbolShadow], ['rim_scale', colors.rimScale]];",
     "        ['edge_shade', colors.edgeShade], ['symbol_shadow', colors.symbolShadow], ['rim_scale', colors.rimScale],\n"
     "        ['own_colors', colors.ownColors ?? 0]]; // LG-PATCH original-colours"),
], 'LG-PATCH original-colours')

patch(STY, [
    ("        return iconStyleColors((['mono', 'clear'].includes(mode) ? mode : 'tinted'), tint, s.get_double('icon-style-tint-strength'), s.get_double('icon-style-symbol-opacity'), variant, tuning);",
     "        const out = iconStyleColors((['mono', 'clear'].includes(mode) ? mode : 'tinted'), tint, s.get_double('icon-style-tint-strength'), s.get_double('icon-style-symbol-opacity'), variant, tuning);\n"
     "        out.ownColors = own && ['tinted', 'clear'].includes(mode) ? 1 : 0; // LG-PATCH original-colours\n"
     "        return out;"),
], 'LG-PATCH original-colours')
