#!/usr/bin/env python3
"""Generate the profile README SVG assets in light + dark variants.

Design concept: the README reads like a transcript. The header is the 5' end
(with a live sashimi plot), each section is an "exon", and the footer is the
3' UTR with a poly(A) tail. Colours follow the IGV nucleotide convention
(A green, C blue, G orange, T red) on top of GitHub's Primer neutrals, so the
cards feel native in both GitHub themes.

Usage:  python3 scripts/build_assets.py      (writes into ./assets)
"""
from __future__ import annotations

import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "light": dict(
        card="#FFFFFF", card2="#F6F8FA", panel="#F6F8FA", border="#D0D7DE",
        text="#1F2328", muted="#59636E", faint="#818B98", grid="#D8DEE4",
        on_accent="#FFFFFF", glow=0.10, cov=0.55, exon="#1F2328",
        A="#1A7F37", C="#0969DA", G="#BC4C00", T="#CF222E", P="#8250DF", Q="#1B7C83",
    ),
    "dark": dict(
        card="#0D1117", card2="#161B22", panel="#161B22", border="#30363D",
        text="#E6EDF3", muted="#9198A1", faint="#6E7681", grid="#30363D",
        on_accent="#0D1117", glow=0.16, cov=0.80, exon="#C9D1D9",
        A="#3FB950", C="#58A6FF", G="#F0883E", T="#FF7B72", P="#BC8CFF", Q="#39C5CF",
    ),
}


# ----------------------------------------------------------------- helpers
def tw(s: str, size: float, k: float = 0.53) -> float:
    """Rough text-width estimate for layout (system sans ≈ 0.53em/char)."""
    return len(s) * size * k


def svg(w: int, h: int, body: str, label: str, style: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{label}">\n<title>{label}</title>\n'
        + (f"<style>{style}</style>\n" if style else "")
        + body
        + "\n</svg>\n"
    )


def text(x, y, s, size, fill, weight=400, family=SANS, anchor="start", ls=0, extra=""):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}"{a}{l}{extra}>{s}</text>'
    )


def card(x, y, w, h, t, r=16, fill=None):
    return (
        f'<rect x="{x + 0.5}" y="{y + 0.5}" width="{w - 1}" height="{h - 1}" rx="{r}" '
        f'fill="{fill or t["card2"]}" stroke="{t["border"]}"/>'
    )


def pill(x, y, label, color, t, size=12, family=MONO, h=24):
    w = tw(label, size, 0.62 if family == MONO else 0.55) + 22
    return (
        f'<rect x="{x - w:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{color}" '
        f'fill-opacity="0.10" stroke="{color}" stroke-opacity="0.35"/>'
        + text(f"{x - w / 2:.1f}", y + h / 2 + size * 0.36, label, size, color, 600, family, "middle")
    )


REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}.mo{display:none}}"


# ------------------------------------------------------------------ header
def header(t) -> str:
    W, H = 1000, 320
    rng = random.Random(7)
    b = []
    b.append(f"""<defs>
  <clipPath id="hc"><rect width="{W}" height="{H}" rx="20"/></clipPath>
  <radialGradient id="g1" cx="0.95" cy="0.0" r="0.6"><stop offset="0" stop-color="{t['C']}" stop-opacity="{t['glow']}"/><stop offset="1" stop-color="{t['C']}" stop-opacity="0"/></radialGradient>
  <radialGradient id="g2" cx="0.0" cy="1.0" r="0.55"><stop offset="0" stop-color="{t['P']}" stop-opacity="{t['glow']}"/><stop offset="1" stop-color="{t['P']}" stop-opacity="0"/></radialGradient>
  <linearGradient id="role" x1="0" x2="1"><stop offset="0" stop-color="{t['C']}"/><stop offset="0.55" stop-color="{t['P']}"/><stop offset="1" stop-color="{t['T']}"/></linearGradient>
  <linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="{t['C']}" stop-opacity="0"/><stop offset="0.5" stop-color="{t['C']}" stop-opacity="0.14"/><stop offset="1" stop-color="{t['C']}" stop-opacity="0"/></linearGradient>
  <clipPath id="pc"><rect x="540" y="24" width="436" height="276" rx="14"/></clipPath>
</defs>""")
    b.append('<g clip-path="url(#hc)">')
    b.append(f'<rect width="{W}" height="{H}" fill="{t["card"]}"/>')
    b.append(f'<rect width="{W}" height="{H}" fill="url(#g1)"/><rect width="{W}" height="{H}" fill="url(#g2)"/>')

    # ---- text column
    b.append("<g>")
    b.append(text(48, 60, f"5′ cap  <tspan fill=\"{t['border']}\">───</tspan>  github.com/yjli2017", 13, t["faint"], 500, MONO))
    b.append(text(46, 136, "Yongjun Li", 62, t["text"], 700, ls=-1.6))
    b.append(text(48, 178, "Bioinformatics Scientist", 26, "url(#role)", 650, ls=-0.3))
    b.append(text(48, 214, "Long-read transcriptomics, RNA splicing", 17, t["muted"]))
    b.append(text(48, 238, "&amp; rare disease genomics.", 17, t["muted"]))
    x = 48
    for label, c in (("Oxford Nanopore", "A"), ("Isoform discovery", "C"), ("Precision medicine", "T")):
        w = tw(label, 13.5, 0.54) + 36
        b.append(f'<rect x="{x}" y="262" width="{w:.0f}" height="30" rx="15" fill="{t["card2"]}" stroke="{t["border"]}"/>')
        b.append(f'<circle cx="{x + 15}" cy="277" r="4" fill="{t[c]}"/>')
        b.append(text(x + 26, 281.5, label, 13.5, t["text"], 500))
        x += w + 10
    b.append("</g>")

    # ---- sashimi panel
    b.append(f'<rect x="540.5" y="24.5" width="435" height="275" rx="14" fill="{t["panel"]}" stroke="{t["border"]}"/>')
    b.append('<g clip-path="url(#pc)">')
    b.append(f'<rect class="scan" x="480" y="24" width="90" height="276" fill="url(#scan)"/>')
    b.append(text(558, 48, "COVERAGE", 11.5, t["faint"], 600, MONO, ls=1))
    b.append(text(958, 48, "chr · cassette exon", 11.5, t["faint"], 500, MONO, "end"))

    ex = [(566, 616), (680, 722), (790, 842), (900, 950)]
    level = [52, 34, 54, 46]
    base = 140
    tops = {}
    for xi in range(566, 950, 4):
        h, col, op = 2.0, t["faint"], 0.5
        for k, (a, z) in enumerate(ex):
            if a <= xi < z:
                edge = min(xi - a, z - xi)
                taper = min(1.0, 0.55 + edge / 16)
                h = level[k] * taper * (0.86 + 0.14 * rng.random())
                col, op = (t["G"] if k == 1 else t["C"]), t["cov"]
        tops[xi] = base - h
        b.append(f'<rect x="{xi}" y="{base - h:.1f}" width="3" height="{h:.1f}" fill="{col}" fill-opacity="{op}"/>')

    def top_at(x):
        return tops[min(tops, key=lambda k: abs(k - x))] - 4

    arcs = [  # (x1, x2, count, colour, above?)
        (614, 682, "142", t["C"], True),
        (720, 792, "128", t["C"], True),
        (840, 902, "156", t["C"], True),
        (614, 792, "37", t["T"], False),
    ]
    for i, (x1, x2, n, c, up) in enumerate(arcs):
        if up:
            y1, y2 = top_at(x1 - 2), top_at(x2 + 2)
            peak = min(y1, y2) - 38
            d = f"M{x1},{y1:.1f} C{x1},{peak:.1f} {x2},{peak:.1f} {x2},{y2:.1f}"
            ly = (y1 + y2) / 2 * 0.25 + peak * 0.75
        else:
            y1 = y2 = base + 2
            d = f"M{x1},{y1} C{x1},{base + 62} {x2},{base + 62} {x2},{y2}"
            ly = base + 46
        b.append(f'<path id="arc{i}" d="{d}" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"/>')
        b.append(
            f'<circle class="mo" r="3.2" fill="{c}"><animateMotion dur="{2.6 + i * 0.35:.2f}s" '
            f'begin="{i * 0.45:.2f}s" repeatCount="indefinite" path="{d}"/></circle>'
        )
        mx = (x1 + x2) / 2
        pw = tw(n, 11.5, 0.62) + 12
        b.append(f'<rect x="{mx - pw / 2:.1f}" y="{ly - 9:.1f}" width="{pw:.1f}" height="18" rx="9" fill="{t["panel"]}" stroke="{c}" stroke-opacity="0.6"/>')
        b.append(text(f"{mx:.1f}", f"{ly + 4:.1f}", n, 11.5, c, 600, MONO, "middle"))

    # gene model
    gy = 210
    b.append(f'<line x1="560" y1="{gy}" x2="956" y2="{gy}" stroke="{t["faint"]}" stroke-width="1.4"/>')
    for (a, z), (a2, _) in zip(ex, ex[1:]):
        for cx in range(z + 12, a2 - 6, 16):
            b.append(f'<path d="M{cx - 2},{gy - 3} L{cx + 1},{gy} L{cx - 2},{gy + 3}" fill="none" stroke="{t["faint"]}" stroke-width="1.2"/>')
    for k, (a, z) in enumerate(ex):
        b.append(f'<rect x="{a}" y="{gy - 8}" width="{z - a}" height="16" rx="3" fill="{t["G"] if k == 1 else t["exon"]}"/>')

    # long reads
    b.append(text(558, 242, "ISOFORMS · ONT", 11.5, t["faint"], 600, MONO, ls=1))
    reads = [
        ([ex[0], ex[1], ex[2], ex[3]], t["C"], 1.0),
        ([ex[0], ex[2], ex[3]], t["T"], 1.0),
        ([(592, 616), ex[1], ex[2], ex[3]], t["C"], 0.7),
        ([ex[0], ex[1], ex[2], (900, 924)], t["A"], 1.0),
    ]
    for r, (blocks, c, op) in enumerate(reads):
        y = 254 + r * 11
        b.append(f'<g class="read" style="animation-delay:{r * 0.5}s" opacity="{op}">')
        b.append(f'<line x1="{blocks[0][0]}" y1="{y + 3}" x2="{blocks[-1][1]}" y2="{y + 3}" stroke="{c}" stroke-opacity="0.55" stroke-width="1.2"/>')
        for a, z in blocks:
            b.append(f'<rect x="{a}" y="{y}" width="{z - a}" height="6" rx="2" fill="{c}"/>')
        b.append("</g>")
    b.append(text(958, 242, "Δ exon 2  ·  alt 3′", 11.5, t["faint"], 500, MONO, "end"))
    b.append("</g>")  # panel clip
    b.append("</g>")  # card clip
    b.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="{t["border"]}"/>')

    style = (
        ".scan{animation:scan 7s cubic-bezier(.45,0,.55,1) infinite}"
        "@keyframes scan{0%{transform:translateX(0)}100%{transform:translateX(520px)}}"
        ".read{animation:pulse 4s ease-in-out infinite}"
        "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.55}}"
        + REDUCED
    )
    return svg(W, H, "\n".join(b), "Yongjun Li — Bioinformatics Scientist. Long-read transcriptomics, RNA splicing and rare disease genomics.", style)


# --------------------------------------------------------- section header
def section(t, idx: int, title: str, accent: str) -> str:
    W, H = 1000, 64
    c = t[accent]
    b = []
    lbl = f"EXON {idx:02d}"
    pw = tw(lbl, 12.5, 0.62) + 24
    b.append(f'<rect x="1" y="17" width="{pw:.1f}" height="30" rx="7" fill="{c}"/>')
    b.append(text(f"{1 + pw / 2:.1f}", 36.5, lbl, 12.5, t["on_accent"], 700, MONO, "middle", 1))
    tx = pw + 18
    b.append(text(f"{tx:.1f}", 41, title, 25, t["text"], 700, ls=-0.5))
    lx = tx + tw(title, 25, 0.58) + 22
    end = W - 46
    b.append(f'<line x1="{lx:.0f}" y1="32" x2="{end}" y2="32" stroke="{t["border"]}" stroke-width="1.5"/>')
    for cx in range(int(lx) + 18, end - 10, 22):
        b.append(f'<path d="M{cx - 2},28.5 L{cx + 1.5},32 L{cx - 2},35.5" fill="none" stroke="{t["faint"]}" stroke-width="1.3" stroke-linecap="round"/>')
    b.append(f'<rect x="{end}" y="24" width="45" height="16" rx="4" fill="{c}" fill-opacity="0.28"/>')
    b.append(f'<rect class="flow" x="{lx:.0f}" y="30.5" width="60" height="3" rx="1.5" fill="{c}" fill-opacity="0.8"/>')
    span = end - lx - 60
    style = (
        f".flow{{animation:flow 5s ease-in-out infinite}}"
        f"@keyframes flow{{0%{{transform:translateX(0);opacity:0}}15%{{opacity:1}}85%{{opacity:1}}100%{{transform:translateX({span:.0f}px);opacity:0}}}}"
        + REDUCED
    )
    return svg(W, H, "\n".join(b), f"Exon {idx}: {title}", style)


# ------------------------------------------------------------------ about
def about(t) -> str:
    W, H = 1000, 260
    b = []
    b.append(f"""<defs><linearGradient id="hg" x1="0" x2="1"><stop offset="0" stop-color="{t['C']}"/><stop offset="0.6" stop-color="{t['P']}"/><stop offset="1" stop-color="{t['T']}"/></linearGradient></defs>""")
    b.append(card(0, 0, 624, H, t, 18))
    b.append(text(36, 46, "MISSION", 12.5, t["C"], 700, MONO, ls=1.6))
    b.append(text(35, 88, "Decoding full-length transcriptomes", 27, t["text"], 700, ls=-0.6))
    b.append(text(35, 122, "to illuminate rare genetic disease.", 27, "url(#hg)", 700, ls=-0.6))
    bt = lambda s: f'<tspan font-weight="600" fill="{t["text"]}">{s}</tspan>'
    lines = [
        f"I combine {bt('long-read sequencing')}, {bt('short-read RNA-seq')} and",
        f"{bt('single-cell')} transcriptomics to build isoform-resolved maps",
        "and uncover the splicing mechanisms behind neurodevelopmental",
        "and rare genetic disorders.",
    ]
    for i, s in enumerate(lines):
        b.append(text(36, 164 + i * 24, s, 15.5, t["muted"]))

    tiles = [
        ("DOCTORATE", "Penn", "Ph.D. · University of Pennsylvania", "C", "helix"),
        ("QUANTITATIVE", "Wharton", "M.S. · The Wharton School", "P", "bars"),
    ]
    for i, (lab, big, sub, c, icon) in enumerate(tiles):
        x, y = 640, i * 136
        b.append(card(x, y, 360, 124, t, 18))
        b.append(text(x + 24, y + 36, lab, 12, t[c], 700, MONO, ls=1.4))
        b.append(text(x + 23, y + 78, big, 30, t["text"], 700, ls=-0.8))
        b.append(text(x + 24, y + 104, sub, 14.5, t["muted"]))
        ox, oy = x + 300, y + 30
        b.append(f'<rect x="{ox}" y="{oy}" width="40" height="40" rx="11" fill="{t[c]}" fill-opacity="0.12"/>')
        if icon == "helix":
            pts1 = " ".join(f"{ox + 8 + k:.1f},{oy + 20 + 8 * math.sin(k / 24 * 2 * math.pi):.1f}" for k in range(25))
            pts2 = " ".join(f"{ox + 8 + k:.1f},{oy + 20 - 8 * math.sin(k / 24 * 2 * math.pi):.1f}" for k in range(25))
            b.append(f'<polyline points="{pts1}" fill="none" stroke="{t[c]}" stroke-width="2" stroke-linecap="round"/>')
            b.append(f'<polyline points="{pts2}" fill="none" stroke="{t[c]}" stroke-opacity="0.5" stroke-width="2" stroke-linecap="round"/>')
        else:
            for k, hh in enumerate((10, 18, 14, 24)):
                b.append(f'<rect x="{ox + 8 + k * 7}" y="{oy + 32 - hh}" width="4.5" height="{hh}" rx="1.5" fill="{t[c]}" fill-opacity="{0.45 + k * 0.18:.2f}"/>')
    return svg(W, H, "\n".join(b), "About: Decoding full-length transcriptomes to illuminate rare genetic disease. Ph.D., University of Pennsylvania; M.S., The Wharton School.")


# --------------------------------------------------------------- research
def icon(kind, ox, oy, c):
    s = f'stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    if kind == "splice":
        return (f'<line x1="{ox+9}" y1="{oy+30}" x2="{ox+37}" y2="{oy+30}" stroke="{c}" stroke-opacity="0.45" stroke-width="2"/>'
                f'<rect x="{ox+8}" y="{oy+25}" width="10" height="10" rx="2.5" fill="{c}"/>'
                f'<rect x="{ox+28}" y="{oy+25}" width="10" height="10" rx="2.5" fill="{c}"/>'
                f'<path class="dash" d="M{ox+18},{oy+25} Q{ox+23},{oy+8} {ox+28},{oy+25}" {s}/>')
    if kind == "nanopore":
        d = f"M{ox+7},{oy+23} " + " ".join(
            f"L{ox+7+k*4},{oy+23+v} L{ox+11+k*4},{oy+23+v}" for k, v in enumerate((0, -7, 4, -3, 8, -9, 2, 6)))
        return f'<path class="pulse" d="{d}" {s}/>'
    if kind == "target":
        return (f'<circle cx="{ox+23}" cy="{oy+23}" r="11" {s} stroke-opacity="0.5" stroke-dasharray="4 3"/>'
                f'<circle class="pulse" cx="{ox+23}" cy="{oy+23}" r="4" fill="{c}"/>'
                f'<path d="M{ox+23},{oy+6} v5 M{ox+23},{oy+35} v5 M{ox+6},{oy+23} h5 M{ox+35},{oy+23} h5" {s}/>')
    if kind == "layers":
        s_nofill = s.replace(' fill="none"', "")
        return "".join(
            f'<path d="M{ox+23},{oy+9+k*7} L{ox+37},{oy+16+k*7} L{ox+23},{oy+23+k*7} L{ox+9},{oy+16+k*7} Z" '
            f'{s_nofill} fill="{c}" fill-opacity="{0.08 + k * 0.12:.2f}"/>' for k in range(3))
    if kind == "network":
        n = [(10, 14), (10, 32), (23, 23), (36, 12), (36, 34)]
        e = [(0, 2), (1, 2), (2, 3), (2, 4), (0, 3), (1, 4)]
        return ("".join(f'<line x1="{ox+n[a][0]}" y1="{oy+n[a][1]}" x2="{ox+n[z][0]}" y2="{oy+n[z][1]}" stroke="{c}" stroke-opacity="0.45" stroke-width="1.6"/>' for a, z in e)
                + "".join(f'<circle cx="{ox+x}" cy="{oy+y}" r="{4 if i == 2 else 3}" fill="{c}"/>' for i, (x, y) in enumerate(n)))
    if kind == "moon":
        return (f'<path d="M{ox+30},{oy+31} A12,12 0 1 1 {ox+21},{oy+10} A9.5,9.5 0 0 0 {ox+30},{oy+31} Z" fill="{c}" fill-opacity="0.85"/>'
                f'<circle class="pulse" cx="{ox+34}" cy="{oy+13}" r="1.8" fill="{c}"/><circle class="pulse" cx="{ox+38}" cy="{oy+21}" r="1.3" fill="{c}" style="animation-delay:1s"/>')
    return ""


def research(t) -> str:
    W = 1000
    items = [
        ("RNA Splicing", "Isoforms", "splice", "C", ["Isoform-resolved transcriptomes and", "alternative splicing quantification"]),
        ("Long-read Sequencing", "Nanopore", "nanopore", "A", ["Oxford Nanopore full-length cDNA", "&amp; direct RNA for diagnostics"]),
        ("Rare Disease Genomics", "Diagnostics", "target", "T", ["Splice variant interpretation in", "neurodevelopmental disorders"]),
        ("Multi-omic Integration", "Multi-omic", "layers", "P", ["Joint models across long-read,", "short-read &amp; single-cell data"]),
        ("Machine Learning", "Modeling", "network", "G", ["Predictive statistical models for", "high-dimensional genomic data"]),
        ("Sleep &amp; Circadian Biology", "Neuroscience", "moon", "Q", ["RNA processing, glia &amp; circadian", "rhythms — my neuroscience roots"]),
    ]
    TW, TH, GAP = 322, 176, 17
    H = TH * 2 + 16
    b = []
    for i, (title, tag, ic, c, desc) in enumerate(items):
        x, y = (i % 3) * (TW + GAP), (i // 3) * (TH + 16)
        col = t[c]
        b.append(f'<g transform="translate({x},{y})">')
        b.append(card(0, 0, TW, TH, t, 16))
        b.append(f'<rect x="22" y="22" width="46" height="46" rx="12" fill="{col}" fill-opacity="0.12"/>')
        b.append(icon(ic, 22, 22, col))
        b.append(pill(TW - 22, 33, tag, col, t, 11.5))
        b.append(text(22, 108, title, 19, t["text"], 700, ls=-0.3))
        for k, s in enumerate(desc):
            b.append(text(22, 136 + k * 22, s, 15, t["muted"]))
        b.append("</g>")
    style = (
        ".dash{stroke-dasharray:4 3;animation:dash 2.4s linear infinite}@keyframes dash{to{stroke-dashoffset:-14}}"
        ".pulse{animation:pulse 3s ease-in-out infinite}@keyframes pulse{0%,100%{opacity:1}50%{opacity:.45}}"
        + REDUCED
    )
    return svg(W, H, "\n".join(b), "Research focus: RNA splicing, long-read sequencing, rare disease genomics, multi-omic integration, machine learning, sleep and circadian biology.", style)


# ------------------------------------------------------------------- tech
def tech(t) -> str:
    W, H = 1000, 318
    TW, GAP = 322, 17
    b = []

    def head(x, lab, title, c):
        b.append(text(x + 22, 36, lab, 12, t[c], 700, MONO, ls=1.4))
        b.append(text(x + 22, 62, title, 19, t["text"], 700, ls=-0.3))

    # column 1 – languages grid
    b.append(card(0, 0, TW, H, t, 16))
    head(0, "LANGUAGES", "Core toolkit", "C")
    langs = [("Python", "Core · ML", "C"), ("R", "Bioconductor", "Q"), ("Bash", "Automation", "A"),
             ("Linux", "Cluster CLI", "G"), ("Statistics", "Inference", "P"), ("Git", "Versioning", "T")]
    pw, ph = (TW - 44 - 10) / 2, 64
    for i, (n, m, c) in enumerate(langs):
        x, y = 22 + (i % 2) * (pw + 10), 84 + (i // 2) * (ph + 12)
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{pw:.1f}" height="{ph}" rx="12" fill="{t["card"]}" stroke="{t["border"]}"/>')
        b.append(f'<circle cx="{x + 17:.1f}" cy="{y + 23}" r="4" fill="{t[c]}"/>')
        b.append(text(f"{x + 29:.1f}", y + 28, n, 15, t["text"], 650))
        b.append(text(f"{x + 29:.1f}", y + 49, m, 12.5, t["muted"]))

    cols = [
        ("GENOMICS", "Methods &amp; modeling", "A", [
            ("Long-read RNA-seq", "ONT", "A"), ("Single-cell RNA-seq", "scRNA-seq", "Q"),
            ("Splicing analysis", "Junctions · PSI", "T"), ("Machine learning", "scikit-learn", "P")]),
        ("INFRASTRUCTURE", "Workflows &amp; compute", "G", [
            ("Snakemake", "Pipelines", "G"), ("HPC · SLURM", "Cluster compute", "C"),
            ("Jupyter", "Notebooks", "G"), ("RStudio", "Statistical modeling", "Q")]),
    ]
    for ci, (lab, title, c, rows) in enumerate(cols):
        x0 = (ci + 1) * (TW + GAP)
        b.append(f'<g transform="translate({x0},0)">')
        b.append(card(0, 0, TW, H, t, 16))
        head(0, lab, title, c)
        for r, (n, m, cc) in enumerate(rows):
            y = 84 + r * 54
            b.append(f'<rect x="22" y="{y}" width="{TW - 44}" height="44" rx="12" fill="{t["card"]}" stroke="{t["border"]}"/>')
            b.append(f'<circle cx="39" cy="{y + 22}" r="4" fill="{t[cc]}"/>')
            b.append(text(51, y + 27.5, n, 15, t["text"], 650))
            b.append(text(TW - 36, y + 27, m, 13, t["muted"], 400, anchor="end"))
        b.append("</g>")
    return svg(W, H, "\n".join(b), "Toolkit: Python, R, Bash, Linux, Statistics, Git; long-read and single-cell RNA-seq, splicing analysis, machine learning; Snakemake, HPC/SLURM, Jupyter, RStudio.")


# ----------------------------------------------------------------- footer
def footer(t) -> str:
    W, H = 1000, 176
    b = []
    b.append(f'<defs><clipPath id="fc"><rect width="{W}" height="{H}" rx="20"/></clipPath>'
             f'<radialGradient id="fg" cx="0.5" cy="1.1" r="0.7"><stop offset="0" stop-color="{t["A"]}" stop-opacity="{t["glow"]}"/>'
             f'<stop offset="1" stop-color="{t["A"]}" stop-opacity="0"/></radialGradient></defs>')
    b.append('<g clip-path="url(#fc)">')
    b.append(f'<rect width="{W}" height="{H}" fill="{t["card"]}"/><rect width="{W}" height="{H}" fill="url(#fg)"/>')
    b.append(text(500, 58, "Thanks for stopping by.", 25, t["text"], 700, anchor="middle", ls=-0.5))
    b.append(text(500, 88, f'yongjunli2017@gmail.com  <tspan fill="{t["faint"]}">·</tspan>  Opinions are my own  '
                           f'<tspan fill="{t["faint"]}">·</tspan>  Updated Dec 2026', 14.5, t["muted"], anchor="middle"))
    # 3' end of a transcript: last exon → 3' UTR → poly(A)
    y = 134
    b.append(text(70, y - 16, "LAST EXON", 11, t["faint"], 600, MONO, ls=1))
    b.append(text(250, y - 16, "STOP · 3′ UTR", 11, t["faint"], 600, MONO, ls=1))
    b.append(text(610, y - 16, "POLY(A)", 11, t["faint"], 600, MONO, ls=1))
    b.append(f'<rect x="70" y="{y - 8}" width="170" height="16" rx="3" fill="{t["C"]}"/>')
    b.append(f'<rect x="240" y="{y - 4}" width="360" height="8" rx="2" fill="{t["C"]}" fill-opacity="0.35"/>')
    for k in range(22):
        op = max(0.12, 1 - k / 22)
        b.append(f'<text class="a" style="animation-delay:{k * 0.08:.2f}s" x="{612 + k * 14.5}" y="{y + 5}" '
                 f'font-family="{MONO}" font-size="15" font-weight="700" fill="{t["A"]}" fill-opacity="{op:.2f}">A</text>')
    b.append(text(930, y + 5, "3′", 14, t["faint"], 600, MONO))
    b.append("</g>")
    b.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="{t["border"]}"/>')
    style = ".a{animation:bob 2.4s ease-in-out infinite}@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}" + REDUCED
    return svg(W, H, "\n".join(b), "Thanks for stopping by. yongjunli2017@gmail.com. Opinions are my own.", style)


# ------------------------------------------------------------------- main
def main() -> None:
    OUT.mkdir(exist_ok=True)
    sections = [("about", "About", "C"), ("research", "Research focus", "A"),
                ("toolkit", "Toolkit", "G"), ("publications", "Selected publications", "T")]
    for name, t in THEMES.items():
        files = {
            f"header-{name}.svg": header(t),
            f"about-{name}.svg": about(t),
            f"research-{name}.svg": research(t),
            f"tech-{name}.svg": tech(t),
            f"footer-{name}.svg": footer(t),
        }
        for i, (key, title, acc) in enumerate(sections, 1):
            files[f"section-{key}-{name}.svg"] = section(t, i, title, acc)
        for fn, content in files.items():
            (OUT / fn).write_text(content, encoding="utf-8")
            print("wrote", fn)


if __name__ == "__main__":
    main()
