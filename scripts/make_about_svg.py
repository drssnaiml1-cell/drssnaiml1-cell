"""Draws assets/about.svg, the animated About Me card, on the same cream-and-gold background as assets/header.svg."""
import re
import sys

W, H = 1200, 440
hdr = open("assets/header.svg").read()
BG = re.search(r'<linearGradient id="bg".*?</linearGradient>', hdr)[0]
GRID = re.search(r'<pattern id="grid".*?</pattern>', hdr)[0]
LOGO = hdr[hdr.index('<defs><clipPath id="brainclip"'):hdr.index('<g class="in"><text')]
LOGO_CSS = "\n".join(l for l in hdr.splitlines() if re.match(r"\.l(hl|hr|tx|gw|sw|fl)\{", l))
F = '"Segoe UI",Helvetica,Arial,sans-serif'
ROWS = [("ROLE", "Founder, CEO &amp; Chief Agentic AI Scientist, AlgoProfessor"),
        ("RESEARCH", "Intl. Postdoctoral Co-Supervisor, NYUST &amp; NKUST, Taiwan"),
        ("CREATOR", "AlgoLang  ·  ASTRA AI reference architecture"),
        ("LOCATION", "Hyderabad, India")]
FOCUS = ["Agentic AI", "Trustworthy AI", "Graph ML", "Quantum AI"]
o = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="About Dr S Satyanarayana, Ph.D., PDF (AI), FARSC: Founder, CEO and Chief Agentic AI Scientist of AlgoProfessor. Website: www.algoprofessor.com">
<defs>{BG}{GRID}
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFF" stop-opacity="0"/><stop offset=".5" stop-color="#FFF" stop-opacity=".55"/><stop offset="1" stop-color="#FFF" stop-opacity="0"/></linearGradient>
<clipPath id="k"><rect width="{W}" height="{H}" rx="18"/></clipPath><clipPath id="pill"><rect x="470" y="352" width="330" height="44" rx="22"/></clipPath></defs>
<style>
.n{{font:800 34px {F};fill:#9C7A1E}}.q{{font:700 20px {F};fill:#A8811C}}.k{{font:700 12.5px {F};fill:#A8811C;letter-spacing:2.5px}}
.v{{font:600 18.5px {F};fill:#0B1F3A}}.c{{font:600 15px {F};fill:#1E3A6E}}.w{{font:700 18px {F};fill:#FFFFFF;letter-spacing:.4px}}
.in{{animation:in .9s cubic-bezier(.2,.8,.2,1) backwards}}@keyframes in{{from{{opacity:0;transform:translateX(34px)}}to{{opacity:1;transform:none}}}}
.w1{{animation:wv 9s ease-in-out infinite}}.w2{{animation:wv 13s ease-in-out infinite reverse}}@keyframes wv{{0%,100%{{transform:translateX(0)}}50%{{transform:translateX(-60px)}}}}
.o1,.o2{{transform-origin:205px 205px}}.o1{{animation:sp 26s linear infinite}}.o2{{animation:sp 38s linear infinite reverse}}@keyframes sp{{to{{transform:rotate(360deg)}}}}
.dot{{animation:dt 8s ease-in-out infinite backwards}}@keyframes dt{{0%,30%,100%{{r:4px;fill-opacity:.55}}12%{{r:7px;fill-opacity:1}}}}
.bd{{animation:bd 4s ease-in-out infinite}}@keyframes bd{{0%,100%{{stroke-opacity:.35}}50%{{stroke-opacity:1}}}}
.gl{{animation:gl 4.5s 1.5s ease-in-out infinite backwards}}@keyframes gl{{0%{{transform:translateX(0)}}55%,100%{{transform:translateX(520px)}}}}
.ln{{stroke-dasharray:640;animation:ln 1.6s .3s ease-out backwards}}@keyframes ln{{from{{stroke-dashoffset:640}}to{{stroke-dashoffset:0}}}}
{LOGO_CSS}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#k)"><rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>
<g transform="translate(0 {H - 300})"><path class="w2" d="M-100 262 C 100 232, 300 292, 500 262 S 900 232, 1100 262 S 1300 292, 1400 262 V300 H-100 Z" fill="#B8932E" fill-opacity=".10"/>
<path class="w1" d="M-100 272 C 150 247, 350 297, 600 272 S 1000 252, 1300 274 V300 H-100 Z" fill="#B8932E" fill-opacity=".22"/></g>
<circle cx="205" cy="205" r="152" fill="#FFFFFF" fill-opacity=".7"/>
<g class="o1"><circle cx="205" cy="205" r="152" fill="none" stroke="#B8932E" stroke-opacity=".55" stroke-width="1.5" stroke-dasharray="5 9"/><circle cx="357" cy="205" r="6" fill="#B8932E"/><circle cx="129" cy="73.4" r="5" fill="#2FAAE1"/></g>
<g class="o2"><circle cx="205" cy="205" r="170" fill="none" stroke="#1E3A6E" stroke-opacity=".18"/><circle cx="205" cy="35" r="5" fill="#1E3A6E"/><circle cx="352.2" cy="290" r="4" fill="#C9A227"/></g>
<g transform="translate(79.5 75) scale(1.04)">{LOGO}</g>''']
o.append('<g class="in"><text x="440" y="66" class="n">Dr S Satyanarayana <tspan class="q">Ph.D., PDF (AI), FARSC</tspan></text></g>'
         '<path class="ln" d="M440 86 H1080" stroke="#B8932E" stroke-width="2.5" fill="none"/>')
for i, (k, v) in enumerate(ROWS):
    y = 124 + i * 42
    o.append(f'<g class="in" style="animation-delay:{.25 + i * .18:.2f}s"><circle class="dot" style="animation-delay:{i * 2}s" cx="448" cy="{y - 6}" r="4" fill="#B8932E" fill-opacity=".55"/>'
             f'<text x="470" y="{y - 1}" class="k">{k}</text><text x="590" y="{y}" class="v">{v}</text></g>')
y = 292
o.append(f'<g class="in" style="animation-delay:1s"><circle class="dot" style="animation-delay:6.5s" cx="448" cy="{y + 12}" r="4" fill="#B8932E" fill-opacity=".55"/><text x="470" y="{y + 17}" class="k">FOCUS</text></g>')
x = 590
for i, t in enumerate(FOCUS):
    w = len(t) * 8.4 + 34
    o.append(f'<g class="in" style="animation-delay:{1.1 + i * .14:.2f}s"><rect class="bd" style="animation-delay:{i * .8:.1f}s" x="{x:.0f}" y="{y - 5}" width="{w:.0f}" height="34" rx="17" fill="#FFFFFF" stroke="#B8932E" stroke-width="1.4"/>'
             f'<text x="{x + w / 2:.0f}" y="{y + 17}" text-anchor="middle" class="c">{t}</text></g>')
    x += w + 12
o.append('<g class="in" style="animation-delay:1.6s"><rect x="470" y="352" width="330" height="44" rx="22" fill="#8F6E14"/>'
         '<g clip-path="url(#pill)"><rect class="gl" x="380" y="346" width="70" height="56" fill="url(#sh)"/></g>'
         '<text x="635" y="380" text-anchor="middle" class="w">www.algoprofessor.com  →</text></g></g>')
o.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="#B8932E" stroke-opacity=".35"/></svg>')
open(sys.argv[1] if len(sys.argv) > 1 else "assets/about.svg", "w").write("\n".join(o))

# AlgoProfessor letterhead style: 3D blocks on cards and badges (scripts/letterhead_style.py)
import os as _os  # noqa: E402
import sys as _sys  # noqa: E402

_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from letterhead_style import restyle_dir  # noqa: E402

restyle_dir(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "assets"), keep_colours=True)
