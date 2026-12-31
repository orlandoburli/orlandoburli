"""Draws the README images: python3 scripts/build_images.py [year]

Needs the GitHub CLI, signed in. The SVGs carry their own background, so they suit both GitHub themes.
"""
import json, math, subprocess, sys
from datetime import date
from html import escape
from pathlib import Path

YEAR = int(sys.argv[1]) if len(sys.argv) > 1 else date.today().year
USER = "orlandoburli"
OUT = Path(__file__).resolve().parent.parent / "images"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
T = dict(ink="#f0f6fc", soft="#a3abb5", card="#14110b", line="#4a3a14", accent="#fbbf24",
         cells=["#262219", "#5c420a", "#a06a0c", "#e0940f", "#ffd666"])
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]


def hexagon(cx, cy, r):
    pts = [(cx + r * math.sin(math.pi / 3 * i), cy - r * math.cos(math.pi / 3 * i)) for i in range(6)]
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


def calendar():
    q = f'''{{user(login:"{USER}"){{contributionsCollection(from:"{YEAR}-01-01T00:00:00Z",to:"{YEAR}-12-31T23:59:59Z"){{
      contributionCalendar{{totalContributions weeks{{contributionDays{{date weekday contributionCount contributionLevel}}}}}}}}}}}}'''
    out = subprocess.run(["gh", "api", "graphql", "-f", f"query={q}"], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def hive(cal, t=T):
    pitch, top = 15.6, 104
    row, r = pitch * 0.866, pitch / 2 / 0.866 - 0.9
    cells, months = [], []
    for w, week in enumerate(cal["weeks"]):
        for d in week["contributionDays"]:
            if not d["date"].startswith(str(YEAR)):
                continue
            x = 10 + w * pitch + (pitch / 2 if d["weekday"] % 2 else 0)
            level = LEVELS.index(d["contributionLevel"])
            cells.append(f'<path class="c" style="animation-delay:{w * 28 + d["weekday"] * 12}ms" '
                         f'fill="{t["cells"][level]}" d="{hexagon(x, top + d["weekday"] * row, r)}"/>')
            if d["date"].endswith("-01"):
                name = date.fromisoformat(d["date"]).strftime("%b")
                months.append(f'<text x="{x - 6:.1f}" y="{top + 7 * row + 14:.1f}" font-size="13" fill="{t["soft"]}">{name}</text>')
    label = f"My {YEAR} on GitHub, one cell per day"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-24 -20 894 262" font-family="{FONT}" role="img" aria-label="Orlando Burli Junior. {label}">
<style>.c{{animation:wave .7s ease-in-out}}@keyframes wave{{40%{{opacity:.15}}}}@media (prefers-reduced-motion:reduce){{.c{{animation:none}}}}</style>
<rect x="-23.25" y="-19.25" width="892.5" height="260.5" rx="14" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>
<text x="2" y="50" font-size="50" font-weight="700" letter-spacing="-1.2" fill="{t["ink"]}">Orlando Burli Junior</text>
<text x="844" y="50" text-anchor="end" font-size="17" fill="{t["soft"]}">{label}</text>
{"".join(cells)}
{"".join(months)}
</svg>'''


CARDS = {
    "castledge": ("Streams videos from your computer to", "Samsung and LG TVs. No TV app needed.", "Go",
                  '<rect x="-17" y="-13" width="34" height="22" rx="3"/><path d="M-7 15H7M-4 -7L6 -2L-4 3Z"/>'),
    "feature-bacon": ("Feature flags and A/B experiments,", "multi-tenant or as a sidecar.", "Go, Next.js",
                      '<rect x="-18" y="-14" width="36" height="12" rx="6"/><circle cx="12" cy="-8" r="2.5"/><rect x="-18" y="3" width="36" height="12" rx="6"/><circle cx="-12" cy="9" r="2.5"/>'),
    "spring-ai-2026-series": ("A production RAG assistant for Brazilian", "public procurement. One tag per article.", "Java, Spring AI",
                              '<path d="M8 -4V-16H-14V14H-2M-8 -9H2M-8 -3H-3"/><circle cx="6" cy="5" r="7"/><path d="M11 10L17 16"/>'),
    "kiln": ("A CI/CD platform that runs each job in", "its own microVM. In design.", "Rust",
             '<path d="M0 -17C2 -9 12 -6 12 4A12 12 0 0 1 -12 4C-12 -2 -8 -4 -7 -9C-4 -7 -2 -5 -2 -2C1 -6 1 -11 0 -17Z"/>'),
}


def card(name, spec, t=T):
    a, b, tech, icon = spec
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 144" font-family="{FONT}" role="img" aria-label="{escape(name)}: {escape(a)} {escape(b)}">
<rect x=".75" y=".75" width="398.5" height="142.5" rx="12" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>
<path d="{hexagon(348, 48, 34)}" fill="none" stroke="{t["accent"]}" stroke-width="2"/>
<g transform="translate(348 48) scale(.9)" fill="none" stroke="{t["accent"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{icon}</g>
<text x="20" y="38" font-size="21" font-weight="600" fill="{t["ink"]}">{escape(name)}</text>
<text x="20" y="66" font-size="15" fill="{t["soft"]}"><tspan x="20">{escape(a)}</tspan><tspan x="20" dy="21">{escape(b)}</tspan></text>
<text x="20" y="123" font-size="14" font-weight="600" fill="{t["accent"]}">{escape(tech)}</text>
</svg>'''


cal = calendar()
(OUT / "hive.svg").write_text(hive(cal))
for name, spec in CARDS.items():
    (OUT / f"card-{name}.svg").write_text(card(name, spec))
print(cal["totalContributions"], "contributions drawn")
