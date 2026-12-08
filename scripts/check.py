#!/usr/bin/env python3
"""Content and safety checks for the profile. Runs in CI and before every push.

    python3 scripts/check.py [dir ...]      SVG directories to check (default: assets)

README.md and scripts/data/*.json are always checked. Exits non-zero on any finding.
"""
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_KB = 160
# anything that would load or run something outside the file itself
UNSAFE = re.compile(r"""<script|<foreignObject|@import|\son[a-z]+\s*=|(?:href|src)\s*=\s*["'](?!#)|url\(\s*["']?(?!#)""", re.I)
DASHES = re.compile("[–—―]")
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️]")
INVISIBLE = re.compile("[​-‏‪-‮⁦-⁩﻿]")
LEAKS = {
    "IPv4 address": re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
    "e-mail address": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "GitHub token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})"),
    "AWS key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "money amount": re.compile(r"[$€£]\s?\d"),
}


def visible_text(raw):
    """What a reader can see or a screen reader can hear: text nodes, title and desc. Path data is numbers only and
    trips the IPv4 pattern ("11.5.5.5" is valid compressed path syntax), so it is not scanned for content."""
    root = ET.fromstring(raw)
    return "\n".join(t.strip() for t in root.itertext() if t.strip() and not t.lstrip().startswith(("text {", "@keyframes", ".")))


def text_problems(name, text, svg=False):
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        if DASHES.search(line):
            out.append(f"{name}:{n}: en/em dash")
        if EMOJI.search(line):
            out.append(f"{name}:{n}: emoji")
        if INVISIBLE.search(line):
            out.append(f"{name}:{n}: invisible or bidi character")
        for what, rx in LEAKS.items():
            if rx.search(line):
                out.append(f"{name}:{n}: {what}")
    return out


def unsafe_problems(name, raw):
    raw = raw.replace('xmlns="http://www.w3.org/2000/svg"', "")
    return [f"{name}:{n}: external reference, script or event handler"
            for n, line in enumerate(raw.splitlines(), 1) if UNSAFE.search(line)]


def main(dirs):
    problems = []
    for path in [os.path.join(ROOT, "README.md")] + sorted(glob.glob(os.path.join(ROOT, "scripts", "data", "*.json"))):
        text = open(path, encoding="utf-8").read()
        if path.endswith("icons.json"):      # third-party path data: only the names are prose
            import json
            text = "\n".join(v.get("title", "") for v in json.loads(text)["icons"].values())
        problems += text_problems(os.path.relpath(path, ROOT), text)
    n = 0
    for d in dirs or [os.path.join(ROOT, "assets")]:
        for path in sorted(glob.glob(os.path.join(d, "*.svg"))):
            n += 1
            name = os.path.relpath(path, ROOT) if path.startswith(ROOT) else path
            raw = open(path, encoding="utf-8").read()
            try:
                problems += text_problems(name + " (visible text)", visible_text(raw))
            except ET.ParseError as e:
                problems.append(f"{name}: not well-formed XML ({e})")
            if len(raw.encode()) > MAX_KB * 1024:
                problems.append(f"{name}: {len(raw.encode()) // 1024} KB is over the {MAX_KB} KB budget")
            problems += unsafe_problems(name, raw)
    if n == 0:
        problems.append("no SVG files found in " + ", ".join(dirs or ["assets"]))
    for p in problems:
        print("FAIL " + p)
    print(f"{'FAILED' if problems else 'PASS'}: {n} SVG files, README and data checked, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
