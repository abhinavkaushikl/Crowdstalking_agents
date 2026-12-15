#!/usr/bin/env python3
"""Schematic map of the detector's 4x4 grid over Frankfurt, with the three case-study
incidents placed at their real coordinates (cases/*/report.md). No basemap: it is the
detector's own geometry (LAT 50.015-50.19, LON 8.473-8.8, ARCHITECTURE.md) projected
equirectangularly. Run `python3 make_map.py [outdir]`."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgtext import Font, GlyphSheet
from make_banner import DARK, LIGHT, FONT_FILES

LAT0, LAT1, LON0, LON1 = 50.015, 50.19, 8.473, 8.8
KX = math.cos(math.radians((LAT0 + LAT1) / 2)) * 111.32
KY = 110.57
S = 24.0  # px per km
PAD = 34
GW, GH = (LON1 - LON0) * KX * S, (LAT1 - LAT0) * KY * S
W, H = int(GW + 2 * PAD), int(GH + 2 * PAD + 30)

# (label, lat, lon, radius km or None, kind, side)
POINTS = [
    ("concert_panic", 50.1233, 8.6615, 0.8, "panic", "left"),
    ("riot", 50.1169, 8.7176, 1.9, "panic", "above"),
    ("mass_dispersal", 50.0671, 8.6706, None, "crush", "right"),
]
CENTER = ("Frankfurt center", 50.1109, 8.6821)


def xy(lat, lon):
    return PAD + (lon - LON0) * KX * S, PAD + (LAT1 - lat) * KY * S


def build(p, mode):
    gs = GlyphSheet()
    f = {k: Font(v, f"m-{mode}-{k}") for k, v in FONT_FILES.items()}
    col = {"panic": p["red"], "crush": "#ffd60a" if mode == "dark" else "#b58900"}
    o = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img" aria-label="The detector grid over Frankfurt with three case-study incidents">']
    o.append(f'<rect width="{W}" height="{H}" rx="12" fill="{p["bg0"]}"/><rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="none" stroke="{p["line"]}"/>')
    # cells
    cw, ch = GW / 4, GH / 4
    for i in range(4):
        for j in range(4):
            o.append(f'<rect x="{PAD+j*cw:.1f}" y="{PAD+i*ch:.1f}" width="{cw:.1f}" height="{ch:.1f}" fill="{p["bg1"] if (i+j)%2==0 else p["bg0"]}" stroke="{p["grid"]}" stroke-width="1.2"/>')
    # city centre
    cx, cy = xy(CENTER[1], CENTER[2])
    o.append(f'<path d="M {cx-5:.1f} {cy:.1f} H {cx+5:.1f} M {cx:.1f} {cy-5:.1f} V {cy+5:.1f}" stroke="{p["muted"]}" stroke-width="1.4"/>')
    t, _ = gs.text(f["mono"], CENTER[0], 10, cx - 8, cy + 16, anchor="end", attrs=f'fill="{p["muted"]}"')
    o.append(t)
    for name, lat, lon, r, kind, side in POINTS:
        x, y = xy(lat, lon)
        c = col[kind]
        if r:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*S:.1f}" fill="{c}" fill-opacity="0.16" stroke="{c}" stroke-width="1.4"/>')
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{c}"/>')
        dx = -((r or 0) * S + 10) if side == "left" else ((r or 0) * S + 10)
        ly, anc = y - 2, ("end" if side == "left" else "start")
        if side == "above":
            dx, ly, anc = 0, y - (r or 0) * S - 26, "middle"
        t, _ = gs.text(f["mono_b"], name, 11.5, x + dx, ly, anchor=anc, attrs=f'fill="{p["title"]}"')
        o.append(t)
        kindtxt = "panic_outward" if kind == "panic" else "crush_inward"
        sub = f"{kindtxt}, {r} km" if r else kindtxt
        t, _ = gs.text(f["mono"], sub, 10, x + dx, ly + 14, anchor=anc, attrs=f'fill="{p["sub"]}"')
        o.append(t)
    t, _ = gs.text(f["mono"], "Frankfurt, 4x4 detector grid (about 23 km by 19 km). Schematic, no basemap.", 11, PAD, H - 12, attrs=f'fill="{p["muted"]}"')
    o.append(t)
    o.insert(1, f"<defs>{gs.defs_xml()}</defs>")
    o.append("</svg>")
    return "".join(o)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for mode, p in (("dark", DARK), ("light", LIGHT)):
        open(os.path.join(out, f"map-{mode}.svg"), "w").write(build(p, mode))
        print("map", mode, W, H)
