#!/usr/bin/env python3
"""Render the README's red-terminal SVGs into assets/.

  generate_cards.py --static       typing line, footer and placeholder cards
  generate_cards.py                live stats + language cards (needs GITHUB_TOKEN)
"""
import json
import os
import random
import sys
import urllib.request
from html import escape
from pathlib import Path

USER = os.environ.get("PROFILE_USER", "bluedorsey")
ASSETS = Path(__file__).resolve().parent.parent / "assets"
BG, EDGE, RED, SOFT, TEXT = "#14040A", "#5C0A18", "#FF2E43", "#FF8A80", "#FFD9D4"
SHADES = ["#FF2E43", "#FF8A80", "#C4162C", "#FFC2BA", "#8E1022", "#E8604F"]
FONT = "font-family=\"'JetBrains Mono',Consolas,Menlo,'DejaVu Sans Mono',monospace\""

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar { totalContributions }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}"""


def svg(w, h, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" '
            f'height="{h}" role="img" aria-label="{escape(label)}">\n{body}\n</svg>\n')


def card(title, body):
    return svg(420, 200, title, (
        f'<rect x="1" y="1" width="418" height="198" rx="8" fill="{BG}" stroke="{EDGE}" stroke-width="2"/>'
        f'<text x="22" y="34" {FONT} font-size="15" font-weight="700" fill="{RED}">&gt; {escape(title)}</text>'
        f'{body}'))


def text(x, y, s, fill=TEXT, size=13, extra=""):
    return f'<text x="{x}" y="{y}" {FONT} font-size="{size}" fill="{fill}" {extra}>{escape(str(s))}</text>'


def stats_card(rows):
    return card("github_stats()", "".join(
        text(22, 60 + i * 20, k, SOFT) + text(398, 60 + i * 20, v, TEXT, 13, 'text-anchor="end" font-weight="700"')
        for i, (k, v) in enumerate(rows)))


def languages_card(sizes):
    total = sum(sizes.values())
    if not total:
        return pending_card("top_languages()")
    top = sorted(sizes.items(), key=lambda kv: -kv[1])[:6]
    shown = sum(v for _, v in top)
    x, body = 22.0, ""
    for i, (name, size) in enumerate(top):
        w = 376 * size / shown
        body += f'<rect x="{x:.1f}" y="52" width="{w:.1f}" height="12" fill="{SHADES[i]}"/>'
        x += w
        y = 92 + i * 19
        body += (f'<circle cx="28" cy="{y - 4}" r="5" fill="{SHADES[i]}"/>' + text(42, y, name)
                 + text(398, y, f"{100 * size / total:.1f}%", SOFT, 13, 'text-anchor="end"'))
    return card("top_languages()", body)


def pending_card(title):
    return card(title, text(22, 100, "waiting for the first workflow run", SOFT)
                + f'<rect x="22" y="114" width="9" height="16" fill="{RED}">'
                  '<animate attributeName="opacity" values="1;1;0;0" dur="1s" repeatCount="indefinite"/></rect>')


def typing():
    lines = ["Building on-device AI with Kotlin + Compose", "RAG pipelines, LLMs and vector search",
             "TensorFlow Lite -> straight to your pocket", "Always shipping, always learning"]
    size, adv, step = 20, 12.05, 4
    total, body = step * len(lines), ""
    for i, line in enumerate(lines):
        # textLength pins the width so the cursor lines up with any fallback font.
        w = len(line) * adv
        x = (700 - w) / 2
        a, b, c, d = (i / len(lines), (i + .45) / len(lines), (i + .9) / len(lines), (i + 1) / len(lines))
        times = f"0;{a:.4f};{b:.4f};{c:.4f};{d:.4f};1"
        anim = f'dur="{total}s" repeatCount="indefinite" keyTimes="{times}"'
        vis = (f'<animate attributeName="opacity" calcMode="discrete" dur="{total}s" repeatCount="indefinite" '
               f'keyTimes="0;{a:.4f};{d:.4f}" values="0;1;0"/>' if i else
               f'<animate attributeName="opacity" calcMode="discrete" dur="{total}s" repeatCount="indefinite" '
               f'keyTimes="0;{d:.4f}" values="1;0"/>')
        body += (f'<g opacity="{0 if i else 1}">{vis}<clipPath id="c{i}"><rect x="{x:.1f}" y="0" height="50" width="{w:.1f}">'
                 f'<animate attributeName="width" {anim} values="0;0;{w:.1f};{w:.1f};0;0"/></rect></clipPath>'
                 f'<text x="{x:.1f}" y="32" {FONT} font-size="{size}" font-weight="600" fill="{RED}" '
                 f'textLength="{w:.1f}" clip-path="url(#c{i})">{escape(line)}</text>'
                 f'<rect y="14" width="10" height="23" x="{x + w + 3:.1f}" fill="{SOFT}">'
                 f'<animate attributeName="x" {anim} values="{x:.1f};{x:.1f};{x + w + 3:.1f};{x + w + 3:.1f};{x:.1f};{x:.1f}"/>'
                 '</rect></g>')
    return svg(700, 50, "; ".join(lines), body)


def footer():
    rng = random.Random(7)
    body = ('<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="#14040A"/>'
            '<stop offset="1" stop-color="#A30D20"/></linearGradient></defs>'
            '<rect width="1000" height="120" rx="8" fill="url(#g)"/>')
    for x in range(14, 1000, 24):
        if 340 < x < 660:
            continue
        dur, delay = rng.uniform(4, 9), rng.uniform(0, 9)
        digits = "".join(f'<tspan x="{x}" dy="15">{rng.choice("0123456789ABCDEF")}</tspan>' for _ in range(6))
        body += (f'<text y="0" {FONT} font-size="13" fill="{RED}" opacity=".55">{digits}'
                 f'<animateTransform attributeName="transform" type="translate" values="0 -100;0 130" '
                 f'dur="{dur:.1f}s" begin="-{delay:.1f}s" repeatCount="indefinite"/></text>')
    body += text(500, 68, "return to_be_continued;", TEXT, 20, 'text-anchor="middle" font-weight="700"')
    return svg(1000, 120, "return to_be_continued;", body)


def snake_placeholder():
    cells = "".join(f'<rect x="{10 + c * 16}" y="{10 + r * 16}" width="12" height="12" rx="2" fill="#2A0810"/>'
                    for c in range(53) for r in range(7))
    return svg(864, 150, "Contribution snake: waiting for the first workflow run",
               cells + text(432, 143, "snake.exe: waiting for the first workflow run", RED, 13, 'text-anchor="middle"'))


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as res:
        payload = json.load(res)
    if payload.get("errors"):
        sys.exit(f"GitHub API error: {payload['errors']}")
    return payload["data"]["user"]


def live_cards(user):
    repos, contrib = user["repositories"], user["contributionsCollection"]
    sizes = {}
    for repo in repos["nodes"]:
        for edge in repo["languages"]["edges"]:
            sizes[edge["node"]["name"]] = sizes.get(edge["node"]["name"], 0) + edge["size"]
    rows = [("contributions (1y)", contrib["contributionCalendar"]["totalContributions"]),
            ("commits (1y)", contrib["totalCommitContributions"]),
            ("pull requests", user["pullRequests"]["totalCount"]),
            ("issues", user["issues"]["totalCount"]),
            ("stars earned", sum(r["stargazerCount"] for r in repos["nodes"])),
            ("public repos", repos["totalCount"]),
            ("followers", user["followers"]["totalCount"])]
    return {"stats.svg": stats_card(rows), "languages.svg": languages_card(sizes)}


def main():
    if "--static" in sys.argv:
        out = {"typing.svg": typing(), "footer.svg": footer(), "snake.svg": snake_placeholder(),
               "stats.svg": pending_card("github_stats()"), "languages.svg": pending_card("top_languages()")}
    else:
        out = live_cards(fetch())
    ASSETS.mkdir(exist_ok=True)
    for name, content in out.items():
        (ASSETS / name).write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
