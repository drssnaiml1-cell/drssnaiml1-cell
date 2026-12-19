"""Draws assets/talks.svg: two invited-talk photos on the same background as assets/header.svg."""
import base64
import re
import sys

W = 1200
hdr = open("assets/header.svg").read()
BG = re.search(r'<linearGradient id="bg".*?</linearGradient>', hdr)[0]
GRID = re.search(r'<pattern id="grid".*?</pattern>', hdr)[0]
F = '"Segoe UI",Helvetica,Arial,sans-serif'
from PIL import Image

ROWS = [  # (row height, [(file, caption)]) ; widths follow each photo's own shape, so nothing is cropped
    (400, [("assets/talk-jbiet-fdp.jpg", "FDP Session 2, JBIET, Hyderabad"),
           ("assets/talk-jbiet-felicitation.jpg", "Felicitated at the JBIET FDP")]),
    (370, [("assets/talk-mru-dr-project.jpg", "Diabetic Retinopathy with Deep Learning, Sep 2025"),
           ("assets/talk-research-writing.jpg", "Research Paper Writing, Nov 2025")]),
    (300, [("assets/talk-mru-healthcare-ai.jpg", "Healthcare AI Seminar, Malla Reddy University")]),
]
GAP, PY0, CAP = 30, 112, 62
PHOTOS = []
y = PY0
for rh, items in ROWS:
    ws = [round(rh * Image.open(f).width / Image.open(f).height) for f, _ in items]
    x = (W - sum(ws) - GAP * (len(ws) - 1)) / 2
    for (f, cap), w in zip(items, ws):
        PHOTOS.append((f, round(x), y, w, rh, cap))
        x += w + GAP
    y += rh + CAP
H = y + 8
CLIPS = "".join(f'<clipPath id="p{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/></clipPath>' for i, (_, x, y, w, h, _) in enumerate(PHOTOS))
o = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Invited talks: two photographs">
<defs>{BG}{GRID}<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFF" stop-opacity="0"/><stop offset=".5" stop-color="#FFF" stop-opacity=".28"/><stop offset="1" stop-color="#FFF" stop-opacity="0"/></linearGradient>
<clipPath id="k"><rect width="{W}" height="{H}" rx="18"/></clipPath>{CLIPS}
<filter id="sd" x="-5%" y="-5%" width="110%" height="115%"><feDropShadow dx="0" dy="5" stdDeviation="7" flood-color="#0B1F3A" flood-opacity=".22"/></filter></defs>
<style>
.h{{font:700 13px {F};fill:#A8811C;letter-spacing:4px}}.t{{font:700 21px {F};fill:#0B1F3A}}.c{{font:600 16px {F};fill:#1E3A6E}}
.up{{animation:up .9s cubic-bezier(.2,.8,.2,1) backwards}}@keyframes up{{from{{opacity:0;transform:translateY(24px)}}to{{opacity:1;transform:none}}}}
.gl{{animation:gl 7s ease-in-out infinite backwards}}@keyframes gl{{0%,20%{{transform:translateX(0)}}60%,100%{{transform:translateX(600px)}}}}
.bd{{animation:bd 4s ease-in-out infinite}}@keyframes bd{{0%,100%{{stroke-opacity:.45}}50%{{stroke-opacity:1}}}}
.w1{{animation:wv 9s ease-in-out infinite}}.w2{{animation:wv 13s ease-in-out infinite reverse}}@keyframes wv{{0%,100%{{transform:translateX(0)}}50%{{transform:translateX(-60px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#k)"><rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>
<g transform="translate(0 {H - 300})"><path class="w2" d="M-100 262 C 100 232, 300 292, 500 262 S 900 232, 1100 262 S 1300 292, 1400 262 V300 H-100 Z" fill="#B8932E" fill-opacity=".10"/>
<path class="w1" d="M-100 272 C 150 247, 350 297, 600 272 S 1000 252, 1300 274 V300 H-100 Z" fill="#B8932E" fill-opacity=".22"/></g></g>
<text x="{W / 2}" y="46" text-anchor="middle" class="h">INVITED TALKS · FACULTY DEVELOPMENT PROGRAMMES · TEACHING · RESEARCH WRITING</text>
<text x="{W / 2}" y="82" text-anchor="middle" class="t">Generative AI and Healthcare AI  ·  Writing for Nature and IEEE Transactions</text>''']
for i, (f, x, PY, PW, PH, cap) in enumerate(PHOTOS):
    b = base64.b64encode(open(f, "rb").read()).decode()
    o.append(f'<g class="up" style="animation-delay:{.2 + i * .3:.1f}s"><rect x="{x}" y="{PY}" width="{PW}" height="{PH}" rx="14" fill="#FFFFFF" filter="url(#sd)"/>'
             f'<g clip-path="url(#p{i})"><image x="{x}" y="{PY}" width="{PW}" height="{PH}" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{b}"/>'
             f'<rect class="gl" style="animation-delay:{1.5 + i * 1.2:.1f}s" x="{x - 160}" y="{PY}" width="120" height="{PH}" fill="url(#sh)"/></g>'
             f'<rect class="bd" x="{x}" y="{PY}" width="{PW}" height="{PH}" rx="14" fill="none" stroke="#B8932E" stroke-width="3"/>'
             f'<text x="{x + PW / 2}" y="{PY + PH + 33}" text-anchor="middle" class="c">{cap.replace("&", "&amp;")}</text></g>')
o.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="#B8932E" stroke-opacity=".35"/></svg>')
open(sys.argv[1] if len(sys.argv) > 1 else "assets/talks.svg", "w").write("\n".join(o))

# AlgoProfessor letterhead style: 3D blocks on cards and badges (scripts/letterhead_style.py)
import os as _os  # noqa: E402
import sys as _sys  # noqa: E402

_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from letterhead_style import restyle_dir  # noqa: E402

restyle_dir(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "assets"), keep_colours=True)
