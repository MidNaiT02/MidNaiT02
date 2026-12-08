#!/usr/bin/env python3
"""Generate sakura-themed profile cards as static SVGs.

Writes assets/stats.svg, assets/langs.svg and assets/activity.svg, so the
README no longer depends on shared third-party servers that get rate limited.

Usage:
    GH_TOKEN=... python scripts/generate_stats.py --user MidNaiT02
    python scripts/generate_stats.py --mock        # offline preview, fake data
"""
import argparse
import datetime as dt
import json
import os
import random
import urllib.request
from html import escape
from pathlib import Path

# ---------- palette (matches banner / footer) ----------
BG_1, BG_2 = "#fff5f8", "#f1ecf7"
TITLE = "#c96a90"
TEXT = "#5b4a6b"
MUTED = "#a89aa6"
PINK = "#e58fae"
PINK_SOFT = "#f9d0de"
LINE = "#efdbe5"
LANG_COLORS = ["#c96a90", "#e58fae", "#f4a9c3", "#b79ad1", "#9aa7e0", "#8ec5e8", "#a6d8c8"]
FONT = "Georgia, 'Segoe UI', Helvetica, Arial, sans-serif"
SANS = "'Segoe UI', Helvetica, Arial, sans-serif"

EXCLUDE_LANGS = {"Jupyter Notebook"}  # edit to hide languages from the bar

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, PULL_REQUEST, ISSUE]) { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


# ---------- data ----------
def fetch(user, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    return payload["data"]["user"]


def mock():
    random.seed(7)
    today = dt.date.today()
    days = [
        {"date": (today - dt.timedelta(days=i)).isoformat(), "contributionCount": random.choice([0, 0, 1, 2, 3, 5, 8, 4])}
        for i in range(60, -1, -1)
    ]
    return {
        "followers": {"totalCount": 4},
        "pullRequests": {"totalCount": 7},
        "issues": {"totalCount": 3},
        "repositoriesContributedTo": {"totalCount": 5},
        "repositories": {
            "totalCount": 12,
            "nodes": [
                {"stargazerCount": 2, "languages": {"edges": [
                    {"size": 52000, "node": {"name": "Python"}}, {"size": 31000, "node": {"name": "JavaScript"}},
                    {"size": 9000, "node": {"name": "HTML"}}, {"size": 6000, "node": {"name": "CSS"}}]}},
                {"stargazerCount": 1, "languages": {"edges": [
                    {"size": 40000, "node": {"name": "Java"}}, {"size": 3000, "node": {"name": "SQL"}}]}},
            ],
        },
        "contributionsCollection": {
            "totalCommitContributions": 149,
            "contributionCalendar": {"totalContributions": 149, "weeks": [{"contributionDays": days}]},
        },
    }


# ---------- svg helpers ----------
def card(w, h, title, body, subtitle=""):
    sub = (f'<text x="{w - 28}" y="42" text-anchor="end" font-family="{SANS}" font-size="12" fill="{MUTED}">{escape(subtitle)}</text>'
           if subtitle else "")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{BG_1}"/><stop offset="1" stop-color="{BG_2}"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="url(#bg)" stroke="{LINE}"/>
  <circle cx="28" cy="36" r="5" fill="{PINK}" opacity="0.9"/>
  <text x="42" y="42" font-family="{FONT}" font-size="19" font-style="italic" fill="{TITLE}">{escape(title)}</text>
  <line x1="28" y1="58" x2="{w - 28}" y2="58" stroke="{LINE}"/>
  {sub}
{body}
</svg>
"""


def fmt(n):
    return f"{n/1000:.1f}k" if n >= 10000 else f"{n:,}"


# ---------- cards ----------
def stats_svg(u):
    stars = sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
    cc = u["contributionsCollection"]
    items = [
        ("Commits · past year", cc["totalCommitContributions"]),
        ("Pull requests", u["pullRequests"]["totalCount"]),
        ("Issues", u["issues"]["totalCount"]),
        ("Stars earned", stars),
        ("Contributed to", u["repositoriesContributedTo"]["totalCount"]),
        ("Public repos", u["repositories"]["totalCount"]),
    ]
    out = []
    for i, (label, val) in enumerate(items):
        col, row = i % 2, i // 2
        x = 28 + col * 215
        y = 94 + row * 38
        out.append(f'  <text x="{x}" y="{y}" font-family="{SANS}" font-size="22" font-weight="600" fill="{TEXT}">{fmt(val)}</text>')
        out.append(f'  <text x="{x}" y="{y + 15}" font-family="{SANS}" font-size="12" fill="{MUTED}">{escape(label)}</text>')
    return card(495, 195, "Performance Stats", "\n".join(out))


def langs_svg(u):
    totals = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            if name not in EXCLUDE_LANGS:
                totals[name] = totals.get(name, 0) + e["size"]
    ranked = sorted(totals.items(), key=lambda kv: -kv[1])
    top, rest = ranked[:6], sum(s for _, s in ranked[6:])
    if rest:
        top.append(("Other", rest))
    total = sum(s for _, s in top) or 1

    bar_x, bar_w, bar_y = 28, 439, 76
    segs, x = [], bar_x
    for i, (name, size) in enumerate(top):
        w = bar_w * size / total
        segs.append(f'<rect x="{x:.2f}" y="{bar_y}" width="{w + 0.5:.2f}" height="12" fill="{LANG_COLORS[i % len(LANG_COLORS)]}"/>')
        x += w
    out = [f'  <clipPath id="r"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="12" rx="6"/></clipPath>',
           f'  <g clip-path="url(#r)">{"".join(segs)}</g>']
    for i, (name, size) in enumerate(top):
        col, row = i % 2, i // 2
        lx, ly = 28 + col * 215, 120 + row * 22
        out.append(f'  <circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{LANG_COLORS[i % len(LANG_COLORS)]}"/>')
        out.append(f'  <text x="{lx + 18}" y="{ly}" font-family="{SANS}" font-size="13" fill="{TEXT}">{escape(name)}</text>')
        out.append(f'  <text x="{lx + 190}" y="{ly}" text-anchor="end" font-family="{SANS}" font-size="13" fill="{MUTED}">{100 * size / total:.1f}%</text>')
    return card(495, 195, "Favourite Instruments", "\n".join(out))


def activity_svg(u, days=30):
    cal = [d for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    cal = sorted(cal, key=lambda d: d["date"])[-days:]
    vals = [d["contributionCount"] for d in cal]
    total = sum(vals)
    W, H = 990, 240
    x0, x1, y0, y1 = 56, W - 36, 84, H - 44          # plot box
    vmax = max(max(vals), 4)
    step = (x1 - x0) / max(len(vals) - 1, 1)
    pts = [(x0 + i * step, y1 - (v / vmax) * (y1 - y0)) for i, v in enumerate(vals)]

    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cx = (ax + bx) / 2
        d += f" C{cx:.1f},{ay:.1f} {cx:.1f},{by:.1f} {bx:.1f},{by:.1f}"
    area = f"{d} L{pts[-1][0]:.1f},{y1} L{pts[0][0]:.1f},{y1} Z"

    out = [f'  <defs><linearGradient id="fill" x1="0" y1="0" x2="0" y2="1">'
           f'<stop offset="0" stop-color="{PINK}" stop-opacity="0.45"/><stop offset="1" stop-color="{PINK_SOFT}" stop-opacity="0.05"/>'
           f'</linearGradient></defs>']
    for frac in (0, 0.5, 1):
        y = y1 - frac * (y1 - y0)
        out.append(f'  <line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{LINE}" stroke-dasharray="3 4"/>')
        out.append(f'  <text x="{x0 - 10}" y="{y + 4:.1f}" text-anchor="end" font-family="{SANS}" font-size="11" fill="{MUTED}">{round(vmax * frac)}</text>')
    out.append(f'  <path d="{area}" fill="url(#fill)"/>')
    out.append(f'  <path d="{d}" fill="none" stroke="{TITLE}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>')
    for (px, py), v in zip(pts, vals):
        if v:
            out.append(f'  <circle cx="{px:.1f}" cy="{py:.1f}" r="3" fill="#fff" stroke="{TITLE}" stroke-width="1.5"/>')
    fmt_d = lambda s: dt.date.fromisoformat(s).strftime("%b %d").replace(" 0", " ")
    out.append(f'  <text x="{x0}" y="{H - 16}" font-family="{SANS}" font-size="11" fill="{MUTED}">{fmt_d(cal[0]["date"])}</text>')
    out.append(f'  <text x="{x1}" y="{H - 16}" text-anchor="end" font-family="{SANS}" font-size="11" fill="{MUTED}">{fmt_d(cal[-1]["date"])}</text>')
    return card(W, H, "Contribution Activity", "\n".join(out), subtitle=f"last {len(vals)} days · {total} contributions")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default=os.environ.get("GH_USER", "MidNaiT02"))
    ap.add_argument("--out", default="assets")
    ap.add_argument("--mock", action="store_true")
    a = ap.parse_args()

    if a.mock:
        user = mock()
    else:
        token = os.environ.get("GH_TOKEN")
        if not token:
            raise SystemExit("Set GH_TOKEN (or use --mock).")
        user = fetch(a.user, token)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "stats.svg").write_text(stats_svg(user), encoding="utf-8")
    (out / "langs.svg").write_text(langs_svg(user), encoding="utf-8")
    (out / "activity.svg").write_text(activity_svg(user), encoding="utf-8")
    print("wrote", ", ".join(p.name for p in sorted(out.glob("*.svg"))))


if __name__ == "__main__":
    main()
