#!/usr/bin/env python3
"""Footer: the 4x4 detector grid with one flagged cell and a tagline.
Run `python3 make_footer.py [outdir]`."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgtext import Font, GlyphSheet
from make_banner import DARK, LIGHT, FONT_FILES

W, H = 1200, 200


def build(p, mode):
    gs = GlyphSheet()
    f = {k: Font(v, f"f-{mode}-{k}") for k, v in FONT_FILES.items()}
    o = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img" aria-label="Crowdstalking_agents footer">']
    o.append(f'<defs><linearGradient id="{mode}-fg" x1="0" y1="0" x2="0.1" y2="1"><stop offset="0" stop-color="{p["bg1"]}"/><stop offset="1" stop-color="{p["bg0"]}"/></linearGradient></defs>')
    o.append(f'<rect width="{W}" height="{H}" fill="url(#{mode}-fg)"/><rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="none" stroke="{p["line"]}"/>')
    c, gx, gy = 26, W / 2 - 52, 30
    for i in range(4):
        for j in range(4):
            flag = (i, j) == (1, 2)
            o.append(f'<rect x="{gx+j*c}" y="{gy+i*c}" width="{c}" height="{c}" fill="{p["cell_fill"] if flag else "none"}" stroke="{p["red"] if flag else p["grid"]}" stroke-width="{1.6 if flag else 1}"/>')
    t, _ = gs.text(f["body"], "Detect crowd panic with plain statistics. Every outward action stays mocked.", 14, W / 2, H - 38, anchor="middle", attrs=f'fill="{p["sub"]}"')
    o.append(t)
    t, _ = gs.text(f["display"], "Crowdstalking_agents", 15, W / 2, H - 14, anchor="middle", attrs=f'fill="{p["muted"]}"')
    o.append(t)
    o.insert(1, f"<defs>{gs.defs_xml()}</defs>")
    o.append("</svg>")
    return "".join(o)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for mode, p in (("dark", DARK), ("light", LIGHT)):
        open(os.path.join(out, f"footer-{mode}.svg"), "w").write(build(p, mode))
        print("footer", mode)
