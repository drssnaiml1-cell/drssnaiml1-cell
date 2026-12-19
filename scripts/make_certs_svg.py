"""Draws assets/certifications.svg: professional certificates in a two-column grid on the same background as assets/header.svg."""
import base64
import re
import sys

W = 1200
hdr = open("assets/header.svg").read()
BG = re.search(r'<linearGradient id="bg".*?</linearGradient>', hdr)[0]
GRID = re.search(r'<pattern id="grid".*?</pattern>', hdr)[0]
F = '"Segoe UI",Helvetica,Arial,sans-serif'
PW, PH, TOP, GAPY = 540, 418, 100, 75

CERTS = [
    ("assets/cert-google-genai.jpg", "Introduction to Generative AI · Google Cloud · 2024"),
    ("assets/cert-vanderbilt-prompt.jpg", "Prompt Engineering for ChatGPT · Vanderbilt University · 2023"),
    ("assets/cert-aws-cloud.jpg", "AWS Cloud Practitioner Essentials · Amazon Web Services · 2023"),
    ("assets/cert-london-ml.jpg", "Machine Learning for All · University of London · 2023"),
    ("assets/cert-deeplearningai-ai4e.jpg", "AI For Everyone · DeepLearning.AI · 2023"),
    ("assets/cert-sas-base.jpg", "SAS Certified Base Programmer for SAS 9 · SAS · 2011"),
]
POS = [(45 + (i % 2) * 570, TOP + (i // 2) * (PH + GAPY)) for i in range(len(CERTS))]
H = TOP + ((len(CERTS) + 1) // 2) * (PH + GAPY) + 10
clips = "".join(f'<clipPath id="p{i}"><rect x="{x}" y="{y}" width="{PW}" height="{PH}" rx="12"/></clipPath>' for i, (x, y) in enumerate(POS))
o = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Professional certifications: Google Cloud, Vanderbilt University, AWS, University of London, DeepLearning.AI and SAS">
<defs>{BG}{GRID}<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFF" stop-opacity="0"/><stop offset=".5" stop-color="#FFF" stop-opacity=".35"/><stop offset="1" stop-color="#FFF" stop-opacity="0"/></linearGradient>
<clipPath id="k"><rect width="{W}" height="{H}" rx="18"/></clipPath>{clips}
<filter id="sd" x="-5%" y="-5%" width="110%" height="115%"><feDropShadow dx="0" dy="5" stdDeviation="7" flood-color="#0B1F3A" flood-opacity=".22"/></filter></defs>
<style>
.h{{font:700 13px {F};fill:#A8811C;letter-spacing:4px}}.t{{font:700 22px {F};fill:#0B1F3A}}.c{{font:600 16px {F};fill:#1E3A6E}}
.up{{animation:up .9s cubic-bezier(.2,.8,.2,1) backwards}}@keyframes up{{from{{opacity:0;transform:translateY(24px)}}to{{opacity:1;transform:none}}}}
.gl{{animation:gl 8s ease-in-out infinite backwards}}@keyframes gl{{0%,20%{{transform:translateX(0)}}60%,100%{{transform:translateX(860px)}}}}
.bd{{animation:bd 4s ease-in-out infinite}}@keyframes bd{{0%,100%{{stroke-opacity:.45}}50%{{stroke-opacity:1}}}}
.w1{{animation:wv 9s ease-in-out infinite}}.w2{{animation:wv 13s ease-in-out infinite reverse}}@keyframes wv{{0%,100%{{transform:translateX(0)}}50%{{transform:translateX(-60px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#k)"><rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>
<g transform="translate(0 {H - 300})"><path class="w2" d="M-100 262 C 100 232, 300 292, 500 262 S 900 232, 1100 262 S 1300 292, 1400 262 V300 H-100 Z" fill="#B8932E" fill-opacity=".10"/>
<path class="w1" d="M-100 272 C 150 247, 350 297, 600 272 S 1000 252, 1300 274 V300 H-100 Z" fill="#B8932E" fill-opacity=".22"/></g></g>
<text x="{W / 2}" y="46" text-anchor="middle" class="h">PROFESSIONAL CERTIFICATIONS</text>
<text x="{W / 2}" y="80" text-anchor="middle" class="t">Generative AI · Prompt Engineering · Cloud · Machine Learning · Data Analytics</text>''']
for i, ((f, cap), (x, y)) in enumerate(zip(CERTS, POS)):
    b = base64.b64encode(open(f, "rb").read()).decode()
    o.append(f'<g class="up" style="animation-delay:{.2 + i * .2:.2f}s"><rect x="{x}" y="{y}" width="{PW}" height="{PH}" rx="12" fill="#FFFFFF" filter="url(#sd)"/>'
             f'<g clip-path="url(#p{i})"><image x="{x + 6}" y="{y + 6}" width="{PW - 12}" height="{PH - 12}" preserveAspectRatio="xMidYMid meet" href="data:image/jpeg;base64,{b}"/>'
             f'<rect class="gl" style="animation-delay:{1.5 + i * .7:.1f}s" x="{x - 160}" y="{y}" width="120" height="{PH}" fill="url(#sh)"/></g>'
             f'<rect class="bd" x="{x}" y="{y}" width="{PW}" height="{PH}" rx="12" fill="none" stroke="#B8932E" stroke-width="3"/>'
             f'<text x="{x + PW / 2}" y="{y + PH + 30}" text-anchor="middle" class="c">{cap}</text></g>')
o.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="#B8932E" stroke-opacity=".35"/></svg>')
open(sys.argv[1] if len(sys.argv) > 1 else "assets/certifications.svg", "w").write("\n".join(o))
