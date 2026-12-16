"""Writes light tricolour GitHub stats and top-language cards for the profile page (run by the workflow)."""
import json
import os
import sys
import urllib.request

USER = os.environ.get("GH_USER", "drssnaiml1-cell")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = sys.argv[1] if len(sys.argv) > 1 else "dist"

Q = """query($login: String!) { user(login: $login) {
  followers { totalCount }
  contributionsCollection { totalCommitContributions restrictedContributionsCount totalPullRequestContributions
    totalIssueContributions contributionCalendar { totalContributions } }
  repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) { totalCount nodes {
    stargazerCount forkCount languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } } } } }"""


def gql():
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": Q, "variables": {"login": USER}}).encode(),
                                 {"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))["data"]["user"]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;")


STYLE = """<style>.h{font:700 18px 'Segoe UI',Helvetica,Arial,sans-serif;fill:#E07B00}.l{font:400 14px 'Segoe UI',Helvetica,Arial,sans-serif;fill:#1E293B}
.v{font:700 14px 'Segoe UI',Helvetica,Arial,sans-serif;fill:#0B1F3A}.r{animation:in .6s ease-out backwards}
@keyframes in{from{opacity:0;transform:translateX(-8px)}to{opacity:1;transform:none}}</style>"""


# Same light background as assets/research-supervision.svg
DEFS = ('<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="#FFFFFF"/><stop offset="1" stop-color="#F7F9FC"/></linearGradient>'
        '<linearGradient id="bar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FF9933"/><stop offset=".33" stop-color="#FF9933"/><stop offset=".34" stop-color="#FFFFFF"/><stop offset=".66" stop-color="#FFFFFF"/><stop offset=".67" stop-color="#138808"/><stop offset="1" stop-color="#138808"/></linearGradient>'
        '<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="30"/></filter></defs>')


def card(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
            f'{STYLE}{DEFS}<clipPath id="k"><rect width="{w}" height="{h}" rx="14"/></clipPath><g clip-path="url(#k)">'
            f'<rect width="{w}" height="{h}" fill="url(#bg)"/><circle cx="40" cy="30" r="80" fill="#FF9933" opacity=".10" filter="url(#blur)"/>'
            f'<circle cx="{w - 40}" cy="40" r="80" fill="#138808" opacity=".10" filter="url(#blur)"/><rect width="{w}" height="4" fill="url(#bar)"/></g>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="#0B1F3A" stroke-opacity=".12"/>'
            f'<text x="24" y="38" class="h">{esc(title)}</text>{body}</svg>')


def main():
    u = gql()
    c = u["contributionsCollection"]
    repos = u["repositories"]["nodes"]
    rows = [("Contributions (last year)", c["contributionCalendar"]["totalContributions"]),
            ("Commits (incl. private)", c["totalCommitContributions"] + c["restrictedContributionsCount"]),
            ("Pull requests", c["totalPullRequestContributions"]), ("Public repositories", u["repositories"]["totalCount"]),
            ("Stars earned", sum(r["stargazerCount"] for r in repos)), ("Followers", u["followers"]["totalCount"])]
    rows = [r for r in rows if r[1]] or rows      # show only the figures that have started counting
    body = "".join(f'<g class="r" style="animation-delay:{i * .1:.1f}s"><circle cx="30" cy="{68 + i * 26}" r="4" fill="{("#F07F00", "#1B2FA8", "#138808")[i % 3]}"/>'
                   f'<text x="44" y="{73 + i * 26}" class="l">{esc(k)}</text><text x="376" y="{73 + i * 26}" class="v" '
                   f'text-anchor="end">{v:,}</text></g>' for i, (k, v) in enumerate(rows))
    os.makedirs(OUT, exist_ok=True)
    open(f"{OUT}/stats.svg", "w").write(card(400, 230, "GitHub stats", body))
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            langs.setdefault(n, [0, e["node"]["color"] or "#C9A227"])[0] += e["size"]
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]
    tot = sum(v[0] for _, v in top) or 1
    x, bar = 24, ""
    for n, (s, col) in top:
        w = 352 * s / tot
        bar += f'<rect x="{x:.1f}" y="56" width="{w:.1f}" height="10" fill="{col}"/>'
        x += w
    body = f'<clipPath id="c"><rect x="24" y="56" width="352" height="10" rx="5"/></clipPath><g clip-path="url(#c)">{bar}</g>'
    for i, (n, (s, col)) in enumerate(top):
        cx, cy = 30 + (i % 2) * 208, 98 + (i // 2) * 30
        body += (f'<g class="r" style="animation-delay:{i * .1:.1f}s"><circle cx="{cx}" cy="{cy - 5}" r="5" fill="{col}"/>'
                 f'<text x="{cx + 12}" y="{cy}" class="l">{esc(n)} <tspan class="v">{100 * s / tot:.1f}%</tspan></text></g>')
    open(f"{OUT}/languages.svg", "w").write(card(400, 230, "Top languages", body))
    print("stats written", rows, [n for n, _ in top])


if __name__ == "__main__":
    main()
