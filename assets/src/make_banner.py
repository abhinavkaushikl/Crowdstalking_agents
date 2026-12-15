#!/usr/bin/env python3
"""Builds banner-dark.svg / banner-light.svg for the Crowdstalking_agents README.

Shows the real data flow from CLAUDE.md / ARCHITECTURE.md: simulated devices on
the detector's fixed 4x4 grid, one cell flagged panic_outward after the
3-tick persistence filter, crowd_risk.json forking to the Citizen.AI map panel
(manual) and the poller's agent pipeline (context agent, social media hunter),
with the dispatch stage drawn dashed because it is planned, not built
(PROGRESS.md, Phase C). Everything converges on the hard rule: every outward
action is mocked.

Palette comes from the app itself (map-app/public/style.css): graphite
#0b0b0d, the iOS blue accent #0a84ff, and the live overlay's red = panic.
Type: Inter + Geist Mono.

Run `python3 make_banner.py [outdir]` to regenerate.
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgtext import Font, GlyphSheet

W, H = 1200, 320

FS = os.environ.get(
    "FONTSOURCE_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "node_modules", "@fontsource"),
)
FONT_FILES = {
    "display": f"{FS}/inter/files/inter-latin-700-normal.woff2",
    "body": f"{FS}/inter/files/inter-latin-400-normal.woff2",
    "mono": f"{FS}/geist-mono/files/geist-mono-latin-400-normal.woff2",
    "mono_b": f"{FS}/geist-mono/files/geist-mono-latin-600-normal.woff2",
}

DARK = dict(
    bg0="#0b0b0d", bg1="#15151a", grid="rgba(255,255,255,0.14)",
    title="#f5f5f7", sub="#a1a1aa", muted="#6e6e76",
    blue="#0a84ff", red="#ff453a", dot="#8e8e93", cell_fill="rgba(255,69,58,0.16)",
    node_fill="#0b0b0d", node_stroke="rgba(255,255,255,0.22)", line="rgba(255,255,255,0.14)",
)
LIGHT = dict(
    bg0="#f5f5f7", bg1="#ffffff", grid="rgba(0,0,0,0.16)",
    title="#1d1d1f", sub="#515154", muted="#86868b",
    blue="#0071e3", red="#d70015", dot="#8e8e93", cell_fill="rgba(215,0,21,0.10)",
    node_fill="#ffffff", node_stroke="rgba(0,0,0,0.22)", line="rgba(0,0,0,0.16)",
)

# grid: the detector's real 4x4 layout
GX, GY, CELL = 44, 108, 42
FLAG_CELL = (1, 2)  # row, col

DETECT = (330, 192)
FLAGFILE = (452, 192)
LANE_X0 = 560
TOP_Y, BOT_Y = 138, 266
PANEL = (720, TOP_Y)
CTX = (640, BOT_Y)
HUNT = (790, BOT_Y)
DISP = (940, BOT_Y)
OUT = (1110, 202)

T = 9.6
T_SIM, T_FLAG, T_DET, T_FILE, T_FORK, T_LANES, T_OUT, T_HOLD, T_FADE = 0.3, 2.2, 3.0, 3.8, 4.4, 6.0, 7.0, 8.4, 9.1


def pct(t):
    return f"{(t / T) * 100:.2f}%"


def _n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def build(p, mode):
    gs = GlyphSheet()
    f = {k: Font(v, f"{mode}-{k}") for k, v in FONT_FILES.items()}
    kf = []
    cnt = [0]

    def flash(t_on, quick=False):
        cnt[0] += 1
        name = f"fl-{mode}-{cnt[0]}"
        a = pct(t_on)
        if quick:
            kf.append(f"@keyframes {name} {{0%,{a} {{ opacity:0; }} {pct(t_on+0.5)} {{ opacity:1; }} 100% {{ opacity:0; }} }}")
        else:
            kf.append(
                f"@keyframes {name} {{0%,{a} {{ opacity:0; }} {pct(t_on+0.3)} {{ opacity:1; }} "
                f"{pct(T_HOLD)} {{ opacity:1; }} {pct(T_FADE)},100% {{ opacity:0; }} }}"
            )
        return f"animation: {name} {T}s linear infinite;"

    def grow(d, start, end, color, width=2.4, dashed=False):
        cnt[0] += 1
        name = f"gr-{mode}-{cnt[0]}"
        kf.append(
            f"@keyframes {name} {{0%,{pct(start)} {{ opacity:0; stroke-dashoffset:100; }} "
            f"{pct(end)} {{ opacity:1; stroke-dashoffset:0; }} {pct(T_HOLD)} {{ opacity:1; stroke-dashoffset:0; }} "
            f"{pct(T_FADE)},100% {{ opacity:0; stroke-dashoffset:0; }} }}"
        )
        if dashed:
            kf[-1] = (
                f"@keyframes {name} {{0%,{pct(start)} {{ opacity:0; }} {pct(end)} {{ opacity:1; }} "
                f"{pct(T_HOLD)} {{ opacity:1; }} {pct(T_FADE)},100% {{ opacity:0; }} }}"
            )
            return (
                f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
                f'stroke-dasharray="6 5" style="animation: {name} {T}s linear infinite;"/>'
            )
        return (
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
            f'pathLength="100" stroke-dasharray="100" style="animation: {name} {T}s linear infinite;"/>'
        )

    def label(font, text, size, x, y, fill, anchor="start"):
        g, w = gs.text(f[font], text, size, x, y, anchor=anchor, attrs=f'fill="{fill}"')
        return g, w

    o = [
        f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" role="img" aria-labelledby="t d">'
        f'<title id="t">Crowdstalking_agents</title>'
        f'<desc id="d">Simulated devices on a 4x4 detector grid, one cell flagged as a panic, the flag file '
        f'feeding a map panel and an agent pipeline whose outward actions are all mocked.</desc>'
    ]
    o.append(
        f'<defs><linearGradient id="{mode}-bg" x1="0" y1="0" x2="0.1" y2="1">'
        f'<stop offset="0" stop-color="{p["bg1"]}"/><stop offset="1" stop-color="{p["bg0"]}"/></linearGradient></defs>'
    )
    o.append(f'<rect width="{W}" height="{H}" fill="url(#{mode}-bg)"/>')
    o.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{p["line"]}"/>')

    g, _ = label("display", "Crowdstalking_agents", 30, 44, 50, p["title"])
    o.append(g)
    g, _ = label("body", "Detect crowd panic from device telemetry with plain statistics, then react without touching the real world.", 12.5, 44, 74, p["sub"])
    o.append(g)

    # ---- the 4x4 detector grid with simulated devices
    cs = [f'<rect x="{GX}" y="{GY}" width="{CELL*4}" height="{CELL*4}" fill="none" stroke="{p["grid"]}" stroke-width="1.2"/>']
    for i in range(1, 4):
        cs.append(f'<line x1="{GX+i*CELL}" y1="{GY}" x2="{GX+i*CELL}" y2="{GY+CELL*4}" stroke="{p["grid"]}"/>')
        cs.append(f'<line x1="{GX}" y1="{GY+i*CELL}" x2="{GX+CELL*4}" y2="{GY+i*CELL}" stroke="{p["grid"]}"/>')
    o.append("".join(cs))

    rng = random.Random(11)
    dots = []
    fr, fc = FLAG_CELL
    for r in range(4):
        for c in range(4):
            if (r, c) == FLAG_CELL:
                continue
            for _ in range(rng.randint(4, 7)):
                x = GX + c * CELL + rng.uniform(5, CELL - 5)
                y = GY + r * CELL + rng.uniform(5, CELL - 5)
                col = p["blue"] if rng.random() < 0.55 else p["dot"]
                dots.append(f'<circle cx="{_n(x)}" cy="{_n(y)}" r="2" fill="{col}"/>')
    o.append(f'<g style="{flash(T_SIM)}">{"".join(dots)}</g>')

    # flagged cell: tint, devices running outward from the centre
    cx0, cy0 = GX + fc * CELL, GY + fr * CELL
    mx, my = cx0 + CELL / 2, cy0 + CELL / 2
    run = [f'<rect x="{cx0}" y="{cy0}" width="{CELL}" height="{CELL}" fill="{p["cell_fill"]}" stroke="{p["red"]}" stroke-width="1.6"/>']
    for k in range(8):
        import math
        a = k * math.pi / 4 + 0.3
        x1, y1 = mx + 4 * math.cos(a), my + 4 * math.sin(a)
        x2, y2 = mx + 17 * math.cos(a), my + 17 * math.sin(a)
        run.append(f'<line x1="{_n(x1)}" y1="{_n(y1)}" x2="{_n(x2)}" y2="{_n(y2)}" stroke="{p["red"]}" stroke-width="1.4" stroke-linecap="round"/>')
        run.append(f'<circle cx="{_n(x2)}" cy="{_n(y2)}" r="2.2" fill="{p["red"]}"/>')
    o.append(f'<g style="{flash(T_FLAG)}">{"".join(run)}</g>')
    g, _ = label("mono", "4x4 grid", 10.5, GX, GY - 10, p["muted"])
    o.append(g)
    g, _ = label("mono_b", "panic_outward", 10.5, GX + 4 * CELL, GY - 10, p["red"], "end")
    o.append(g)

    # ---- connectors
    segs = [
        (f"M {GX+4*CELL+10} {DETECT[1]} H {DETECT[0]-10}", 2.9, T_DET, p["blue"], False),
        (f"M {DETECT[0]+10} {DETECT[1]} H {FLAGFILE[0]-10}", T_DET, T_FILE, p["blue"], False),
        (f"M {FLAGFILE[0]+10} {FLAGFILE[1]} L {LANE_X0} {TOP_Y}", T_FILE, T_FORK, p["blue"], False),
        (f"M {FLAGFILE[0]+10} {FLAGFILE[1]} L {LANE_X0} {BOT_Y}", T_FILE, T_FORK, p["blue"], False),
        (f"M {LANE_X0} {TOP_Y} H 1000 L {OUT[0]-26} {OUT[1]}", T_FORK, T_LANES, p["blue"], False),
        (f"M {LANE_X0} {BOT_Y} H {HUNT[0]}", T_FORK, T_LANES, p["blue"], False),
    ]
    base = "".join(
        f'<path d="{d}" fill="none" stroke="{p["line"]}" stroke-width="2"/>' for d, *_ in segs
    ) + (
        f'<path d="M {HUNT[0]} {BOT_Y} H 1000 L {OUT[0]-26} {OUT[1]}" fill="none" stroke="{p["line"]}" stroke-width="2" stroke-dasharray="6 5"/>'
    )
    o.append(base)
    for d, a, b, col, dsh in segs:
        o.append(grow(d, a, b, col))
    o.append(grow(f"M {HUNT[0]} {BOT_Y} H 1000 L {OUT[0]-26} {OUT[1]}", T_LANES, T_OUT, p["muted"], dashed=True))

    def node(pt, r, t_on, dashed=False):
        x, y = pt
        da = ' stroke-dasharray="4 3"' if dashed else ""
        s = f'<circle cx="{x}" cy="{y}" r="{r}" fill="{p["node_fill"]}" stroke="{p["node_stroke"]}" stroke-width="1.3"{da}/>'
        if not dashed:
            s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{p["blue"]}" stroke-width="1.7" style="{flash(t_on)}"/>'
        return s

    o.append(node(DETECT, 9, T_DET))
    g, _ = label("mono_b", "crowd_anomaly_agent", 10.5, DETECT[0], DETECT[1] - 24, p["sub"], "middle")
    o.append(g)
    g, _ = label("mono", "z-score + 3-tick filter", 9.5, DETECT[0], DETECT[1] + 28, p["muted"], "middle")
    o.append(g)

    o.append(node(FLAGFILE, 9, T_FILE))
    g, _ = label("mono_b", "crowd_risk.json", 10.5, FLAGFILE[0], FLAGFILE[1] - 24, p["sub"], "middle")
    o.append(g)

    o.append(node(PANEL, 9, T_LANES))
    g, _ = label("mono_b", "Citizen.AI map panel", 10.5, PANEL[0], PANEL[1] - 22, p["sub"], "middle")
    o.append(g)
    g, _ = label("mono", "human-clicked", 9.5, PANEL[0], PANEL[1] + 26, p["muted"], "middle")
    o.append(g)

    for pt, name, sub in ((CTX, "context agent", "no LLM"), (HUNT, "social media hunter", "Groq + search")):
        o.append(node(pt, 9, T_LANES))
        g, _ = label("mono_b", name, 10.5, pt[0], pt[1] - 22, p["sub"], "middle")
        o.append(g)
        g, _ = label("mono", sub, 9.5, pt[0], pt[1] + 26, p["muted"], "middle")
        o.append(g)

    o.append(node(DISP, 9, T_LANES, dashed=True))
    o.append(f'<g style="{flash(T_LANES, quick=True)}"></g>')
    g, _ = label("mono_b", "dispatch agent", 10.5, DISP[0], DISP[1] - 22, p["muted"], "middle")
    o.append(g)
    g, _ = label("mono", "planned, not built", 9.5, DISP[0], DISP[1] + 26, p["muted"], "middle")
    o.append(g)

    # converge: "no real contact" mark
    ox, oy = OUT
    o.append(
        f'<g style="{flash(T_OUT)}">'
        f'<circle cx="{ox}" cy="{oy}" r="26" fill="none" stroke="{p["blue"]}" stroke-width="3.5"/>'
        f'<line x1="{ox-11}" y1="{oy}" x2="{ox+11}" y2="{oy}" stroke="{p["title"]}" stroke-width="3" stroke-linecap="round"/></g>'
    )
    g, _ = label("mono_b", "every action mocked", 10.5, ox, oy + 46, p["sub"], "middle")
    o.append(g)
    g, _ = label("mono", "no real call, SMS or post", 9.5, ox, oy + 60, p["muted"], "middle")
    o.append(g)

    # legend
    lx, ly = 44, H - 16
    for name, col in (("walking or driving", p["blue"]), ("stationary", p["dot"]), ("flagged as panic", p["red"])):
        o.append(f'<circle cx="{lx}" cy="{ly-4}" r="3.5" fill="{col}"/>')
        g, w = label("mono", name, 10.5, lx + 10, ly, p["muted"])
        o.append(g)
        lx += 10 + w + 22
    g, _ = label("mono", "Python . Node . MapLibre GL . OpenStreetMap . Groq", 10.5, W - 40, ly, p["muted"], "end")
    o.append(g)

    o.insert(1, f"<defs>{gs.defs_xml()}</defs>")
    o.insert(2, "<style>" + "".join(kf) +
             "@media (prefers-reduced-motion: reduce){[style*='animation']{animation:none !important;opacity:1 !important;}}</style>")
    o.append("</svg>")
    return "".join(o)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(out, exist_ok=True)
    for mode, p in (("dark", DARK), ("light", LIGHT)):
        svg = build(p, mode)
        with open(os.path.join(out, f"banner-{mode}.svg"), "w") as fh:
            fh.write(svg)
        print(f"wrote banner-{mode}.svg ({len(svg)} bytes)")
