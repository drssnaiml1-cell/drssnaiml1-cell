"""Draws assets/platforms/*.svg (one linked card per AlgoProfessor platform) on the assets/header.svg background,
and rewrites the block between the PLATFORMS markers in README.md. To add a platform, add a row and run this file."""
import os
import re

VERSION = "20261216g"
W, H = 300, 250
GOLD, NAVY, TEAL = "#A8811C", "#1E3A6E", "#1D5A7A"
P = [  # slug, category, colour, name, description lines, shown address, link
    ("algoprofessor", "MAIN DOMAIN", NAVY, "AlgoProfessor", ["The home of AlgoProfessor", "AI R&D Solutions: research,", "talent and products under", "one roof."], "algoprofessor.com", "https://www.algoprofessor.com/"),
    ("aicourses", "LEARN", GOLD, "AI Courses", ["Cohort 2026: six 30-day AI", "scientist tracks with 10", "projects and 3 levels each."]),
    ("bootcamp", "LEARN", GOLD, "Bootcamp", ["Intensive AI engineer", "bootcamp with generative", "and agentic AI interview", "preparation."]),
    ("algotrading", "LEARN", GOLD, "Algo Trading", ["Algorithmic trading strategy", "courses built on quantitative", "finance and reinforcement", "learning."]),
    ("internship", "LEARN", GOLD, "Internship", ["Live AI internships and the", "12-day SCI Q1 research", "paper training programme."]),
    ("q1", "LEARN", GOLD, "Q1 Research", ["Research Paper Agent and", "end-to-end support for Q1", "SCI papers, from training", "to submission."]),
    ("campus", "LEARN", GOLD, "AlgoProfessor Campus", ["Design, training, research", "and consultancy for", "universities and startups,", "built for 2026–2035 skills."]),
    ("products", "PRODUCTS", NAVY, "Products", ["Our product portfolio:", "QuantOracle, healthcare", "imaging, university ERP,", "advertising and AI websites."]),
    ("quant", "INNOVATION PRODUCT", NAVY, "QuantOracle™", ["Dr S Satyanarayana's AI", "forecasting platform with", "CoreSignal™ and AlphaEdge™ for", "NIFTY, BANKNIFTY, NSE stocks."]),
    ("algocrewos", "PRODUCTS", NAVY, "AlgoCrew OS", ["Our agentic workflow", "product for software", "companies, with a live", "multi-agent simulation."]),
    ("aisecurity", "SERVICES", NAVY, "AI Security", ["Enterprise AI security and AI", "supply-chain assurance,", "grounded in our security", "research."]),
    ("kritios", "INNOVATION PRODUCT", NAVY, "KritiOS", ["Agentic project ERP: nine", "AI agents take UG, PG and", "PhD projects from title to", "final grade in 12 weeks."]),
    ("research", "RESEARCH", TEAL, "Research & Careers", ["MS, Ph.D. and post-doc", "admission consulting for", "top-ranked universities, plus", "careers at AlgoProfessor."], "research.algoprofessor.com", "https://www.research.algoprofessor.com/"),
    ("publications", "PUBLISH", TEAL, "Publications", ["Books in emerging", "technologies with ISBN, plus", "journals. Founded in 1982", "as Satyans Publications."]),
    ("policies", "POLICY", TEAL, "Education Policies", ["Our education policy", "proposals: the NEP 2020", "Learn-Build model and the", "Campus framework."]),
    ("apsuperai", "SOCIETY", TEAL, "AP-Super AI Society", ["Professional society for", "superintelligence research,", "with four membership tiers."], "apsuperai.algoprofessor.com", "https://www.apsuperai.algoprofessor.com/"),
]
hdr = open("assets/header.svg").read()
BG = re.search(r'<linearGradient id="bg".*?</linearGradient>', hdr)[0]
GRID = re.search(r'<pattern id="grid".*?</pattern>', hdr)[0]
F = '"Segoe UI",Helvetica,Arial,sans-serif'
esc = lambda s: s.replace("&", "&amp;")
os.makedirs("assets/platforms", exist_ok=True)
cells = []
for i, r in enumerate(P):
    slug, cat, col, name, lines = r[:5]
    addr, url = (r[5], r[6]) if len(r) > 5 else (f"{slug}.algoprofessor.com", f"https://{slug}.algoprofessor.com/")
    main, d = i == 0, (i % 4) * .15 + (i // 4) * .12
    body = "".join(f'<text x="22" y="{103 + j * 23}" class="p">{esc(t)}</text>' for j, t in enumerate(lines))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(name)}: {esc(' '.join(lines))} {addr}">
<defs>{BG}{GRID}<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#C9A227" stop-opacity="0"/><stop offset=".5" stop-color="#C9A227" stop-opacity=".16"/><stop offset="1" stop-color="#C9A227" stop-opacity="0"/></linearGradient><clipPath id="k"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>
<style>.k{{font:700 13px {F};fill:{col};letter-spacing:2px}}.n{{font:800 {22 if len(name) < 19 else 21}px {F};fill:#0B1F3A}}.p{{font:500 17px {F};fill:#334155}}.a{{font:700 {16 if len(addr) < 27 else 15}px {F};fill:#8F6E14}}
.in{{animation:in .8s {d:.2f}s cubic-bezier(.2,.8,.2,1) backwards}}@keyframes in{{from{{opacity:.4;transform:translateY(16px)}}to{{opacity:1;transform:none}}}}
.gl{{animation:gl 8s {1 + i * .5:.1f}s ease-in-out infinite backwards}}@keyframes gl{{0%{{transform:translateX(0)}}30%,100%{{transform:translateX(480px)}}}}
.bd{{animation:bd 4s {i % 4 * .6:.1f}s ease-in-out infinite}}@keyframes bd{{0%,100%{{stroke-opacity:.35}}50%{{stroke-opacity:.95}}}}
.ar{{animation:ar 2.4s ease-in-out infinite}}@keyframes ar{{0%,100%{{transform:none}}50%{{transform:translate(3px,-3px)}}}}
.w1{{animation:wv 9s ease-in-out infinite}}.w2{{animation:wv 13s ease-in-out infinite reverse}}@keyframes wv{{0%,100%{{transform:translateX(0)}}50%{{transform:translateX(-60px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<g clip-path="url(#k)"><rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>
<g transform="translate(0 {H - 180}) scale(.6)"><path class="w2" d="M-100 262 C 100 232, 300 292, 500 262 S 900 232, 1100 262 V300 H-100 Z" fill="#B8932E" fill-opacity=".10"/><path class="w1" d="M-100 272 C 150 247, 350 297, 600 272 S 1000 252, 1300 274 V300 H-100 Z" fill="#B8932E" fill-opacity=".22"/></g>
<rect class="gl" x="-130" width="110" height="{H}" fill="url(#sh)"/></g>
<g class="in"><text x="22" y="38" class="k">{cat}</text><text x="22" y="70" class="n">{esc(name)}</text>{body}
<path d="M22 191 H278" stroke="#B8932E" stroke-opacity=".5" stroke-dasharray="4 4"/><text x="22" y="217" class="a">{addr}</text>
<path class="ar" d="M267 217 L277 207 M269 207 H277 V215" stroke="#A8811C" stroke-width="2" fill="none"/></g>
<rect class="bd" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15" fill="none" stroke="#B8932E" stroke-width="{3 if main else 1.6}"/></svg>'''
    open(f"assets/platforms/{slug}.svg", "w").write(svg)
    cells.append(f'  <a href="{url}"><img src="assets/platforms/{slug}.svg?v={VERSION}" width="205" alt="{esc(name)}: {esc(" ".join(lines))}"></a>')
block = "<br>\n".join("\n".join(cells[i:i + 4]) for i in range(0, 16, 4))
s = open("README.md").read()
a, b = "<!-- PLATFORMS:START -->", "<!-- PLATFORMS:END -->"
i, j = s.index(a) + len(a), s.index(b)
open("README.md", "w").write(s[:i] + f'\n<p align="center">\n{block}\n</p>\n' + s[j:])

# AlgoProfessor letterhead style: 3D blocks on cards and badges (scripts/letterhead_style.py)
import os as _os  # noqa: E402
import sys as _sys  # noqa: E402

_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from letterhead_style import restyle_dir  # noqa: E402

restyle_dir(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "assets"), keep_colours=True)
