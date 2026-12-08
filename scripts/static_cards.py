#!/usr/bin/env python3
"""Render the designed (non-daily) profile visuals into assets/<name>-<theme>.svg.

Content lives in scripts/data/profile.json. Run after editing it:  python3 scripts/static_cards.py
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import (MONO, THEMES, brand_or_ink, card, defs_gradients, esc, icon, icons,  # noqa: E402
                    svg_open, text_width, wrap)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(os.path.join(ROOT, "scripts", "data", "profile.json"), encoding="utf-8"))
W = 1200


def pill(x, y, label, t, slug=None, h=30, size=13, cls="pop", delay=0.0, fill=None):
    """A rounded label; returns (svg, width)."""
    pad = 12
    iw = 16 if slug else 0
    tw = text_width(label, size, 500)
    w = pad + (iw + 7 if slug else 0) + tw + pad
    out = [f'<g class="{cls}" style="animation-delay:{delay:.2f}s">',
           f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{fill or t["surface2"]}" stroke="{t["border"]}"/>']
    tx = x + pad
    if slug:
        out.append(icon(slug, tx, y + (h - iw) / 2, iw, brand_or_ink(slug, t, fill or t["surface2"])))
        tx += iw + 7
    out.append(f'<text x="{tx:.1f}" y="{y + h / 2 + size * 0.36:.1f}" font-size="{size}" font-weight="500" fill="{t["ink"]}">{esc(label)}</text></g>')
    return "\n".join(out), w


# ---------------------------------------------------------------- hero
# The name is drawn as tinted glass, all in vector so it stays sharp at any screen density: a vertical body
# gradient, a gloss on the upper half that ends in a crisp reflection line, a lit rim on every upward-facing edge and a
# bright caustic on the downward-facing edges near the baseline (each one the glyphs minus a copy shifted by 1.3
# units, as a vector mask), and a glint (a bright band and a thin streak) that crosses it every few seconds.
# Only the shadow behind the name is blurred; the glyphs themselves never pass through a filter (a filtered name was
# rasterized soft on Retina screens). The sheen rests outside the glyphs, so with animation off the name is still
# and complete. The background glows use the same blue family as the glass.
GLASS = {
    "light": {"body": (("0", "#4277de"), (".52", "#163886"), ("1", "#2b5fc8")), "gloss": .55, "gloss_line": .16,
              "rim": .9, "caustic": "#a6c8ff", "caustic_op": .75, "shadow": "#0b2a6b", "shadow_op": .28, "blur": 2, "dy": 2.5,
              "sheen": .8, "blobs": ("#2f6fe0", "#7fb0f5", "#1e4fb8"), "glow": .28},
    "dark": {"body": (("0", "#ffffff"), (".40", "#eef4fe"), (".42", "#c0d3f3"), ("1", "#8aaee6")), "gloss": .6, "gloss_line": .45,
             "rim": .95, "caustic": "#ffffff", "caustic_op": .85, "shadow": "#000000", "shadow_op": .6, "blur": 1.5, "dy": 2,
             "sheen": 1, "blobs": ("#2f6fe0", "#5b8fe0", "#1e4fb8"), "glow": .38},
}


def glass_name(theme, name, nx, ny):
    """(defs, body) for the name in glass, baseline at ny, 64 px, starting at nx."""
    g = GLASS[theme]
    top, line, bot = ny - 48, ny - 23, ny + 14
    d = [f'<text id="nm" x="{nx}" y="{ny}" font-size="64" font-weight="800" letter-spacing="-1.5" '
         f'text-rendering="geometricPrecision">{esc(name)}</text>',
         '<clipPath id="nmc"><use href="#nm"/></clipPath>',
         f'<linearGradient id="gbody" gradientUnits="userSpaceOnUse" x1="0" y1="{top}" x2="0" y2="{bot}">'
         + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in g["body"]) + '</linearGradient>',
         f'<linearGradient id="ggloss" gradientUnits="userSpaceOnUse" x1="0" y1="{top}" x2="0" y2="{line}">'
         f'<stop offset="0" stop-color="#fff" stop-opacity="{g["gloss"]}"/>'
         f'<stop offset="1" stop-color="#fff" stop-opacity="{g["gloss_line"]}"/></linearGradient>',
         f'<linearGradient id="grim" gradientUnits="userSpaceOnUse" x1="0" y1="{top}" x2="0" y2="{bot}">'
         f'<stop offset="0" stop-color="#fff" stop-opacity="{g["rim"]}"/><stop offset=".55" stop-color="#fff" stop-opacity="{g["rim"] * .45:.3f}"/>'
         f'<stop offset="1" stop-color="#fff" stop-opacity="{g["rim"] * .2:.3f}"/></linearGradient>',
         f'<linearGradient id="gcaus" gradientUnits="userSpaceOnUse" x1="0" y1="{top}" x2="0" y2="{bot}">'
         f'<stop offset=".66" stop-color="{g["caustic"]}" stop-opacity="0"/>'
         f'<stop offset="1" stop-color="{g["caustic"]}" stop-opacity="{g["caustic_op"]}"/></linearGradient>',
         *(f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="{nx - 20}" y="{top - 20}" width="560" height="{bot - top + 40}">'
           f'<use href="#nm" fill="#fff"/><use href="#nm" fill="#000" transform="translate(0 {sh})"/></mask>'
           for mid, sh in (("mtop", 1.3), ("mbot", -1.3))),
         '<linearGradient id="gsheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
         f'<stop offset=".3" stop-color="#fff" stop-opacity="{g["sheen"] * .35:.3f}"/><stop offset=".5" stop-color="#fff" stop-opacity="{g["sheen"]}"/>'
         f'<stop offset=".7" stop-color="#fff" stop-opacity="{g["sheen"] * .35:.3f}"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>',
         f'<filter id="nmsh" x="-5%" y="-30%" width="110%" height="160%"><feGaussianBlur stdDeviation="{g["blur"]}"/></filter>']
    b = (f'<use href="#nm" transform="translate(0 {g["dy"]})" fill="{g["shadow"]}" fill-opacity="{g["shadow_op"]}" filter="url(#nmsh)"/>'
         '<use href="#nm" fill="url(#gbody)"/>'
         '<g clip-path="url(#nmc)">'
         f'<rect x="{nx - 10}" y="{top - 6}" width="500" height="{line - top + 6}" fill="url(#ggloss)"/>'
         f'<rect x="{nx - 10}" y="{top - 6}" width="500" height="{bot - top + 12}" fill="url(#grim)" mask="url(#mtop)"/>'
         f'<rect x="{nx - 10}" y="{top - 6}" width="500" height="{bot - top + 12}" fill="url(#gcaus)" mask="url(#mbot)"/>'
         f'<g class="sheen"><path d="M{nx - 120} {top - 8}h36l-34 {bot - top + 16}h-36z" fill="url(#gsheen)"/>'
         f'<path d="M{nx - 76} {top - 8}h10l-34 {bot - top + 16}h-10z" fill="url(#gsheen)" opacity=".8"/></g></g>')
    return "\n".join(d), b


def hero(t, theme):
    H = 330
    term = P["terminal"]
    tx0, ty0, tw0, th0 = 694, 36, 470, 258
    line_x, line_y0, lh, fs = tx0 + 20, ty0 + 62, 22, 13.5
    cw = fs * 0.602
    # typing schedule (seconds) on one 16 s loop
    cycle, t_now, sched = 16.0, 0.6, []
    for kind, text in term["lines"]:
        full = ("$ " + text) if kind == "cmd" else text
        if kind == "cmd":
            start, dur = t_now, 0.034 * len(full)
            t_now = start + dur + 0.35
        else:
            start, dur = t_now, 0.0
            t_now = start + 0.55
        sched.append((kind, full, start, dur))
    hide = 15.2
    css = """
.blob1 { animation: drift1 16s ease-in-out infinite alternate; }
.blob2 { animation: drift2 19s ease-in-out infinite alternate; }
.blob3 { animation: drift3 22s ease-in-out infinite alternate; }
@keyframes drift1 { to { transform: translate(90px, 40px); } }
@keyframes drift2 { to { transform: translate(-120px, -30px); } }
@keyframes drift3 { to { transform: translate(-60px, 50px); } }
.sheen { animation: sheen 8s cubic-bezier(.45,.05,.25,1) 1.8s infinite; }
@keyframes sheen { 0% { transform: translateX(0); } 20%, 100% { transform: translateX(640px); } }
"""
    name_defs, name_body = glass_name(theme, P["name"], 53, 136)
    o = [svg_open(W, H, f'{P["name"]}, {P["title"]}', f'{P["tagline"]}. {P["status"]}.', css)]
    o.append("<defs>")
    o.append(f'<clipPath id="hc"><rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="18"/></clipPath>')
    for i, c in enumerate(GLASS[theme]["blobs"]):
        o.append(f'<radialGradient id="b{i}"><stop offset="0" stop-color="{c}" stop-opacity="{GLASS[theme]["glow"]}"/>'
                 f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')
    o.append(f'<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{t["ink3"]}" opacity=".35"/></pattern>')
    o.append('<linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".9"/>'
             '<stop offset=".55" stop-color="#fff" stop-opacity=".15"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    o.append(f'<mask id="gridmask"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>')
    o.append(name_defs)
    for i, (kind, full, start, dur) in enumerate(sched):
        fw = tw0 - 40
        if kind == "cmd":
            n = len(full)
            keys = [0.0] + [(start + dur * k / n) / cycle for k in range(n)] + [hide / cycle]
            vals = [0] + [round(cw * (k + 1), 1) for k in range(n - 1)] + [fw] + [0]
        else:
            keys, vals = [0.0, start / cycle, hide / cycle], [0, round(fw, 1), 0]
        o.append(f'<clipPath id="ln{i}"><rect x="{line_x - 2}" y="{line_y0 + i * lh - 16}" width="{fw:.1f}" height="{lh}">'
                 f'<animate attributeName="width" calcMode="discrete" dur="{cycle}s" repeatCount="indefinite" '
                 f'keyTimes="{";".join(f"{k:.4f}" for k in keys)}" values="{";".join(str(v) for v in vals)}"/></rect></clipPath>')
    o.append("</defs>")
    o.append(card(W, H, t, r=18))
    o.append('<g clip-path="url(#hc)">')
    o.append(f'<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#gridmask)"/>')
    o.append(f'<g class="blob1"><circle cx="170" cy="40" r="250" fill="url(#b0)"/></g>')
    o.append(f'<g class="blob2"><circle cx="640" cy="330" r="270" fill="url(#b1)"/></g>')
    o.append(f'<g class="blob3"><circle cx="1080" cy="20" r="240" fill="url(#b2)"/></g>')
    o.append("</g>")

    # left column
    x = 56
    status = P["status"]
    sw = 34 + text_width(status, 13, 500) + 14
    o.append(f'<g class="fade-up" style="animation-delay:.05s"><rect x="{x}" y="40" width="{sw:.1f}" height="28" rx="14" fill="{t["surface2"]}" stroke="{t["border"]}"/>'
             f'<circle class="ping" cx="{x + 17}" cy="54" r="4.5" fill="{t["good"]}"/><circle cx="{x + 17}" cy="54" r="4.5" fill="{t["good"]}"/>'
             f'<text x="{x + 30}" y="58.7" font-size="13" font-weight="500" fill="{t["ink2"]}">{esc(status)}</text></g>')
    o.append(f'<g class="fade-up" style="animation-delay:.2s">{name_body}</g>')
    o.append(f'<g class="fade-up" style="animation-delay:.35s"><text x="{x}" y="178" font-size="26" font-weight="600" fill="{t["ink"]}">{esc(P["title"])}</text></g>')
    o.append(f'<g class="fade-up" style="animation-delay:.5s"><text class="mono" x="{x}" y="212" font-size="14" fill="{t["ink2"]}">{esc(P["tagline"])}</text></g>')
    px = x
    for i, (slug, label) in enumerate(P["pills"]):
        s, w = pill(px, 244, label, t, slug, delay=0.7 + 0.12 * i)
        o.append(s)
        px += w + 10

    # terminal
    o.append(f'<g class="fade-up" style="animation-delay:.3s">')
    o.append(f'<rect x="{tx0}" y="{ty0}" width="{tw0}" height="{th0}" rx="12" fill="{t["term_bg"]}" stroke="{t["border"]}"/>')
    o.append(f'<path d="M{tx0 + 12} {ty0}h{tw0 - 24}a12 12 0 0 1 12 12v20h-{tw0}v-20a12 12 0 0 1 12-12z" fill="{t["term_bar"]}"/>')
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        o.append(f'<circle cx="{tx0 + 20 + i * 18}" cy="{ty0 + 16}" r="5.5" fill="{c}"/>')
    o.append(f'<text class="mono" x="{tx0 + tw0 / 2}" y="{ty0 + 20.5}" font-size="12" text-anchor="middle" fill="{t["term_dim"]}">{esc(term["title"])}</text>')
    for i, (kind, full, start, dur) in enumerate(sched):
        y = line_y0 + i * lh
        if kind == "cmd":
            body = (f'<tspan fill="{t["term_prompt"]}">$</tspan><tspan fill="{t["term_ink"]}">{esc(full[1:])}</tspan>')
        else:
            body = f'<tspan fill="{t["term_ok"]}">{esc(full)}</tspan>'
        o.append(f'<text class="mono" x="{line_x}" y="{y}" font-size="{fs}" xml:space="preserve" clip-path="url(#ln{i})">{body}</text>')
    ylast = line_y0 + len(sched) * lh
    o.append(f'<text class="mono" x="{line_x}" y="{ylast}" font-size="{fs}" fill="{t["term_prompt"]}">$</text>')
    o.append(f'<rect class="blink" x="{line_x + cw * 2}" y="{ylast - 12}" width="{cw:.1f}" height="16" fill="{t["term_ink"]}"/>')
    o.append("</g>")
    o.append("</svg>\n")
    return "\n".join(o)


# ---------------------------------------------------------------- impact tiles
def roll_frames(a, b, decimals, n=9):
    out = []
    for k in range(n):
        p = k / (n - 1)
        e = 1 - (1 - p) ** 3
        v = a + (b - a) * e
        out.append(f"{v:.{decimals}f}" if decimals else f"{round(v):d}")
    # drop consecutive duplicates, keep the final value last
    dedup = []
    for v in out:
        if not dedup or dedup[-1] != v:
            dedup.append(v)
    return dedup


def impact(t, theme):
    tiles = P["impact"]
    cols, pad, gap = 4, 24, 16
    tw = (W - 2 * pad - (cols - 1) * gap) / cols
    th = 136
    rows = math.ceil(len(tiles) / cols)
    H = pad * 2 + rows * th + (rows - 1) * gap
    step = 50
    css = ""
    for i, tile in enumerate(tiles):
        frames = roll_frames(tile["from"], tile["to"], tile.get("decimals", 0))
        shift = step * (len(frames) - 1)
        css += (f"@keyframes roll{i} {{ 0% {{ transform: translateY(-{shift}px); opacity: 0; }} 4% {{ opacity: 1; }} "
                f"26% {{ transform: translateY(0); }} 95% {{ transform: translateY(0); opacity: 1; }} 100% {{ transform: translateY(0); opacity: 0; }} }}\n"
                f".roll{i} {{ animation: roll{i} 14s cubic-bezier(.16,.84,.3,1) infinite; animation-delay: {0.15 * i:.2f}s; }}\n")
    desc = "; ".join(f'{x["label"]}: {x.get("prefix", "")} {x["to"]}{x["unit"] and " " + x["unit"]}'.replace("  ", " ") for x in tiles)
    o = [svg_open(W, H, "Impact in numbers", desc, css)]
    o.append("<defs>" + defs_gradients(t, "i"))
    # one soft-edged window for every counter: digits passing the edges fade instead of being cut
    o.append('<linearGradient id="i-rollfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000"/>'
             '<stop offset=".06" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
             f'<mask id="i-rollmask" maskUnits="userSpaceOnUse" x="0" y="0" width="{tw:.0f}" height="37">'
             f'<rect width="{tw:.0f}" height="37" fill="url(#i-rollfade)"/></mask>')
    o.append("</defs>")
    for i, tile in enumerate(tiles):
        r, c = divmod(i, cols)
        x0, y0 = pad + c * (tw + gap), pad + r * (th + gap)
        frames = roll_frames(tile["from"], tile["to"], tile.get("decimals", 0))
        o.append(f'<g class="fade-up" style="animation-delay:{0.08 * i:.2f}s">')
        o.append(f'<rect x="{x0:.1f}" y="{y0}" width="{tw:.1f}" height="{th}" rx="14" fill="{t["surface2"]}" stroke="{t["border"]}"/>')
        o.append(f'<rect class="grow" style="animation-delay:{0.3 + 0.08 * i:.2f}s" x="{x0 + 18:.1f}" y="{y0 + 16}" width="26" height="3" rx="1.5" fill="url(#i-brand)"/>')
        o.append(f'<text x="{x0 + 18:.1f}" y="{y0 + 40}" font-size="13" font-weight="600" fill="{t["ink2"]}">{esc(tile["label"])}</text>')
        vx, vy = x0 + 18, y0 + 82
        if tile.get("prefix"):
            badge = "from " + tile["prefix"].replace("\u2192", "").strip()
            bw = text_width(badge, 11.5, 600) + 18
            if 18 + text_width(tile["label"], 13, 600) + 10 > tw - 16 - bw:
                raise SystemExit(f"impact tile {i}: label {tile['label']!r} runs into badge {badge!r}")
            o.append(f'<rect x="{x0 + tw - 16 - bw:.1f}" y="{y0 + 26}" width="{bw:.1f}" height="20" rx="10" fill="{t["surface3"]}" stroke="{t["border"]}"/>'
                     f'<text x="{x0 + tw - 16 - bw / 2:.1f}" y="{y0 + 40}" font-size="11.5" font-weight="600" text-anchor="middle" fill="{t["ink2"]}">{esc(badge)}</text>')
        # nested <svg> = a hard clip window that also holds for composited (animated) children
        o.append(f'<svg x="{vx - 2:.1f}" y="{vy - 32}" width="{tw - 34:.1f}" height="37" overflow="hidden"><g mask="url(#i-rollmask)"><g class="roll{i}">')
        unit = tile["unit"]
        for k, v in enumerate(reversed(frames)):
            u = (f'<tspan dx="{2 if unit == "%" else 7}" font-size="17" font-weight="600" fill="{t["ink2"]}">{esc(unit)}</tspan>' if unit else "")
            o.append(f'<text x="2" y="{32 + k * step}" font-size="40" font-weight="700" fill="{t["ink"]}">{esc(v)}{u}</text>')
        o.append("</g></g></svg>")
        lines = wrap(tile["desc"], 12.5, tw - 36)
        if len(lines) > 2:
            raise SystemExit(f"impact tile {i} description needs {len(lines)} lines (max 2): {tile['desc']!r}")
        for k, line in enumerate(lines):
            o.append(f'<text x="{x0 + 18:.1f}" y="{y0 + 106 + k * 17}" font-size="12.5" fill="{t["ink2"]}">{esc(line)}</text>')
        o.append("</g>")
    o.append("</svg>\n")
    return "\n".join(o)

# ---------------------------------------------------------------- line glyphs (tools with no Simple Icons entry)
GLYPHS = {
    "key": '<circle cx="8" cy="12" r="4.5"/><path d="M12.5 12H21M18 12v3.5M21 12v2.5"/>',
    "gauge": '<path d="M3.5 17a8.5 8.5 0 1 1 17 0"/><path d="M12 17l4.5-6"/><circle cx="12" cy="17" r="1.2"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "pr": ('<circle cx="6" cy="5.5" r="2.3"/><circle cx="6" cy="18.5" r="2.3"/><circle cx="18" cy="18.5" r="2.3"/>'
           '<path d="M6 7.8v8.4M18 16.2V9.5a3 3 0 0 0-3-3h-4M13 4l-2.5 2.5L13 9"/>'),
    "lock": '<rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/>',
    "x": '<path d="M7 7l10 10M17 7L7 17"/>',
    "tune": ('<path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/>'
             '<circle cx="18" cy="18" r="2"/>'),
    "scale": '<path d="M12 4v16M8 20h8M5 7h14M5 7l-3 6.5a3 3 0 0 0 6 0zM19 7l-3 6.5a3 3 0 0 0 6 0z"/>',
    "serve": '<rect x="4" y="4" width="16" height="7" rx="1.5"/><rect x="4" y="13" width="16" height="7" rx="1.5"/><path d="M8 7.5h.01M8 16.5h.01"/>',
    "link": '<path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "book": '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5zM4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/>',
}


def glyph(name, x, y, size, color, sw=1.8):
    s = size / 24.0
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.4f})" fill="none" stroke="{color}" '
            f'stroke-width="{sw / s:.2f}" stroke-linecap="round" stroke-linejoin="round">{GLYPHS[name]}</g>')


def any_icon(spec, cx, cy, size, color):
    if spec in GLYPHS:
        return glyph(spec, cx - size / 2, cy - size / 2, size, color)
    return icon(spec, cx - size / 2, cy - size / 2, size, color)


# ---------------------------------------------------------------- pipeline
def pipeline(t, theme):
    d = P["pipeline"]
    st, H = d["stages"], 306
    n = len(st)
    x0, x1, cy, r = 106, 1094, 160, 27
    xs = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
    cyc, hop, dwell = 12.0, 0.5, 0.62
    arrive = [i * (hop + dwell) for i in range(n)]
    end = arrive[-1]

    def pc(sec):
        return f"{max(0.0, min(100.0, sec / cyc * 100)):.2f}%"
    fade_at = pc(cyc - 1.0)
    css = []
    # The packet and the progress line REST at the end (all lit); the animation replays the run from stage 1.
    kp, kl = [f"0% {{ transform: translateX({xs[0] - xs[-1]:.1f}px); opacity: 0; }}", f"{pc(0.3)} {{ opacity: 1; }}"], \
             ["0% { stroke-dashoffset: 100; opacity: 1; }"]
    for i in range(n):
        dx, off = xs[i] - xs[-1], 100 - (xs[i] - xs[0]) / (xs[-1] - xs[0]) * 100
        stops = [arrive[i]] + ([arrive[i] + dwell] if i < n - 1 else [])
        for sec in stops:
            kp.append(f"{pc(sec)} {{ transform: translateX({dx:.1f}px); }}")
            kl.append(f"{pc(sec)} {{ stroke-dashoffset: {off:.2f}; }}")
    kp.append(f"{pc(end - 0.05)} {{ opacity: 1; }} {pc(end + 0.3)}, 100% {{ transform: translateX(0); opacity: 0; }}")
    kl.append(f"{fade_at} {{ stroke-dashoffset: 0; opacity: 1; }} 100% {{ stroke-dashoffset: 0; opacity: 0; }}")
    ease = "cubic-bezier(.45,0,.25,1)"
    css.append("@keyframes pk { " + " ".join(kp) + f" }}\n.pk {{ animation: pk {cyc:.0f}s {ease} infinite; }}")
    css.append("@keyframes pl { " + " ".join(kl) + f" }}\n.pl {{ stroke-dasharray: 100; animation: pl {cyc:.0f}s {ease} infinite; }}")
    for i in range(n):
        a = arrive[i]
        css.append(f"@keyframes lit{i} {{ 0%, {pc(max(a - 0.02, 0.05))} {{ opacity: 0; }} {pc(a + 0.25)}, {fade_at} {{ opacity: 1; }} 100% {{ opacity: 0; }} }}"
                   f" .lit{i} {{ animation: lit{i} {cyc:.0f}s linear infinite; }}")
        css.append(f"@keyframes png{i} {{ 0%, {pc(a)} {{ opacity: 0; transform: scale(1); }} {pc(a + 0.05)} {{ opacity: .7; transform: scale(1); }}"
                   f" {pc(a + 1.1)}, 100% {{ opacity: 0; transform: scale(1.8); }} }}"
                   f" .png{i} {{ animation: png{i} {cyc:.0f}s ease-out infinite; transform-box: fill-box; transform-origin: center; }}")
        if i < n - 1:
            css.append(f"@keyframes run{i} {{ 0%, {pc(max(a - 0.01, 0.0))} {{ opacity: 0; }} {pc(a + 0.08)}, {pc(a + dwell - 0.05)} {{ opacity: 1; }}"
                       f" {pc(a + dwell + 0.1)}, 100% {{ opacity: 0; }} }} .run{i} {{ animation: run{i} {cyc:.0f}s linear infinite; }}")
    css.append(f"@keyframes done {{ 0%, {pc(end + 0.15)} {{ opacity: 0; transform: translateY(6px); }} {pc(end + 0.6)}, {fade_at} {{ opacity: 1; transform: none; }} 100% {{ opacity: 0; transform: none; }} }}"
               f" .done {{ animation: done {cyc:.0f}s {ease} infinite; }}"
               " .spinfast { animation: spin 1.4s linear infinite; transform-box: fill-box; transform-origin: center; }")
    desc = "Pipeline stages in order: " + "; ".join(f"{s[1]} ({s[2]})" + (", a gate" if s[3] else "") for s in st) + "."
    o = [svg_open(W, H, d["title"], desc, "\n".join(css))]
    o.append("<defs>" + defs_gradients(t, "p")
             + '<filter id="p-glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="5"/></filter></defs>')
    o.append(card(W, H, t))
    o.append(f'<text class="fade-up" x="36" y="54" font-size="21" font-weight="700" fill="{t["ink"]}">{esc(d["title"])}</text>')
    o.append(f'<text class="fade-up" style="animation-delay:.1s" x="36" y="80" font-size="14" fill="{t["ink2"]}">{esc(d["subtitle"])}</text>')
    # pills, right-aligned on the title row
    widths = [pill(0, 0, lbl, t, slug)[1] for slug, lbl in d["pills"]]
    px = W - 36 - sum(widths) - 8 * (len(widths) - 1)
    for k, (slug, lbl) in enumerate(d["pills"]):
        svg, w = pill(px, 34, lbl, t, slug, delay=0.2 + 0.1 * k)
        o.append(svg)
        px += w + 8
    # track, progress, packet
    o.append(f'<path d="M{xs[0]:.1f} {cy}H{xs[-1]:.1f}" stroke="{t["border"]}" stroke-width="2"/>')
    o.append(f'<path class="pl" pathLength="100" d="M{xs[0]:.1f} {cy}H{xs[-1]:.1f}" stroke="url(#p-brand)" stroke-width="3" stroke-linecap="round"/>')
    o.append(f'<g class="pk" opacity="0"><circle cx="{xs[-1]:.1f}" cy="{cy}" r="11" fill="{t["a1"]}" opacity="{t["glow"]}" filter="url(#p-glow)"/>'
             f'<circle cx="{xs[-1]:.1f}" cy="{cy}" r="5" fill="{t["a1"]}"/></g>')
    for i, (spec, name, tool, gate) in enumerate(st):
        x = xs[i]
        o.append(f'<g class="pop" style="animation-delay:{0.25 + 0.07 * i:.2f}s">')
        o.append(f'<circle cx="{x:.1f}" cy="{cy}" r="{r}" fill="{t["surface2"]}" stroke="{t["border"]}" stroke-width="1.5"/>')
        o.append(any_icon(spec, x, cy, 24, t["ink3"]))
        o.append(f'<g class="lit{i}"><circle cx="{x:.1f}" cy="{cy}" r="{r}" fill="{t["surface3"]}" stroke="url(#p-brand)" stroke-width="2.2"/>'
                 + any_icon(spec, x, cy, 24, t["good"] if spec == "check" else brand_or_ink(spec, t, t["surface3"])) + "</g>")
        o.append(f'<circle class="png{i}" cx="{x:.1f}" cy="{cy}" r="{r}" stroke="{t["a1"]}" stroke-width="2" opacity="0"/>')
        if i < n - 1:
            o.append(f'<g class="run{i}" opacity="0"><circle class="spinfast" cx="{x:.1f}" cy="{cy}" r="{r + 6}" stroke="{t["a1"]}" '
                     f'stroke-width="2" stroke-dasharray="10 7" stroke-linecap="round"/></g>')
        if gate:
            bx, by = x + r * 0.74, cy - r * 0.74
            o.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="10" fill="{t["surface"]}" stroke="{t["border"]}"/>' + glyph("lock", bx - 6, by - 6, 12, t["ink2"], 1.6))
        o.append(f'<text x="{x:.1f}" y="{cy + r + 30}" font-size="13.5" font-weight="600" text-anchor="middle" fill="{t["ink"]}">{esc(name)}</text>')
        o.append(f'<text x="{x:.1f}" y="{cy + r + 50}" font-size="12.5" text-anchor="middle" fill="{t["ink2"]}">{esc(tool)}</text>')
        o.append("</g>")
    # result chip over the last stage
    cx = xs[-1]
    o.append(f'<g class="done"><rect x="{cx - 44:.1f}" y="{cy - r - 40}" width="88" height="24" rx="12" fill="{t["surface2"]}" stroke="{t["good"]}"/>'
             + glyph("check", cx - 34, cy - r - 34, 12, t["good"], 2.2)
             + f'<text x="{cx - 18:.1f}" y="{cy - r - 23.5:.1f}" font-size="12" font-weight="600" fill="{t["good"]}">verified</text></g>')
    # legend
    lx, ly = 36, H - 26
    o.append(f'<g class="fade-in" style="animation-delay:.8s"><circle cx="{lx + 10}" cy="{ly - 4}" r="10" fill="{t["surface"]}" stroke="{t["border"]}"/>'
             + glyph("lock", lx + 4, ly - 10, 12, t["ink2"], 1.6)
             + f'<text x="{lx + 28}" y="{ly}" font-size="12.5" fill="{t["ink2"]}">{esc(d["legend"])}</text></g>')
    o.append("</svg>\n")
    return "\n".join(o)


# ---------------------------------------------------------------- security
def security(t, theme):
    d = P["security"]
    H, cx, cy = 412, 290, 202
    radii = [160, 133, 106, 79, 52, 28]
    css = [".sweep { animation: spin 7s linear infinite; }",
           "@keyframes th { 0% { transform: translateX(-70px); opacity: 0; } 12% { opacity: 1; } 42% { transform: translateX(0); opacity: 1; }"
           " 47%, 100% { transform: translateX(0); opacity: 0; } }",
           ".th { animation: th 6s cubic-bezier(.5,0,.9,.6) infinite; }",
           "@keyframes hit { 0%, 41% { opacity: 0; transform: scale(.4); } 43% { opacity: .9; } 62%, 100% { opacity: 0; transform: scale(2.4); } }",
           ".hit { animation: hit 6s ease-out infinite; transform-box: fill-box; transform-origin: center; }",
]
    desc = ("Defence in depth, outer to inner: " + ", ".join(d["rings"]) + ", with secrets in Vault at the core. "
            + " ".join(f"{a}: {b}." for a, b in d["items"]))
    o = [svg_open(W, H, d["title"], desc, "\n".join(css))]
    o.append("<defs>" + defs_gradients(t, "s")
             + f'<linearGradient id="s-sweep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["a1"]}" stop-opacity=".45"/>'
             f'<stop offset="1" stop-color="{t["a1"]}" stop-opacity="0"/></linearGradient>'
             f'<radialGradient id="s-core"><stop offset="0" stop-color="{t["a2"]}" stop-opacity=".35"/><stop offset="1" stop-color="{t["a2"]}" stop-opacity="0"/></radialGradient>'
             f'<clipPath id="s-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15"/></clipPath></defs>')
    o.append(card(W, H, t))
    o.append('<g clip-path="url(#s-clip)">')
    # rings: bands get a little denser toward the core
    o.append('<g class="fade-in">')
    for k, r in enumerate(radii):
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{t["a2"]}" fill-opacity="{0.035 + 0.012 * k:.3f}" stroke="{t["border"]}"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{radii[-1] + 14}" fill="url(#s-core)"/>')
    for k, label in enumerate(d["rings"]):
        y = cy - (radii[k] + radii[k + 1]) / 2 + 3.6
        o.append(f'<text x="{cx}" y="{y:.1f}" font-size="10.5" font-weight="600" text-anchor="middle" fill="{t["ink2"]}">{esc(label)}</text>')
    o.append(icon("vault", cx - 11, cy - 11, 22, t["ink"]))
    o.append("</g>")
    # radar sweep: a 40 degree wedge, rotating about the centre (inner group, so the CSS transform does not fight the translate)
    r0 = radii[0]
    ang = math.radians(40)
    wedge = f"M0 0L0 {-r0}A{r0} {r0} 0 0 1 {r0 * math.sin(ang):.1f} {-r0 * math.cos(ang):.1f}Z"
    o.append(f'<g transform="translate({cx},{cy})"><g class="sweep"><path d="{wedge}" fill="url(#s-sweep)"/>'
             f'<path d="M0 0L{r0 * math.sin(ang):.1f} {-r0 * math.cos(ang):.1f}" stroke="{t["a1"]}" stroke-opacity=".7" stroke-width="1.5"/></g></g>')
    # threats: they come in from outside and stop at the outer ring
    for k, a in enumerate([12, 58, 101, 147, 196, 238, 283, 326]):
        delay = -0.75 * k
        o.append(f'<g transform="translate({cx},{cy}) rotate({a})">'
                 f'<g class="th" style="animation-delay:{delay:.2f}s" opacity="0"><circle cx="{-r0 - 9}" cy="0" r="4.5" fill="{t["threat"]}"/></g>'
                 f'<circle class="hit" style="animation-delay:{delay:.2f}s" cx="{-r0 - 5}" cy="0" r="6" stroke="{t["threat"]}" stroke-width="1.5" opacity="0"/>'
                 f'</g>')
    o.append("</g>")
    # legend under the rings: status colour always with a shape and a label
    ly = H - 24
    o.append(f'<g class="fade-in" style="animation-delay:.6s"><circle cx="46" cy="{ly - 4}" r="4.5" fill="{t["threat"]}"/>'
             + glyph("x", 52, ly - 10, 12, t["threat"], 2)
             + f'<text x="70" y="{ly}" font-size="12.5" fill="{t["ink2"]}">{esc(d["legend"][0])}</text>'
             f'<path d="M318 {ly - 2}l10-9v9z" fill="{t["a1"]}" fill-opacity=".5"/>'
             f'<text x="336" y="{ly}" font-size="12.5" fill="{t["ink2"]}">{esc(d["legend"][1])}</text></g>')
    # checklist
    x0 = 600
    o.append(f'<text class="fade-up" x="{x0}" y="62" font-size="21" font-weight="700" fill="{t["ink"]}">{esc(d["title"])}</text>')
    o.append(f'<text class="fade-up" style="animation-delay:.1s" x="{x0}" y="88" font-size="14" fill="{t["ink2"]}">{esc(d["subtitle"])}</text>')
    for k, (head, body) in enumerate(d["items"]):
        y = 132 + k * 47
        o.append(f'<g class="fade-up" style="animation-delay:{0.25 + 0.12 * k:.2f}s">'
                 f'<circle cx="{x0 + 10}" cy="{y - 5}" r="10" fill="{t["surface2"]}" stroke="{t["good"]}" stroke-width="1.5"/>'
                 + glyph("check", x0 + 4, y - 11, 12, t["good"], 2.4)
                 + f'<text x="{x0 + 32}" y="{y}" font-size="14.5" font-weight="600" fill="{t["ink"]}">{esc(head)}</text>'
                 f'<text x="{x0 + 32}" y="{y + 19}" font-size="12.5" fill="{t["ink2"]}">{esc(body)}</text></g>')
    o.append("</svg>\n")
    return "\n".join(o)


# ---------------------------------------------------------------- kubernetes migration
def k8s(t, theme):
    d = P["k8s"]
    H, cyc = 470, 12.0
    by0, by1 = 108, 324                      # box top / bottom
    L = (36, 416)
    R = (784, 1164)
    hx, hy = 600, 214

    def pc(sec):
        return f"{max(0.0, min(100.0, sec / cyc * 100)):.2f}%"
    css = [f"@keyframes awslive {{ 0%, {pc(6.3)} {{ opacity: 1; }} {pc(7.2)}, {pc(11.3)} {{ opacity: 0; }} 100% {{ opacity: 1; }} }}"
           f" .awslive {{ animation: awslive {cyc:.0f}s ease-in-out infinite; }}",
           f"@keyframes retired {{ 0%, {pc(6.8)} {{ opacity: 0; }} {pc(7.3)}, {pc(11.3)} {{ opacity: 1; }} 100% {{ opacity: 0; }} }}"
           f" .retired {{ animation: retired {cyc:.0f}s ease-in-out infinite; }}",
           f"@keyframes fly {{ 0% {{ transform: translateX(0); opacity: 0; }} 2% {{ opacity: 1; }} 13% {{ transform: translateX({R[0] - L[1] - 16}px); opacity: 1; }}"
           f" 15%, 100% {{ transform: translateX({R[0] - L[1] - 16}px); opacity: 0; }} }}"
           f" .fly {{ animation: fly {cyc:.0f}s cubic-bezier(.5,0,.5,1) infinite; }}",
           f"@keyframes gpuj {{ 0%, {pc(7.4)} {{ opacity: 0; transform: scale(.6); }} {pc(7.9)}, {pc(11.3)} {{ opacity: 1; transform: none; }} 100% {{ opacity: 0; }} }}"
           f" .gpuj {{ animation: gpuj {cyc:.0f}s cubic-bezier(.2,.9,.3,1.25) infinite; transform-box: fill-box; transform-origin: center; }}"]
    right = d["right"]["nodes"]
    for k in range(len(right)):
        a = 2.3 + 0.36 * k
        css.append(f"@keyframes rp{k} {{ 0%, {pc(a)} {{ opacity: 0; }} {pc(a + 0.25)}, {pc(11.3)} {{ opacity: 1; }} 100% {{ opacity: 0; }} }}"
                   f" .rp{k} {{ animation: rp{k} {cyc:.0f}s linear infinite; }}")
    desc = (f'{d["title"]}. {d["subtitle"]}. Before: {d["left"]["caption"][0]}. After: {d["right"]["caption"][0]}; '
            f'{d["right"]["caption"][1]}. {d["staging"]["label"]}: {d["staging"]["text"]}, ' + " to ".join(d["staging"]["hops"]) + ".")
    o = [svg_open(W, H, d["title"], desc, "\n".join(css))]
    o.append("<defs>" + defs_gradients(t, "k") + "</defs>")
    o.append(card(W, H, t))
    o.append(f'<text class="fade-up" x="36" y="54" font-size="21" font-weight="700" fill="{t["ink"]}">{esc(d["title"])}</text>')
    o.append(f'<text class="fade-up" style="animation-delay:.1s" x="36" y="80" font-size="14" fill="{t["ink2"]}">{esc(d["subtitle"])}</text>')

    def box(x0, x1, name, meta, slug=None):
        out = [f'<rect x="{x0}" y="{by0}" width="{x1 - x0}" height="{by1 - by0}" rx="14" fill="{t["surface2"]}" stroke="{t["border"]}"/>']
        tx = x0 + 20
        if slug:
            out.append(icon(slug, tx, by0 + 19, 18, brand_or_ink(slug, t)))
            tx += 26
        out.append(f'<text x="{tx}" y="{by0 + 33}" font-size="15" font-weight="700" fill="{t["ink"]}">{esc(name)}'
                   f'<tspan dx="8" font-size="13" font-weight="400" fill="{t["ink2"]}">{esc(meta)}</tspan></text>')
        return "\n".join(out)

    # ---- left: AWS
    lt = d["left"]
    o.append('<g class="fade-up" style="animation-delay:.15s">' + box(*L, lt["name"], lt["meta"]))
    tw_, th_, g_ = 62, 42, 8
    lx0 = L[0] + (L[1] - L[0] - (5 * tw_ + 4 * g_)) / 2
    tiles = [(lx0 + (i % 5) * (tw_ + g_), 158 + (i // 5) * (th_ + g_)) for i in range(lt["nodes"])]
    for x, y in tiles:      # retired outline (the resting state)
        o.append(f'<rect x="{x:.1f}" y="{y}" width="{tw_}" height="{th_}" rx="7" stroke="{t["ink3"]}" stroke-dasharray="4 4" fill="none"/>')
    o.append('<g class="awslive" opacity="0">')
    for x, y in tiles:
        o.append(f'<rect x="{x:.1f}" y="{y}" width="{tw_}" height="{th_}" rx="7" fill="{t["surface3"]}" stroke="{t["border"]}"/>')
        for j in range(3):
            o.append(f'<rect x="{x + 12 + j * 14:.1f}" y="{y + 17}" width="8" height="8" rx="2" fill="{t["a2"]}"/>')
    o.append("</g>")
    rw = text_width("retired", 12, 600) + 22
    o.append(f'<g class="retired"><rect x="{L[1] - 20 - rw:.1f}" y="{by0 + 16}" width="{rw:.1f}" height="24" rx="12" fill="none" stroke="{t["ink3"]}" stroke-dasharray="3 3"/>'
             f'<text x="{L[1] - 20 - rw / 2:.1f}" y="{by0 + 32}" font-size="12" font-weight="600" text-anchor="middle" fill="{t["ink2"]}">retired</text></g>')
    o.append("</g>")

    # ---- conveyor + hub
    o.append(f'<path class="dash" d="M{L[1] + 6} {hy}H{hx - 50}M{hx + 50} {hy}H{R[0] - 6}" stroke="{t["ink3"]}" stroke-width="2" stroke-linecap="round"/>')
    for j in range(10):
        o.append(f'<rect class="fly" style="animation-delay:{0.8 + 0.42 * j:.2f}s" opacity="0" x="{L[1] + 4}" y="{hy - 5}" width="10" height="10" rx="2.5" fill="{t["a1"]}"/>')
    o.append(f'<g class="pop" style="animation-delay:.3s"><circle cx="{hx}" cy="{hy}" r="38" fill="{t["surface2"]}" stroke="url(#k-brand)" stroke-width="2"/>'
             + icon("argo", hx - 17, hy - 17, 34, brand_or_ink("argo", t)) + "</g>")
    o.append(f'<circle class="spin" cx="{hx}" cy="{hy}" r="47" stroke="{t["a2"]}" stroke-opacity=".6" stroke-width="1.5" stroke-dasharray="6 9"/>')
    o.append(f'<text x="{hx}" y="{hy + 74}" font-size="13.5" font-weight="700" text-anchor="middle" fill="{t["ink"]}">{esc(d["hub"][0])}</text>'
             f'<text x="{hx}" y="{hy + 93}" font-size="12.5" text-anchor="middle" fill="{t["ink2"]}">{esc(d["hub"][1])}</text>')

    # ---- right: own server
    rt = d["right"]
    o.append('<g class="fade-up" style="animation-delay:.25s">' + box(*R, rt["name"], rt["meta"], "dell"))
    cols, tw2, th2, g2 = 4, 80, 34, 8
    rx0 = R[0] + (R[1] - R[0] - (cols * tw2 + (cols - 1) * g2)) / 2
    names = rt["nodes"] + [rt["joined"]]
    for k, nm in enumerate(names):
        x, y = rx0 + (k % cols) * (tw2 + g2), 152 + (k // cols) * (th2 + g2)
        gpu = k == len(names) - 1
        o.append(f'<g class="{"gpuj" if gpu else ""}">' if gpu else "<g>")
        o.append(f'<rect x="{x:.1f}" y="{y}" width="{tw2}" height="{th2}" rx="7" fill="{t["surface3"]}" '
                 f'stroke="{t["a3"] if gpu else (t["a2"] if nm == "control plane" else t["border"])}"/>')
        o.append(f'<text x="{x + 7:.1f}" y="{y + 14}" font-size="10" font-weight="600" fill="{t["ink2"]}">{esc(nm)}</text>')
        cls = "" if gpu else f' class="rp{k}"'
        o.append(f'<g{cls}>' + "".join(f'<rect x="{x + 8 + j * 12:.1f}" y="{y + 20}" width="8" height="8" rx="2" fill="{t["a3"] if gpu else t["a2"]}"/>'
                                       for j in range(2 if nm == "control plane" else 4)) + "</g>")
        o.append("</g>")
    o.append("</g>")

    # ---- captions
    for (x0, _), cap in ((L, lt["caption"]), (R, rt["caption"])):
        o.append(f'<g class="fade-in" style="animation-delay:.5s"><text x="{x0 + 2}" y="{by1 + 26}" font-size="12.5" fill="{t["ink2"]}">{esc(cap[0])}</text>'
                 f'<text x="{x0 + 2}" y="{by1 + 45}" font-size="12.5" fill="{t["ink2"]}">{esc(cap[1])}</text></g>')

    # ---- staging upgrade hops
    st = d["staging"]
    sy = 418
    o.append(f'<path d="M36 {sy - 34}H{W - 36}" stroke="{t["grid"]}"/>')
    o.append(f'<text x="36" y="{sy + 5}" font-size="14" font-weight="700" fill="{t["ink"]}">{esc(st["label"])}</text>')
    x = 116
    for k, v in enumerate(st["hops"]):
        w = text_width(v, 12.5, 600) + 34
        o.append(f'<g class="pop" style="animation-delay:{0.6 + 0.3 * k:.2f}s"><rect x="{x:.1f}" y="{sy - 12}" width="{w:.1f}" height="26" rx="13" '
                 f'fill="{t["surface2"]}" stroke="{t["good"] if k else t["border"]}"/>'
                 + (glyph("check", x + 9, sy - 5, 12, t["good"], 2.4) if k else f'<circle cx="{x + 15:.1f}" cy="{sy + 1}" r="3" fill="{t["ink3"]}"/>')
                 + f'<text x="{x + 25:.1f}" y="{sy + 5.5}" font-size="12.5" font-weight="600" fill="{t["ink"]}">{esc(v)}</text></g>')
        x += w
        if k < len(st["hops"]) - 1:
            o.append(f'<path class="grow" style="animation-delay:{0.75 + 0.3 * k:.2f}s" d="M{x + 5:.1f} {sy + 1}h14" stroke="{t["ink3"]}" stroke-width="1.5"/>'
                     f'<path d="M{x + 16:.1f} {sy - 2.5}l4 3.5-4 3.5" stroke="{t["ink3"]}" stroke-width="1.5" fill="none"/>')
            x += 26
    o.append(f'<text class="fade-in" style="animation-delay:2s" x="{x + 18:.1f}" y="{sy + 5}" font-size="12.5" fill="{t["ink2"]}">{esc(st["text"])}</text>')
    o.append("</svg>\n")
    return "\n".join(o)


# ---------------------------------------------------------------- mlops loop
def mlops(t, theme):
    d = P["mlops"]
    H, cx, cy, R, nr, cyc = 462, 372, 236, 134, 30, 12.0
    st = d["stages"]
    n = len(st)
    angs = [-90 + 360 * k / n for k in range(n)]
    pos = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in angs]

    def pc(sec):
        return f"{max(0.0, min(100.0, sec / cyc * 100)):.2f}%"
    css = [f".orbit {{ animation: spin {cyc:.0f}s linear infinite; }}"]
    for k in range(n):
        a = k * cyc / n
        if k == 0:
            kf = f"0% {{ opacity: 1; }} {pc(1.3)}, {pc(cyc - 0.4)} {{ opacity: 0; }} 100% {{ opacity: 1; }}"
        else:
            kf = f"0%, {pc(a - 0.3)} {{ opacity: 0; }} {pc(a)} {{ opacity: 1; }} {pc(a + 1.3)}, 100% {{ opacity: 0; }}"
        css.append(f"@keyframes act{k} {{ {kf} }} .act{k} {{ animation: act{k} {cyc:.0f}s ease-in-out infinite; }}")
    desc = (f'{d["title"]}. A loop: ' + ", ".join(f"{s[1]} ({s[2]})" for s in st) + f', around {d["center"][0]} {d["center"][1]}. '
            + d["learned_title"] + ": " + " ".join(d["learned"]) + " " + d["now"] + ".")
    o = [svg_open(W, H, d["title"], desc, "\n".join(css))]
    o.append("<defs>" + defs_gradients(t, "m")
             + f'<radialGradient id="m-core"><stop offset="0" stop-color="{t["a3"]}" stop-opacity=".30"/><stop offset="1" stop-color="{t["a3"]}" stop-opacity="0"/></radialGradient>'
             + '<filter id="m-glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="4"/></filter></defs>')
    o.append(card(W, H, t))
    # orbit ring, a comet that travels it, and the core
    o.append(f'<circle class="fade-in" cx="{cx}" cy="{cy}" r="{R}" stroke="{t["border"]}" stroke-width="2"/>')
    arc = 70
    ea = math.radians(-90)
    sa = math.radians(-90 - arc)
    o.append(f'<g transform="translate({cx},{cy})"><g class="orbit">'
             f'<path d="M{R * math.cos(sa):.1f} {R * math.sin(sa):.1f}A{R} {R} 0 0 1 {R * math.cos(ea):.1f} {R * math.sin(ea):.1f}" '
             f'stroke="url(#m-brand)" stroke-width="3" stroke-linecap="round"/>'
             f'<circle cx="0" cy="{-R}" r="10" fill="{t["a1"]}" opacity="{t["glow"]}" filter="url(#m-glow)"/>'
             f'<circle cx="0" cy="{-R}" r="4.5" fill="{t["a1"]}"/></g></g>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="74" fill="url(#m-core)"/>')
    o.append(f'<g class="pop" style="animation-delay:.2s"><circle cx="{cx}" cy="{cy}" r="52" fill="{t["surface2"]}" stroke="url(#m-brand)" stroke-width="2"/>'
             + icon("nvidia", cx - 14, cy - 30, 28, brand_or_ink("nvidia", t))
             + f'<text x="{cx}" y="{cy + 16}" font-size="14" font-weight="700" text-anchor="middle" fill="{t["ink"]}">{esc(d["center"][0])}</text>'
             f'<text x="{cx}" y="{cy + 33}" font-size="11.5" text-anchor="middle" fill="{t["ink2"]}">{esc(d["center"][1])}</text></g>')
    o.append(f'<circle class="ping" cx="{cx}" cy="{cy}" r="52" stroke="{t["a3"]}" stroke-width="1.5"/>')
    for k, ((spec, name, tool), (x, y), a) in enumerate(zip(st, pos, angs)):
        o.append(f'<g class="pop" style="animation-delay:{0.35 + 0.1 * k:.2f}s">')
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{nr}" fill="{t["surface2"]}" stroke="{t["border"]}" stroke-width="1.5"/>')
        o.append(f'<circle class="act{k}" cx="{x:.1f}" cy="{y:.1f}" r="{nr}" fill="{t["surface3"]}" stroke="url(#m-brand)" stroke-width="2.2" opacity="0"/>')
        o.append(any_icon(spec, x, y, 24, brand_or_ink(spec, t) if spec not in GLYPHS else t["ink"]))
        ca = math.cos(math.radians(a))
        if abs(ca) < 0.2:                       # top or bottom: label above / below the node
            anchor, lx = "middle", x
            ly = y - nr - 30 if math.sin(math.radians(a)) < 0 else y + nr + 22
        else:
            anchor = "start" if ca > 0 else "end"
            lx, ly = x + (nr + 12) * (1 if ca > 0 else -1), y - 3
        o.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="13.5" font-weight="700" text-anchor="{anchor}" fill="{t["ink"]}">{esc(name)}</text>'
                 f'<text x="{lx:.1f}" y="{ly + 18:.1f}" font-size="12" text-anchor="{anchor}" fill="{t["ink2"]}">{esc(tool)}</text>')
        o.append("</g>")
    # right column: title + lessons
    x0, tw = 756, W - 36 - 756
    o.append(f'<text class="fade-up" x="{x0}" y="62" font-size="21" font-weight="700" fill="{t["ink"]}">{esc(d["title"].split(": ", 1)[0])}</text>')
    sub = wrap(d["title"].split(": ", 1)[1], 14, tw) + wrap(d["subtitle"], 14, tw)
    for k, line in enumerate(sub):
        o.append(f'<text class="fade-up" style="animation-delay:.08s" x="{x0}" y="{88 + 20 * k}" font-size="14" fill="{t["ink2"]}">{esc(line)}</text>')
    y = 88 + 20 * len(sub) + 26
    o.append(f'<text class="fade-up" style="animation-delay:.2s" x="{x0}" y="{y}" font-size="15" font-weight="700" fill="{t["ink"]}">{esc(d["learned_title"])}</text>')
    y += 28
    for k, item in enumerate(d["learned"]):
        lines = wrap(item, 13, tw - 22)
        o.append(f'<g class="fade-up" style="animation-delay:{0.3 + 0.12 * k:.2f}s"><rect x="{x0}" y="{y - 10}" width="8" height="8" rx="2" fill="url(#m-brand)"/>')
        for j, line in enumerate(lines):
            o.append(f'<text x="{x0 + 20}" y="{y + 18 * j}" font-size="13" fill="{t["ink2"]}">{esc(line)}</text>')
        o.append("</g>")
        y += 18 * len(lines) + 14
    o.append(f'<g class="fade-in" style="animation-delay:1.2s">' + glyph("book", x0, y + 4, 15, t["a3"], 1.8)
             + f'<text x="{x0 + 22}" y="{y + 16}" font-size="13" font-weight="600" fill="{t["ink"]}">{esc(d["now"])}</text></g>')
    if y + 30 > H:
        raise SystemExit(f"mlops: lessons need {y + 30}px, card is {H}px")
    o.append("</svg>\n")
    return "\n".join(o)


# ---------------------------------------------------------------- journey (rendered daily: the current role keeps growing)
def _months(ym):
    y, m = ym.split("-")
    return int(y) * 12 + int(m) - 1


def journey(t, theme, today="2026-12"):
    d = P["journey"]
    lanes = d["lanes"]
    m0 = _months(d["start"])
    now = _months(today)
    m1 = (now // 12 + 1) * 12                    # the axis runs to the end of the current year
    ax0, ax1 = 236, W - 56
    lane_h = 44
    top = 136
    my = top + len(lanes) * lane_h + 58          # milestone axis

    def X(m):
        return ax0 + (ax1 - ax0) * (m - m0) / (m1 - m0)
    MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

    def label(ym):
        return "now" if ym == "now" else f"{MON[int(ym[5:]) - 1]} {ym[:4]}"
    # milestone labels: first row (above 1, below 1, above 2, below 2) where the label does not overlap another
    rows_y = [my - 16, my + 26, my - 36, my + 46]
    taken = [[] for _ in rows_y]
    ms = []
    for ym, txt in d["milestones"]:
        x = X(_months(ym) + 0.5)
        w = text_width(label(ym), 12, 600) + 8 + text_width(txt, 12)
        anchor = "end" if x + w / 2 > ax1 + 20 else ("start" if x - w / 2 < ax0 - 40 else "middle")
        lo = x - w if anchor == "end" else (x if anchor == "start" else x - w / 2)
        for r, spans in enumerate(taken):
            if all(lo + w + 14 < a or lo > b + 14 for a, b in spans):
                spans.append((lo, lo + w))
                ms.append((x, ym, txt, anchor, r))
                break
    H = max(y for y in (rows_y[r] for *_, r in ms)) + 30 if ms else my + 40
    H = max(H, my + 44)
    o = [svg_open(W, H, d["title"], d["subtitle"] + ". " + "; ".join(
        f'{ln["name"]}, {ln["role"]}, {ln.get("dates") or (label(ln["from"]) + " to " + label(ln["to"]))}' for ln in lanes) + ". Milestones: "
        + "; ".join(f"{label(m)} {txt}" for m, txt in d["milestones"]) + ".")]
    o.append("<defs>" + defs_gradients(t, "j")
             + f'<linearGradient id="j-edu" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["a3"]}" stop-opacity=".55"/>'
             f'<stop offset="1" stop-color="{t["a3"]}"/></linearGradient></defs>')
    o.append(card(W, H, t))
    o.append(f'<text class="fade-up" x="36" y="54" font-size="21" font-weight="700" fill="{t["ink"]}">{esc(d["title"])}</text>')
    o.append(f'<text class="fade-up" style="animation-delay:.1s" x="36" y="80" font-size="14" fill="{t["ink2"]}">{esc(d["subtitle"])}</text>')
    for yr in range(m0 // 12, m1 // 12 + 1):
        x = X(yr * 12)
        o.append(f'<path d="M{x:.1f} {top - 22}V{top + len(lanes) * lane_h}" stroke="{t["grid"]}"/>')
        if yr * 12 < m1:
            o.append(f'<text x="{x + 6:.1f}" y="{top - 10}" font-size="12" font-weight="600" fill="{t["ink3"]}">{yr}</text>')
    for k, ln in enumerate(lanes):
        y = top + 6 + k * lane_h
        a, b = _months(ln["from"]), (now if ln["to"] == "now" else _months(ln["to"]))
        x0, x1 = X(a), X(b + (1 if ln["to"] == "now" else 0))
        o.append(f'<g class="fade-in"><text x="36" y="{y + 9}" font-size="13.5" font-weight="700" fill="{t["ink"]}">{esc(ln["name"])}</text>'
                 f'<text x="36" y="{y + 26}" font-size="12" fill="{t["ink2"]}">{esc(ln["role"])}</text></g>')
        fill = "url(#j-edu)" if ln["kind"] == "edu" else "url(#j-brand)"
        o.append(f'<rect class="grow" style="animation-delay:{0.3 + 0.35 * (len(lanes) - 1 - k):.2f}s" x="{x0:.1f}" y="{y}" width="{max(x1 - x0, 6):.1f}" '
                 f'height="24" rx="12" fill="{fill}"/>')
        dates = ln.get("dates") or f'{label(ln["from"])} to {label(ln["to"])}'
        dw = text_width(dates, 12, 600)
        if x1 - x0 > dw + 24:
            ink = "#ffffff" if theme == "light" or ln["kind"] == "edu" else t["surface"]
            o.append(f'<text class="fade-in" style="animation-delay:1.4s" x="{x0 + 12:.1f}" y="{y + 16.5}" font-size="12" font-weight="600" fill="{ink}">{esc(dates)}</text>')
        else:
            o.append(f'<text class="fade-in" style="animation-delay:1.4s" x="{x0 - 10:.1f}" y="{y + 16.5}" font-size="12" font-weight="600" text-anchor="end" fill="{t["ink2"]}">{esc(dates)}</text>')
    xn = X(now + 1)
    yn = top + 6 + 12
    o.append(f'<path d="M{xn:.1f} {top - 22}V{top + len(lanes) * lane_h}" stroke="{t["a1"]}" stroke-dasharray="3 4"/>'
             f'<circle class="ping" cx="{xn:.1f}" cy="{yn}" r="6" fill="{t["a1"]}"/><circle cx="{xn:.1f}" cy="{yn}" r="4" fill="{t["a1"]}"/>')
    o.append(f'<path d="M{ax0:.1f} {my}H{ax1:.1f}" stroke="{t["border"]}" stroke-width="1.5"/>')
    o.append(f'<text x="36" y="{my + 5}" font-size="13.5" font-weight="700" fill="{t["ink"]}">Milestones</text>')
    for k, (x, ym, txt, anchor, r) in enumerate(ms):
        ty = rows_y[r]
        if r >= 2:   # second-row labels get a thin leader to their marker
            o.append(f'<path class="fade-in" style="animation-delay:{1.1 + 0.15 * k:.2f}s" d="M{x:.1f} {my + (-7 if ty < my else 7)}V{ty + (5 if ty < my else -13)}" stroke="{t["border"]}"/>')
        o.append(f'<g class="pop" style="animation-delay:{1.0 + 0.15 * k:.2f}s"><rect x="{x - 4.5:.1f}" y="{my - 4.5}" width="9" height="9" rx="2" '
                 f'transform="rotate(45 {x:.1f} {my})" fill="{t["surface"]}" stroke="{t["a2"]}" stroke-width="2"/></g>')
        o.append(f'<text class="fade-in" style="animation-delay:{1.1 + 0.15 * k:.2f}s" x="{x:.1f}" y="{ty}" font-size="12" '
                 f'text-anchor="{anchor}" fill="{t["ink2"]}"><tspan font-weight="600" fill="{t["ink"]}">{label(ym)}</tspan>  {esc(txt)}</text>')
    o.append("</svg>\n")
    return "\n".join(o)


# ---------------------------------------------------------------- toolbox
def stack(t, theme):
    groups = P["stack"]
    lx, px0, px1, rh = 36, 206, W - 36, 40
    rows, y = [], 104
    for name, items in groups:
        x, first = px0, y
        placed = []
        for slug, lbl in items:
            w = 12 + (16 + 7 if True else 0) + text_width(lbl, 13, 500) + 12
            if x + w > px1:
                x, y = px0, y + rh
            placed.append((x, y, slug, lbl))
            x += w + 8
        rows.append((name, first, placed))
        y += rh + 14
    H = y + 14
    css = ("@keyframes shine { 0% { transform: translateX(-500px); } 55%, 100% { transform: translateX(1700px); } }"
           " .shine { animation: shine 9s ease-in-out infinite; }")
    names = "; ".join(f'{n}: ' + ", ".join(lbl for _, lbl in items) for n, items in groups)
    o = [svg_open(W, H, "Toolbox", names, css)]
    o.append("<defs>" + defs_gradients(t, "b")
             + f'<linearGradient id="b-shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["a1"]}" stop-opacity="0"/>'
             f'<stop offset=".5" stop-color="{t["a1"]}" stop-opacity="{0.10 if theme == "dark" else 0.08}"/><stop offset="1" stop-color="{t["a1"]}" stop-opacity="0"/></linearGradient>'
             f'<clipPath id="b-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15"/></clipPath></defs>')
    o.append(card(W, H, t))
    o.append(f'<text class="fade-up" x="36" y="54" font-size="21" font-weight="700" fill="{t["ink"]}">Toolbox</text>')
    o.append(f'<text class="fade-up" style="animation-delay:.1s" x="36" y="80" font-size="14" fill="{t["ink2"]}">'
             'Tools I have run in production or built with, not a reading list</text>')
    n = 0
    for name, first, placed in rows:
        o.append(f'<text class="fade-in" x="{lx}" y="{first + 20}" font-size="13.5" font-weight="700" fill="{t["ink"]}">{esc(name)}</text>')
        for x, y, slug, lbl in placed:
            dl = 0.15 + 0.018 * n
            n += 1
            if slug:
                svg, _ = pill(x, y, lbl, t, slug, delay=dl)
            else:      # no logo: a monogram keeps the row aligned
                tw = text_width(lbl, 13, 500)
                svg = (f'<g class="pop" style="animation-delay:{dl:.2f}s"><rect x="{x:.1f}" y="{y}" width="{12 + 23 + tw + 12:.1f}" height="30" rx="15" '
                       f'fill="{t["surface2"]}" stroke="{t["border"]}"/><circle cx="{x + 20:.1f}" cy="{y + 15}" r="8" fill="{t["surface3"]}" stroke="{t["border"]}"/>'
                       f'<text x="{x + 20:.1f}" y="{y + 18.5}" font-size="9.5" font-weight="700" text-anchor="middle" fill="{t["ink2"]}">{esc(lbl[0].upper())}</text>'
                       f'<text x="{x + 35:.1f}" y="{y + 19.7}" font-size="13" font-weight="500" fill="{t["ink"]}">{esc(lbl)}</text></g>')
            o.append(svg)
    o.append(f'<g clip-path="url(#b-clip)"><rect class="shine" x="0" y="0" width="420" height="{H}" fill="url(#b-shine)" transform="skewX(-18)"/></g>')
    o.append("</svg>\n")
    return "\n".join(o)


# ---------------------------------------------------------------- footer + button
def footer(t, theme):
    d = P["footer"]
    H = 170
    css = ("@keyframes wave { to { transform: translateX(-600px); } }"
           " .w1 { animation: wave 14s linear infinite; } .w2 { animation: wave 9s linear infinite; } .w3 { animation: wave 21s linear infinite; }")
    o = [svg_open(W, H, d["motto"], d["sign"], css)]
    o.append("<defs>" + defs_gradients(t, "f")
             + f'<clipPath id="f-clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="15"/></clipPath></defs>')
    o.append(card(W, H, t))

    def wave_path(base, amp, phase):
        pts = []
        for i in range(0, 2401, 20):
            pts.append(f"{i} {base + amp * math.sin((i / 600) * 2 * math.pi + phase):.1f}")
        return "M" + "L".join(pts) + f"L2400 {H}L0 {H}Z"
    o.append('<g clip-path="url(#f-clip)">')
    for cls, base, amp, ph, col, op in (("w3", 112, 10, 0.0, t["a3"], 0.16), ("w1", 124, 12, 1.4, t["a2"], 0.18), ("w2", 138, 8, 2.6, t["a1"], 0.20)):
        o.append(f'<g class="{cls}"><path d="{wave_path(base, amp, ph)}" fill="{col}" fill-opacity="{op}"/></g>')
    o.append("</g>")
    o.append(f'<text class="fade-up" x="{W / 2}" y="68" font-size="26" font-weight="800" text-anchor="middle" fill="url(#f-brand)">{esc(d["motto"])}</text>')
    o.append(f'<text class="fade-up" style="animation-delay:.2s" x="{W / 2}" y="96" font-size="13.5" text-anchor="middle" fill="{t["ink2"]}">{esc(d["sign"])}</text>')
    o.append("</svg>\n")
    return "\n".join(o)


def button(t, theme):
    label = P["button"]
    w, h = 300, 52
    o = [svg_open(w, h, label, "Opens the LinkedIn profile of Abdur Razzaq")]
    o.append("<defs>" + defs_gradients(t, "n") + "</defs>")
    o.append(f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{(h - 2) / 2}" fill="{t["surface2"]}" stroke="url(#n-brand)" stroke-width="2"/>')
    o.append(glyph("link", 26, h / 2 - 10, 20, t["a2"], 2))
    o.append(f'<text x="58" y="{h / 2 + 5.5}" font-size="16" font-weight="700" fill="{t["ink"]}">{esc(label)}</text>')
    o.append(f'<g class="breathe">' + glyph("arrow", w - 46, h / 2 - 9, 18, t["a2"], 2.2) + "</g>")
    o.append("</svg>\n")
    return "\n".join(o)


CARDS = {"hero": hero, "impact": impact, "pipeline": pipeline, "security": security, "k8s": k8s, "mlops": mlops,
         "stack": stack, "footer": footer, "button": button}


def main(argv):
    names = argv[1:] or list(CARDS)
    out_dir = os.path.join(ROOT, "assets")
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        for theme, t in THEMES.items():
            svg = CARDS[name](t, theme)
            with open(os.path.join(out_dir, f"{name}-{theme}.svg"), "w", encoding="utf-8") as f:
                f.write(svg)
            print(f"assets/{name}-{theme}.svg {len(svg.encode()) // 1024} KB")


if __name__ == "__main__":
    main(sys.argv)
