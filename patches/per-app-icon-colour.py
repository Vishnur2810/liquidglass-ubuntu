#!/usr/bin/env python3
"""Patch Liquid Glass so tinted glass icons take EACH APP's own colour.

Upstream tints every glass icon with one colour (accent or icon-style-color).
With this patch, icon-style-color = "auto" makes each icon use the main vivid
colour of its original icon file (sampled once, cached). Any other value keeps
upstream behaviour. Re-run after updating the extension; it is idempotent."""
import os, sys
F = os.path.expanduser('~/.local/share/gnome-shell/extensions/liquid-glass@thinkingcoding1231.gmail.com/dist/iconStyle/iconStyler.js')
s = open(F).read()
if 'LG-PATCH per-app-colour' in s:
    sys.exit('already patched')

def sub(old, new, count=1):
    global s
    assert s.count(old) == count, f'expected {count}x: {old[:60]!r} found {s.count(old)}'
    s = s.replace(old, new)

sub("import GObject from 'gi://GObject';\n",
    "import GObject from 'gi://GObject';\nimport GdkPixbuf from 'gi://GdkPixbuf'; // LG-PATCH per-app-colour\n")

sub("""    _colors() {
        const s = this._settings;
        const accent = s.get_boolean('icon-style-use-accent') ? accentColors() : null;
        const tint = accent ? [accent[0].red / 255, accent[0].green / 255, accent[0].blue / 255]
            : hexToColorArray(s.get_string('icon-style-color'));""",
"""    // LG-PATCH per-app-colour: the main vivid colour of an icon file, 0..1 RGB, cached.
    _iconTint(file) {
        this._tintCache ??= new Map();
        if (!file)
            return null;
        if (this._tintCache.has(file))
            return this._tintCache.get(file);
        let tint = null;
        try {
            const pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(file, 48, 48, true);
            const px = pb.get_pixels(), n = pb.get_n_channels(), rs = pb.get_rowstride();
            let r = 0, g = 0, b = 0, w = 0, mr = 0, mg = 0, mb = 0, mw = 0;
            for (let y = 0; y < pb.get_height(); y++) {
                for (let x = 0; x < pb.get_width(); x++) {
                    const i = y * rs + x * n;
                    const a = n === 4 ? px[i + 3] / 255 : 1;
                    if (a < 0.5)
                        continue;
                    const R = px[i] / 255, G = px[i + 1] / 255, B = px[i + 2] / 255;
                    const mx = Math.max(R, G, B), mn = Math.min(R, G, B);
                    const sat = mx === 0 ? 0 : (mx - mn) / mx;
                    const wt = a * sat * sat * (0.25 + mx);   // favour vivid, bright pixels
                    r += R * wt; g += G * wt; b += B * wt; w += wt;
                    mr += R * a; mg += G * a; mb += B * a; mw += a;
                }
            }
            if (w > 2)
                tint = [r / w, g / w, b / w];
            else if (mw > 0)
                tint = [mr / mw, mg / mw, mb / mw];          // grey icon: keep its grey
            if (tint) {                                       // keep it rich: lift dull or dark colours
                const mx = Math.max(...tint), mn = Math.min(...tint);
                if (mx > 0 && mx < 0.62)
                    tint = tint.map(c => c * 0.62 / mx);
                if (mx - mn > 0.08) {
                    const m = (Math.max(...tint) + Math.min(...tint)) / 2;
                    tint = tint.map(c => Math.min(1, Math.max(0, m + (c - m) * 1.25)));
                }
            }
        } catch (e) {
            tint = null;
        }
        this._tintCache.set(file, tint);
        return tint;
    }

    _colors(icon = null) {
        const s = this._settings;
        const accent = s.get_boolean('icon-style-use-accent') ? accentColors() : null;
        const own = !accent && s.get_string('icon-style-color') === 'auto';
        const tint = accent ? [accent[0].red / 255, accent[0].green / 255, accent[0].blue / 255]
            : own ? (this._iconTint(icon ? this._file(icon) : null) ?? [0.21, 0.52, 0.89])
            : hexToColorArray(s.get_string('icon-style-color'));""")

sub("effect.prepare(pipeline.copy(), textures, this._colors(), backdrop);",
    "effect.prepare(pipeline.copy(), textures, this._colors(icon), backdrop);")

sub("""    _recolorAll() {
        const colors = this._colors();
        for (const styled of this._styled.values())
            styled.effect?.setColors(colors);
    }""",
"""    _recolorAll() {
        for (const [icon, styled] of this._styled)
            styled.effect?.setColors(this._colors(icon));   // LG-PATCH per-app-colour
    }""")

open(F + '.orig', 'w').write(open(F).read()) if not os.path.exists(F + '.orig') else None
open(F, 'w').write(s)
print('patched', F)
