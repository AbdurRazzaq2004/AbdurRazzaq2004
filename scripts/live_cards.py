#!/usr/bin/env python3
"""Render the daily profile cards (open-source pull requests, journey timeline) into <out>/<name>-<theme>.svg.

Run by .github/workflows/profile-update.yml once a day with the workflow's own GITHUB_TOKEN (read-only use:
public data only). Locally:  GITHUB_TOKEN=... python3 scripts/live_cards.py --out dist
The token is read from the environment and never printed or written anywhere.

  --save FILE   also write the fetched data (no credentials in it) to FILE
  --load FILE   render from a saved file instead of calling the API
"""
import argparse
import datetime as dt
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import THEMES, card, defs_gradients, esc, svg_open, text_width, wrap  # noqa: E402
import static_cards  # noqa: E402

LOGIN = "AbdurRazzaq2004"
OSS_QUERY = f"is:pr author:{LOGIN} org:nextcloud"
API = "https://api.github.com/graphql"
W = 1200


# ---------------------------------------------------------------- data
def gql(query, variables):
    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        raise SystemExit("GITHUB_TOKEN is not set")
    req = urllib.request.Request(API, data=json.dumps({"query": query, "variables": variables}).encode(),
                                 headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                                          "User-Agent": "profile-cards"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise SystemExit("GraphQL error: " + "; ".join(e.get("message", "?") for e in body["errors"]))
    return body["data"]


Q_OSS = """query {
  search(query: "%s", type: ISSUE, first: 50) {
    nodes { ... on PullRequest { number title url state merged createdAt mergedAt closedAt repository { nameWithOwner } } }
  }
}""" % OSS_QUERY


def fetch(now):
    prs = [p for p in gql(Q_OSS, {})["search"]["nodes"] if p]
    return {"generated": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "oss": prs}


# ---------------------------------------------------------------- open source
GLY = {
    "merged": '<circle cx="6" cy="5.5" r="2.3"/><circle cx="6" cy="18.5" r="2.3"/><circle cx="18" cy="13" r="2.3"/><path d="M6 7.8v8.4M6 8c0 4 4 5 9.7 5"/>',
    "open": ('<circle cx="6" cy="5.5" r="2.3"/><circle cx="6" cy="18.5" r="2.3"/><circle cx="18" cy="18.5" r="2.3"/>'
             '<path d="M6 7.8v8.4M18 16.2V9.5a3 3 0 0 0-3-3h-4M13 4l-2.5 2.5L13 9"/>'),
    "closed": '<circle cx="6" cy="5.5" r="2.3"/><circle cx="6" cy="18.5" r="2.3"/><path d="M6 7.8v8.4M15 5l6 6M21 5l-6 6"/>',
}


def oss(data, t, theme):
    prs = sorted(data["oss"], key=lambda p: (not p["merged"], p["state"] != "OPEN", p["number"]))
    n_m = sum(p["merged"] for p in prs)
    n_o = sum(p["state"] == "OPEN" for p in prs)
    n_c = len(prs) - n_m - n_o
    rh = 44
    top = 150
    H = top + len(prs) * rh + 26
    MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

    def day(iso):
        return f"{MON[int(iso[5:7]) - 1]} {int(iso[8:10])}, {iso[:4]}"
    nb = chr(160)
    sub = ("Found while running a self-hosted Talk server for my team: a patched client cut reconnects "
           f"after a network drop from up to 16.7{nb}s to about 1{nb}s.")
    desc = (f"{len(prs)} pull requests to Nextcloud: {n_m} merged, {n_o} open" + (f", {n_c} closed" if n_c else "") + ". "
            + " ".join(f'#{p["number"]} {p["title"]} ({"merged" if p["merged"] else p["state"].lower()}).' for p in prs))
    o = [svg_open(W, H, "Open source: Nextcloud Talk", desc,
                  "@keyframes ping-sm { 0% { opacity: .6; transform: scale(1); } 70%, 100% { opacity: 0; transform: scale(1.55); } }"
                  " .ping-sm { animation: ping-sm 2.6s cubic-bezier(0,0,.2,1) infinite; transform-box: fill-box; transform-origin: center; }")]
    o.append("<defs>" + defs_gradients(t, "o") + "</defs>")
    o.append(card(W, H, t))
    o.append(static_cards.icon("nextcloud", 36, 30, 30, static_cards.brand_or_ink("nextcloud", t, t["surface"])))
    o.append(f'<text class="fade-up" x="78" y="52" font-size="21" font-weight="700" fill="{t["ink"]}">Open source: WebRTC call fixes for Nextcloud Talk</text>')
    for k, line in enumerate(wrap(sub, 14, W - 72 - 300)):
        o.append(f'<text class="fade-up" style="animation-delay:.1s" x="36" y="{86 + 19 * k}" font-size="14" fill="{t["ink2"]}">{esc(line)}</text>')
    # summary chips, right
    chips = [(n_m, "merged", t["merged"]), (n_o, "open", t["open"])] + ([(n_c, "closed", t["closed"])] if n_c else [])
    cx = W - 36
    for n, kind, col in reversed(chips):
        lbl = f"{n} {kind}"
        w = 36 + text_width(lbl, 13, 600) + 14
        cx -= w
        o.append(f'<g class="pop"><rect x="{cx:.1f}" y="74" width="{w:.1f}" height="30" rx="15" fill="{t["surface2"]}" stroke="{col}"/>'
                 f'<g transform="translate({cx + 11:.1f},81) scale(.6667)" fill="none" stroke="{col}" stroke-width="2.7" '
                 f'stroke-linecap="round" stroke-linejoin="round">{GLY[kind]}</g>')
        o.append(f'<text x="{cx + 34:.1f}" y="{93.5}" font-size="13" font-weight="600" fill="{t["ink"]}">{esc(lbl)}</text></g>')
        cx -= 8
    # timeline rail + rows
    rail_x = 52
    o.append(f'<path class="draw" pathLength="100" d="M{rail_x} {top - 6}V{top + (len(prs) - 1) * rh + 18}" stroke="{t["border"]}" stroke-width="2"/>')
    for k, p in enumerate(prs):
        y = top + k * rh
        kind = "merged" if p["merged"] else ("open" if p["state"] == "OPEN" else "closed")
        col = t[kind]
        o.append(f'<g class="fade-up" style="animation-delay:{0.3 + 0.12 * k:.2f}s">')
        o.append(f'<circle cx="{rail_x}" cy="{y + 6}" r="13" fill="{t["surface2"]}" stroke="{col}" stroke-width="1.5"/>'
                 f'<g transform="translate({rail_x - 8},{y - 2}) scale(.6667)" fill="none" stroke="{col}" stroke-width="2.7" '
                 f'stroke-linecap="round" stroke-linejoin="round">{GLY[kind]}</g>')
        if kind == "merged":
            o.append(f'<circle class="ping-sm" style="animation-delay:{0.9 * k:.1f}s" cx="{rail_x}" cy="{y + 6}" r="13" stroke="{col}" stroke-width="1.5"/>')
        o.append(f'<text x="{rail_x + 26}" y="{y + 11}" font-size="13.5" class="mono" font-weight="600" fill="{t["ink2"]}">#{p["number"]}</text>')
        title = p["title"]
        maxw = W - 36 - 230 - (rail_x + 92)
        while text_width(title + "…", 14, 600) > maxw and len(title) > 8:
            title = title[:-1].rstrip()
        if title != p["title"]:
            title += "…"
        o.append(f'<text x="{rail_x + 92}" y="{y + 11}" font-size="14" font-weight="600" fill="{t["ink"]}">{esc(title)}</text>')
        when = f'merged {day(p["mergedAt"])}' if p["merged"] else (f'opened {day(p["createdAt"])}' if kind == "open" else f'closed {day(p["closedAt"])}')
        o.append(f'<text x="{W - 36}" y="{y + 11}" font-size="12.5" text-anchor="end" fill="{t["ink3"]}">{esc(p["repository"]["nameWithOwner"])} · {esc(when)}</text>')
        o.append("</g>")
    o.append("</svg>\n")
    return "\n".join(o)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="dist")
    ap.add_argument("--save")
    ap.add_argument("--load")
    a = ap.parse_args()
    if a.load:
        data = json.load(open(a.load, encoding="utf-8"))
    else:
        data = fetch(dt.datetime.now(dt.timezone.utc).replace(microsecond=0))
    if a.save:
        with open(a.save, "w", encoding="utf-8") as f:
            json.dump(data, f)
    os.makedirs(a.out, exist_ok=True)
    month = data["generated"][:7]
    cards = {"oss": oss,
             "journey": lambda d, t, th: static_cards.journey(t, th, month)}
    for name, fn in cards.items():
        for theme, t in THEMES.items():
            svg = fn(data, t, theme)
            with open(os.path.join(a.out, f"{name}-{theme}.svg"), "w", encoding="utf-8") as f:
                f.write(svg)
            print(f"{a.out}/{name}-{theme}.svg {len(svg.encode()) // 1024} KB")


if __name__ == "__main__":
    main()
