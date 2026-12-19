"""Draws assets/talk-iete.svg: the IETE Hyderabad Centre letter of appreciation on the same background as assets/header.svg."""
import base64
import re
import sys

W, H = 1200, 600
hdr = open("assets/header.svg").read()
BG = re.search(r'<linearGradient id="bg".*?</linearGradient>', hdr)[0]
GRID = re.search(r'<pattern id="grid".*?</pattern>', hdr)[0]
F = '"Segoe UI",Helvetica,Arial,sans-serif'
X, Y, PH = 70, 40, 520
PW = round(PH * 650 / 815)
b = base64.b64encode(open("assets/talk-iete-appreciation.jpg", "rb").read()).decode()
TX = X + PW + 60
LINES = [
    ("h", "LETTER OF APPRECIATION · 24 OCTOBER 2021"),
    ("t", "The Institution of Electronics and"),
    ("t", "Telecommunication Engineers (IETE)"),
    ("s", "Hyderabad Centre"),
    ("gap", ""),
    ("k", "OCCASION"),
    ("v", "Late Sri M. Madan Mohan 18th Memorial Lecture"),
    ("gap", ""),
    ("k", "TOPIC"),
    ("v", "Dynamic Deep Reinforcement Learning"),
    ("v", "Social Algo Trading Strategies"),
    ("gap", ""),
    ("k", "ISSUED BY"),
    ("v", "Er. Nuli Namassivaya, Honorary Secretary"),
    ("v", "IETE Hyderabad Centre"),
]
STEP = {"h": 40, "t": 34, "s": 38, "gap": 18, "k": 26, "v": 30}
o = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="IETE Hyderabad Centre letter of appreciation, 24 October 2021">
<defs>{BG}{GRID}<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFF" stop-opacity="0"/><stop offset=".5" stop-color="#FFF" stop-opacity=".28"/><stop offset="1" stop-color="#FFF" stop-opacity="0"/></linearGradient>
<clipPath id="k"><rect width="{W}" height="{H}" rx="18"/></clipPath><clipPath id="p0"><rect x="{X}" y="{Y}" width="{PW}" height="{PH}" rx="10"/></clipPath>
<filter id="sd" x="-5%" y="-5%" width="110%" height="115%"><feDropShadow dx="0" dy="5" stdDeviation="7" flood-color="#0B1F3A" flood-opacity=".22"/></filter></defs>
<style>
.h{{font:700 13px {F};fill:#A8811C;letter-spacing:4px}}.t{{font:700 27px {F};fill:#0B1F3A}}.s{{font:600 19px {F};fill:#1E3A6E}}
.k{{font:700 12px {F};fill:#A8811C;letter-spacing:3px}}.v{{font:600 20px {F};fill:#0B1F3A}}
.up{{animation:up .9s cubic-bezier(.2,.8,.2,1) backwards}}@keyframes up{{from{{opacity:0;transform:translateY(24px)}}to{{opacity:1;transform:none}}}}
.gl{{animation:gl 7s ease-in-out infinite backwards}}@keyframes gl{{0%,20%{{transform:translateX(0)}}60%,100%{{transform:translateX(640px)}}}}
.bd{{animation:bd 4s ease-in-out infinite}}@keyframes bd{{0%,100%{{stroke-opacity:.45}}50%{{stroke-opacity:1}}}}
.w1{{animation:wv 9s ease-in-out infinite}}.w2{{animation:wv 13s ease-in-out infinite reverse}}@keyframes wv{{0%,100%{{transform:translateX(0)}}50%{{transform:translateX(-60px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#k)"><rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>
<g transform="translate(0 {H - 300})"><path class="w2" d="M-100 262 C 100 232, 300 292, 500 262 S 900 232, 1100 262 S 1300 292, 1400 262 V300 H-100 Z" fill="#B8932E" fill-opacity=".10"/>
<path class="w1" d="M-100 272 C 150 247, 350 297, 600 272 S 1000 252, 1300 274 V300 H-100 Z" fill="#B8932E" fill-opacity=".22"/></g></g>
<g class="up" style="animation-delay:.2s"><rect x="{X}" y="{Y}" width="{PW}" height="{PH}" rx="10" fill="#FFFFFF" filter="url(#sd)"/>
<g clip-path="url(#p0)"><image x="{X}" y="{Y}" width="{PW}" height="{PH}" preserveAspectRatio="xMidYMid meet" href="data:image/jpeg;base64,{b}"/>
<rect class="gl" style="animation-delay:1.5s" x="{X - 160}" y="{Y}" width="120" height="{PH}" fill="url(#sh)"/></g>
<rect class="bd" x="{X}" y="{Y}" width="{PW}" height="{PH}" rx="10" fill="none" stroke="#B8932E" stroke-width="3"/></g>''']
y = 95
o.append('<g class="up" style="animation-delay:.5s">')
for cls, txt in LINES:
    if cls != "gap":
        o.append(f'<text x="{TX}" y="{y}" class="{cls}">{txt}</text>')
    y += STEP[cls]
o.append(f'<rect x="{TX}" y="{y - 4}" width="90" height="4" rx="2" fill="#C9A227"/></g>')
o.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="#B8932E" stroke-opacity=".35"/></svg>')
open(sys.argv[1] if len(sys.argv) > 1 else "assets/talk-iete.svg", "w").write("\n".join(o))
