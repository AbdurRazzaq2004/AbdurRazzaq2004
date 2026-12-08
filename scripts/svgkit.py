"""Shared pieces for the profile visuals: theme tokens, text measurement, wrapping, icons and animation CSS.

Every visual is a self-contained SVG shown through an <img> on GitHub: no scripts, no external resources,
CSS and SMIL animation only. Each element's resting state is its final state, so an SVG that is shown
without animation (reduced motion, an old renderer) still reads correctly.
"""
import html
import json
import os

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

# Surfaces match GitHub's own canvases, so the cards sit flush in either theme.
# Data colors (heat, bar) follow one sequential blue ramp: more is darker in light mode, brighter in dark mode.
THEMES = {
    "dark": {
        "surface": "#0d1117", "surface2": "#161b22", "surface3": "#1c2128", "border": "#30363d",
        "ink": "#e6edf3", "ink2": "#9da7b3", "ink3": "#6e7681", "grid": "#21262d",
        "a1": "#22d3ee", "a2": "#3b82f6", "a3": "#a78bfa", "glow": 0.55,
        "good": "#3fb950", "merged": "#a371f7", "open": "#3fb950", "closed": "#f85149", "threat": "#f85149",
        "heat": ["#1c2128", "#0c3d80", "#1f65c8", "#4b9cf2", "#a8d0fa"], "bar": "#4b9cf2",
        "term_bg": "#010409", "term_bar": "#161b22", "term_ink": "#e6edf3", "term_dim": "#7d8590",
        "term_ok": "#3fb950", "term_prompt": "#58a6ff",
    },
    "light": {
        "surface": "#ffffff", "surface2": "#f6f8fa", "surface3": "#eef1f5", "border": "#d0d7de",
        "ink": "#1f2328", "ink2": "#59636e", "ink3": "#818b98", "grid": "#eaeef2",
        "a1": "#0891b2", "a2": "#2563eb", "a3": "#7c3aed", "glow": 0.28,
        "good": "#1a7f37", "merged": "#8250df", "open": "#1a7f37", "closed": "#cf222e", "threat": "#cf222e",
        "heat": ["#ebeef2", "#a4c9f4", "#5a9cea", "#1f6ad0", "#0a3a7c"], "bar": "#1f6ad0",
        "term_bg": "#0d1117", "term_bar": "#161b22", "term_ink": "#e6edf3", "term_dim": "#7d8590",
        "term_ok": "#3fb950", "term_prompt": "#58a6ff",
    },
}

HERE = os.path.dirname(os.path.abspath(__file__))
_ICONS = None


def icons():
    global _ICONS
    if _ICONS is None:
        with open(os.path.join(HERE, "data", "icons.json"), encoding="utf-8") as f:
            _ICONS = json.load(f)["icons"]
    return _ICONS


def esc(s):
    return html.escape(str(s), quote=True)


# Approximate advance widths (Arial/Helvetica, per 1000 em) with a margin for SF Pro / Segoe UI.
_W = dict(zip(" !\"#$%&'()*+,-./0123456789:;<=>?@", [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278,
                                                        278] + [556] * 10 + [278, 278, 584, 584, 584, 556, 1015]))
_W.update(dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", [667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778, 667,
                                                   778, 722, 667, 611, 722, 667, 944, 667, 667, 611])))
_W.update(dict(zip("abcdefghijklmnopqrstuvwxyz", [556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556, 556,
                                                   556, 333, 500, 278, 556, 500, 722, 500, 500, 500])))
_W.update({chr(160): 278})
_W.update({"[": 278, "]": 278, "_": 556, "|": 260, "~": 584, "{": 334, "}": 334, "→": 1000, "·": 278})


def text_width(s, size, weight=400, mono=False):
    if mono:
        return len(s) * size * 0.602
    w = sum(_W.get(c, 600) for c in s) / 1000.0 * size
    return w * (1.10 if weight >= 600 else 1.05)


def wrap(s, size, max_w, weight=400, mono=False):
    words, lines, cur = [w for w in s.split(" ") if w], [], ""     # split on plain spaces only: a no-break space keeps "16.7 s" together
    for w in words:
        trial = (cur + " " + w).strip()
        if text_width(trial, size, weight, mono) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def svg_open(w, h, title, desc, extra_css="", theme=None):
    css = BASE_CSS + extra_css
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="t d" fill="none">\n<title id="t">{esc(title)}</title>\n'
            f'<desc id="d">{esc(desc)}</desc>\n<style>{css}</style>\n')


def card(w, h, t, r=16, inset=0.5):
    return (f'<rect x="{inset}" y="{inset}" width="{w - 2 * inset}" height="{h - 2 * inset}" rx="{r}" '
            f'fill="{t["surface"]}" stroke="{t["border"]}"/>\n')


def icon(slug, x, y, size, fill):
    """A Simple Icons glyph (24x24 viewBox) placed at x,y and scaled to size."""
    ic = icons().get(slug)
    if not ic:
        return ""
    s = size / 24.0
    return f'<path transform="translate({x:.1f},{y:.1f}) scale({s:.4f})" d="{ic["d"]}" fill="{fill}"/>'


def _lum(hexcolor):
    hexcolor = hexcolor.lstrip("#")
    r, g, b = (int(hexcolor[i:i + 2], 16) / 255 for i in (0, 2, 4))

    def ch(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = _lum(a), _lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def brand_or_ink(slug, t, bg=None):
    """The brand color when it is legible on the tile, otherwise the theme ink."""
    ic = icons().get(slug)
    bg = bg or t["surface2"]
    if ic and contrast(ic["hex"], bg) >= 3.0:
        return ic["hex"]
    return t["ink"]


def defs_gradients(t, prefix="g"):
    return (f'<linearGradient id="{prefix}-brand" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{t["a1"]}"/><stop offset=".5" stop-color="{t["a2"]}"/>'
            f'<stop offset="1" stop-color="{t["a3"]}"/></linearGradient>\n')


BASE_CSS = f"""
text {{ font-family: {SANS}; }}
.mono {{ font-family: {MONO}; }}
.fade-up {{ animation: fade-up .9s cubic-bezier(.2,.7,.2,1) both; }}
@keyframes fade-up {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
.fade-in {{ animation: fade-in 1s ease both; }}
@keyframes fade-in {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
.pop {{ animation: pop .7s cubic-bezier(.2,.9,.3,1.25) both; transform-box: fill-box; transform-origin: center; }}
@keyframes pop {{ from {{ opacity: 0; transform: scale(.55); }} to {{ opacity: 1; transform: none; }} }}
.draw {{ stroke-dasharray: 100; animation: draw 1.8s cubic-bezier(.4,0,.2,1) both; }}
@keyframes draw {{ from {{ stroke-dashoffset: 100; }} to {{ stroke-dashoffset: 0; }} }}
.grow {{ animation: grow 1s cubic-bezier(.2,.7,.2,1) both; transform-box: fill-box; transform-origin: left center; }}
@keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: none; }} }}
.ping {{ animation: ping 2.4s cubic-bezier(0,0,.2,1) infinite; transform-box: fill-box; transform-origin: center; }}
@keyframes ping {{ 0% {{ opacity: .55; transform: scale(1); }} 80%, 100% {{ opacity: 0; transform: scale(2.6); }} }}
.breathe {{ animation: breathe 3.2s ease-in-out infinite; }}
@keyframes breathe {{ 0%, 100% {{ opacity: .55; }} 50% {{ opacity: 1; }} }}
.blink {{ animation: blink 1.1s steps(1) infinite; }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
.spin {{ animation: spin 9s linear infinite; transform-box: fill-box; transform-origin: center; }}
@keyframes spin {{ to {{ transform: rotate(360deg); }} }}
.dash {{ stroke-dasharray: 4 8; animation: dash 1.2s linear infinite; }}
@keyframes dash {{ to {{ stroke-dashoffset: -12; }} }}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
"""
