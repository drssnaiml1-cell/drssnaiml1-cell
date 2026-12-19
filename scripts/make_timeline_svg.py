"""Draws assets/timeline.svg, the animated 2026 milestones, on the same background as assets/header.svg."""
import re
import sys

W, H, Y = 1200, 350, 150
MILESTONES = [("11 Nov", ["AlgoLang 1.0"]), ("19 Nov", ["AlgoLang 1.4 AlgoOnto", "Enterprise AI Curriculum"]), ("25 Nov", ["AI Scientist Programme"]),
              ("02 Dec", ["SFHEP-2026 Framework"]), ("06 Dec", ["30-Day Algo Trading"]), ("15 Dec", ["AlgoLang 1.5 AlgoVision"])]
hdr = open("assets/header.svg").read()
BG = re.search(r'<linearGradient id="bg".*?</linearGradient>', hdr)[0]
GRID = re.search(r'<pattern id="grid".*?</pattern>', hdr)[0]
F = '"Segoe UI",Helvetica,Arial,sans-serif'
label = "; ".join(f"{d}: {' and '.join(t)}" for d, t in MILESTONES)
o = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Open-source milestones, 2026. {label}">
<defs>{BG}{GRID}<linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1E3A6E"/><stop offset="1" stop-color="#B8932E"/></linearGradient>
<clipPath id="k"><rect width="{W}" height="{H}" rx="18"/></clipPath><filter id="sd" x="-10%" y="-20%" width="120%" height="150%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0B1F3A" flood-opacity=".10"/></filter></defs>
<style>
.h{{font:700 13px {F};fill:#A8811C;letter-spacing:4px}}.d{{font:800 19px {F};fill:#9C7A1E}}.t{{font:600 13.5px {F};fill:#0B1F3A}}
.up{{animation:up .8s cubic-bezier(.2,.8,.2,1) backwards}}@keyframes up{{from{{opacity:0;transform:translateY(18px)}}to{{opacity:1;transform:none}}}}
.ln{{stroke-dasharray:1120;animation:ln 2.4s ease-out backwards}}@keyframes ln{{from{{stroke-dashoffset:1120}}to{{stroke-dashoffset:0}}}}
.rp{{animation:rp 9s ease-out infinite backwards}}@keyframes rp{{0%{{r:9px;opacity:.7}}14%,100%{{r:24px;opacity:0}}}}
.ev{{animation:ev 9s linear infinite}}@keyframes ev{{from{{transform:translateX(0)}}to{{transform:translateX(1120px)}}}}
.bd{{animation:bd 4s ease-in-out infinite}}@keyframes bd{{0%,100%{{stroke-opacity:.35}}50%{{stroke-opacity:1}}}}
.w1{{animation:wv 9s ease-in-out infinite}}.w2{{animation:wv 13s ease-in-out infinite reverse}}@keyframes wv{{0%,100%{{transform:translateX(0)}}50%{{transform:translateX(-60px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.rp{{opacity:0}}}}
</style>
<g clip-path="url(#k)"><rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>
<g transform="translate(0 {H - 300})"><path class="w2" d="M-100 262 C 100 232, 300 292, 500 262 S 900 232, 1100 262 S 1300 292, 1400 262 V300 H-100 Z" fill="#B8932E" fill-opacity=".10"/>
<path class="w1" d="M-100 272 C 150 247, 350 297, 600 272 S 1000 252, 1300 274 V300 H-100 Z" fill="#B8932E" fill-opacity=".22"/></g></g>
<text x="{W / 2}" y="46" text-anchor="middle" class="h">OPEN-SOURCE MILESTONES, 2026</text>
<path d="M40 {Y} H1160" stroke="#B8932E" stroke-opacity=".2" stroke-width="4" stroke-linecap="round"/>
<path class="ln" d="M40 {Y} L1160 {Y + .01}" stroke="url(#g)" stroke-width="4" stroke-linecap="round" fill="none"/>
<circle class="ev" cx="40" cy="{Y}" r="5" fill="#2FAAE1"/>''']
cw, gap = 180, 10
x0 = (W - 6 * cw - 5 * gap) / 2
for i, (d, ts) in enumerate(MILESTONES):
    x, cx = x0 + i * (cw + gap), x0 + i * (cw + gap) + cw / 2
    o.append(f'<circle class="rp" style="animation-delay:{(cx - 40) / 1120 * 9:.2f}s" cx="{cx}" cy="{Y}" r="9" fill="none" stroke="#B8932E" stroke-width="2" opacity="0"/>'
             f'<g class="up" style="animation-delay:{.3 + i * .3:.1f}s"><text x="{cx}" y="{Y - 28}" text-anchor="middle" class="d">{d}</text>'
             f'<circle cx="{cx}" cy="{Y}" r="9" fill="#FFFFFF" stroke="#A8811C" stroke-width="3"/><path d="M{cx} {Y + 12} V{Y + 36}" stroke="#B8932E" stroke-width="1.5" stroke-dasharray="3 4"/>')
    for j, t in enumerate(ts):
        y = Y + 36 + j * 48
        o.append(f'<rect x="{x}" y="{y}" width="{cw}" height="40" rx="10" fill="#FFFFFF" filter="url(#sd)"/>'
                 f'<rect class="bd" style="animation-delay:{i * .6:.1f}s" x="{x}" y="{y}" width="{cw}" height="40" rx="10" fill="none" stroke="#B8932E" stroke-width="1.4"/>'
                 f'<text x="{cx}" y="{y + 25}" text-anchor="middle" class="t">{t}</text>')
    o.append('</g>')
o.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="#B8932E" stroke-opacity=".35"/></svg>')
open(sys.argv[1] if len(sys.argv) > 1 else "assets/timeline.svg", "w").write("\n".join(o))

# AlgoProfessor letterhead style: 3D blocks on cards and badges (scripts/letterhead_style.py)
import os as _os  # noqa: E402
import sys as _sys  # noqa: E402

_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from letterhead_style import restyle_dir  # noqa: E402

restyle_dir(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "assets"), keep_colours=True)
