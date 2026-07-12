#!/usr/bin/env python3
"""Grain-structure hero for Uncle-Becky/Uncle-Becky.

Weld metal solidifies into Voronoi cells. The hero draws that fact:
a dark radiographic field, grain boundaries crystallizing in,
a single seam tracing through, one line of type.
"""
import numpy as np
from scipy.spatial import Voronoi

RNG = np.random.default_rng(2716)  # seed chosen once, kept forever
W, H = 1000, 420

# --- seed points: denser near the horizontal seam (y = 210), sparse above/below,
# the way grain nucleates along the weld line and coarsens away from it.
def seeds():
    pts = []
    # fine grain along the seam
    n_fine = 46
    xs = RNG.uniform(-60, W + 60, n_fine)
    ys = 210 + RNG.normal(0, 34, n_fine)
    pts += list(zip(xs, ys))
    # coarse grain in the parent metal
    n_coarse = 34
    xs = RNG.uniform(-80, W + 80, n_coarse)
    ys = RNG.uniform(-60, H + 60, n_coarse)
    pts += list(zip(xs, ys))
    return np.array(pts)

pts = seeds()
vor = Voronoi(pts)

# --- collect finite ridge segments clipped loosely to canvas
segs = []
for (p1, p2), (v1, v2) in zip(vor.ridge_points, vor.ridge_vertices):
    if v1 == -1 or v2 == -1:
        continue
    a, b = vor.vertices[v1], vor.vertices[v2]
    # keep segments that touch the canvas neighborhood
    if max(a[0], b[0]) < -40 or min(a[0], b[0]) > W + 40:
        continue
    if max(a[1], b[1]) < -40 or min(a[1], b[1]) > H + 40:
        continue
    segs.append((a, b))

def dist_to_seam(a, b):
    my = (a[1] + b[1]) / 2
    return abs(my - 210)

# stagger: grains nucleate at the seam first, coarsen outward
segs.sort(key=lambda s: dist_to_seam(*s))

def emit(dark=True):
    if dark:
        bg      = "#0B1017"   # film base
        grain_a = "#3B4654"   # steel, dim
        grain_b = "#59impossible"
        grain_b = "#5A6B7E"   # steel, lit
        seam    = "#E4D6A4"   # the one warm thing
        ink     = "#C9D1D9"
        faint   = "#8B96A5"
    else:
        bg      = "#F2F1ED"
        grain_a = "#C4C8CE"
        grain_b = "#9AA3AE"
        seam    = "#8A6D1F"
        ink     = "#1C2128"
        faint   = "#57606A"

    out = []
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">')
    out.append(f'''<style>
  :root {{ --dur: 1.0 }}
  .g {{ stroke-dasharray: var(--l); stroke-dashoffset: var(--l);
       animation: draw 2.6s cubic-bezier(.4,0,.2,1) forwards; animation-delay: var(--d); }}
  @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
  .seam {{ stroke-dasharray: 1120; stroke-dashoffset: 1120;
          animation: draw 2.2s cubic-bezier(.55,0,.1,1) 1.9s forwards; }}
  .glow {{ opacity: 0; animation: up 1.4s ease 2.6s forwards; }}
  .t1 {{ opacity: 0; animation: up 1.2s ease 3.4s forwards; }}
  .t2 {{ opacity: 0; animation: up 1.2s ease 3.9s forwards; }}
  .t3 {{ opacity: 0; animation: up 1.2s ease 4.5s forwards; }}
  .tick {{ animation: pulse 5s ease-in-out 5s infinite; transform-origin: center; }}
  @keyframes up {{ to {{ opacity: 1; }} }}
  @keyframes pulse {{ 0%,100% {{ opacity:.25 }} 50% {{ opacity:.9 }} }}
  @media (prefers-reduced-motion: reduce) {{
    .g,.seam {{ animation: none; stroke-dashoffset: 0; }}
    .glow,.t1,.t2,.t3 {{ animation: none; opacity: 1; }}
    .tick {{ animation: none; opacity: .5; }}
  }}
</style>''')
    out.append(f'<rect width="{W}" height="{H}" fill="{bg}"/>')

    # subtle film scratches / register marks
    out.append(f'<g stroke="{grain_a}" stroke-width="1" opacity="0.35">')
    out.append(f'<line x1="24" y1="36" x2="44" y2="36"/><line x1="34" y1="26" x2="34" y2="46"/>')
    out.append(f'<line x1="{W-44}" y1="{H-36}" x2="{W-24}" y2="{H-36}"/><line x1="{W-34}" y1="{H-46}" x2="{W-34}" y2="{H-26}"/>')
    out.append('</g>')

    # grain boundaries
    out.append('<g fill="none" stroke-linecap="round">')
    n = len(segs)
    for i, (a, b) in enumerate(segs):
        L = float(np.hypot(b[0]-a[0], b[1]-a[1]))
        d = dist_to_seam(a, b)
        delay = 0.15 + (d / 240.0) * 2.2 + RNG.uniform(0, 0.25)
        near = max(0.0, 1.0 - d / 200.0)
        col = grain_b if near > 0.45 else grain_a
        wgt = 1.4 if near > 0.45 else 1.0
        op  = 0.85 if near > 0.45 else 0.55
        out.append(
            f'<path class="g" style="--l:{L:.0f};--d:{delay:.2f}s" '
            f'd="M{a[0]:.1f},{a[1]:.1f} L{b[0]:.1f},{b[1]:.1f}" '
            f'stroke="{col}" stroke-width="{wgt}" opacity="{op:.2f}"/>')
    out.append('</g>')

    # the seam — one continuous slightly-irregular pass, left to right
    xs = np.linspace(-30, W + 30, 28)
    ys = 210 + np.cumsum(RNG.normal(0, 2.4, 28))
    ys -= (ys.mean() - 210)
    dpath = "M" + " L".join(f"{x:.0f},{y:.1f}" for x, y in zip(xs, ys))
    out.append(f'<path class="glow" d="{dpath}" fill="none" stroke="{seam}" stroke-width="7" opacity="0.14" stroke-linecap="round"/>')
    out.append(f'<path class="seam" d="{dpath}" fill="none" stroke="{seam}" stroke-width="1.8" stroke-linecap="round"/>')

    # type
    out.append(f'<text class="t1" x="72" y="118" fill="{ink}" font-size="30" letter-spacing="10">UNCLE.BECKY</text>')
    out.append(f'<text class="t2" x="72" y="148" fill="{faint}" font-size="13" letter-spacing="3">here for the long silences and the short truths</text>')
    # annotation, radiograph-style, lower right
    out.append(f'<g class="t3" fill="{faint}" font-size="11" letter-spacing="2">')
    out.append(f'<text x="72" y="{H-52}">GRAIN, SOLIDIFIED</text>')
    out.append(f'<text x="72" y="{H-34}" opacity="0.8">weld metal crystallizes in voronoi cells — so does the work</text>')
    out.append(f'<text x="{W-72}" y="{H-34}" text-anchor="end">darco, texas</text>')
    out.append('</g>')
    # live tick on the seam end — the instrument is still on
    out.append(f'<circle class="tick" cx="{W-40}" cy="{ys[-2]:.0f}" r="3.5" fill="{seam}"/>')
    out.append('</svg>')
    return "\n".join(out)

open("/home/claude/profile/assets/hero-dark.svg", "w").write(emit(dark=True))
open("/home/claude/profile/assets/hero-light.svg", "w").write(emit(dark=False))
print("segments:", len(segs))
print("written: hero-dark.svg, hero-light.svg")
