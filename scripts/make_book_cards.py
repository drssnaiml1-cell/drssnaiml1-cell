"""Draws assets/books/*.svg (one linked card per book) on the assets/header.svg background and rewrites the block
between the BOOKS markers in README.md. To add a book: save its cover as assets/books/<slug>.jpg, add a row, run this."""
import base64
import re

VERSION = "20261216h"
W, H = 600, 350
BOOKS = [  # slug, title, subtitle, authors, topic lines, facts, ISBN-10, button, link
    ("reinforcement-learning", "Reinforcement Learning", "New Generation Book", ["Dr Satyanarayana S,", "Dr Thayyaba Khatoon MD, N V Madhu Bindu"],
     ["Bandit algorithms, MDPs, dynamic", "programming, TD methods, DQN", "and policy gradients"], "August 2023  ·  144 pages", "6206754189", "View on Amazon.com", "https://www.amazon.com/dp/6206754189"),
    ("deep-learning", "Deep Learning", "", ["Dr. S. Satyanarayana"],
     ["Neural networks, CNNs, RNNs,", "generative models, attention", "and transformer architecture"], "May 2023  ·  96 pages", "6206161978", "View on Amazon.in", "https://www.amazon.in/dp/6206161978"),
]
hdr = open("assets/header.svg").read()
BG = re.search(r'<linearGradient id="bg".*?</linearGradient>', hdr)[0]
GRID = re.search(r'<pattern id="grid".*?</pattern>', hdr)[0]
F = '"Segoe UI",Helvetica,Arial,sans-serif'
CX, CY, CW, CH = 24, 30, 194, 288
cells = []
for i, (slug, title, sub, authors, topics, facts, isbn, btn, url) in enumerate(BOOKS):
    img = base64.b64encode(open(f"assets/books/{slug}.jpg", "rb").read()).decode()
    y, t = 70, []
    t.append(f'<text x="242" y="{y}" class="n">{title}</text>')
    if sub:
        y += 26; t.append(f'<text x="242" y="{y}" class="s">{sub}</text>')
    y += 25
    for a in authors:
        t.append(f'<text x="242" y="{y}" class="u">{a}</text>'); y += 21
    y += 6
    for p in topics:
        t.append(f'<text x="242" y="{y}" class="p">{p}</text>'); y += 22
    name = title + (f": {sub}" if sub else "")
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{name}, by {' '.join(authors)}. LAP Lambert Academic Publishing, {facts}. ISBN-10 {isbn}">
<defs>{BG}{GRID}<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFF" stop-opacity="0"/><stop offset=".5" stop-color="#FFF" stop-opacity=".4"/><stop offset="1" stop-color="#FFF" stop-opacity="0"/></linearGradient>
<clipPath id="k"><rect width="{W}" height="{H}" rx="18"/></clipPath><clipPath id="c"><rect x="{CX}" y="{CY}" width="{CW}" height="{CH}" rx="5"/></clipPath>
<filter id="sd" x="-15%" y="-10%" width="135%" height="125%"><feDropShadow dx="4" dy="6" stdDeviation="6" flood-color="#0B1F3A" flood-opacity=".32"/></filter></defs>
<style>.k{{font:700 12.5px {F};fill:#A8811C;letter-spacing:1.6px}}.n{{font:800 27px {F};fill:#0B1F3A}}.s{{font:600 18px {F};fill:#A8811C}}.u{{font:600 15px {F};fill:#1E3A6E}}.p{{font:500 17px {F};fill:#334155}}.f{{font:600 15px {F};fill:#475569}}.b{{font:700 16px {F};fill:#FFFFFF}}
.in{{animation:in .9s {.25 + i * .25:.2f}s cubic-bezier(.2,.8,.2,1) backwards}}@keyframes in{{from{{opacity:.4;transform:translateX(22px)}}to{{opacity:1;transform:none}}}}
.fl{{animation:fl 6s {i * .8:.1f}s ease-in-out infinite}}@keyframes fl{{0%,100%{{transform:none}}50%{{transform:translateY(-6px)}}}}
.gl{{animation:gl 7s {1.5 + i * 1.2:.1f}s ease-in-out infinite backwards}}@keyframes gl{{0%,15%{{transform:translateX(0)}}50%,100%{{transform:translateX(340px)}}}}
.bd{{animation:bd 4s ease-in-out infinite}}@keyframes bd{{0%,100%{{stroke-opacity:.35}}50%{{stroke-opacity:.95}}}}
.w1{{animation:wv 9s ease-in-out infinite}}.w2{{animation:wv 13s ease-in-out infinite reverse}}@keyframes wv{{0%,100%{{transform:translateX(0)}}50%{{transform:translateX(-60px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<g clip-path="url(#k)"><rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>
<g transform="translate(0 {H - 210}) scale(.7)"><path class="w2" d="M-100 262 C 100 232, 300 292, 500 262 S 900 232, 1100 262 V300 H-100 Z" fill="#B8932E" fill-opacity=".10"/><path class="w1" d="M-100 272 C 150 247, 350 297, 600 272 S 1000 252, 1300 274 V300 H-100 Z" fill="#B8932E" fill-opacity=".22"/></g></g>
<g class="fl"><rect x="{CX}" y="{CY}" width="{CW}" height="{CH}" rx="5" fill="#FFFFFF" filter="url(#sd)"/><g clip-path="url(#c)"><image x="{CX}" y="{CY}" width="{CW}" height="{CH}" preserveAspectRatio="none" href="data:image/jpeg;base64,{img}"/><rect class="gl" x="-90" y="{CY}" width="80" height="{CH}" fill="url(#sh)"/></g></g>
<g class="in"><text x="242" y="34" class="k">LAP LAMBERT ACADEMIC PUBLISHING</text>{''.join(t)}
<path d="M242 238 H576" stroke="#B8932E" stroke-opacity=".5" stroke-dasharray="4 4"/><text x="242" y="261" class="f">{facts}  ·  ISBN {isbn}</text>
<rect x="242" y="276" width="206" height="38" rx="19" fill="#8F6E14"/><text x="345" y="301" text-anchor="middle" class="b">{btn}  →</text></g>
<rect class="bd" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" fill="none" stroke="#B8932E" stroke-width="1.8"/></svg>'''
    open(f"assets/books/{slug}.svg", "w").write(svg)
    cells.append(f'  <a href="{url}"><img src="assets/books/{slug}.svg?v={VERSION}" width="415" alt="{name}, by {" ".join(authors)}. LAP Lambert Academic Publishing, {facts}. {btn}"></a>')
s = open("README.md").read()
a, b = "<!-- BOOKS:START -->", "<!-- BOOKS:END -->"
i, j = s.index(a) + len(a), s.index(b)
open("README.md", "w").write(s[:i] + '\n<p align="center">\n' + "\n".join(cells) + "\n</p>\n" + s[j:])

# AlgoProfessor letterhead style: 3D blocks on cards and badges (scripts/letterhead_style.py)
import os as _os  # noqa: E402
import sys as _sys  # noqa: E402

_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from letterhead_style import restyle_dir  # noqa: E402

restyle_dir(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "assets"), keep_colours=True)
