#!/usr/bin/env python3
"""Generate the profile README SVG assets in light + dark variants.

Design language borrows from apple.com: generous whitespace, large tightly
tracked headlines, two-tone "Headline. Supporting line." section titles,
borderless soft-grey tiles, one accent blue, and a single calm hero visual
(a minimal splicing diagram: three exons, two inclusion arcs, one skip arc).

Usage:  python3 scripts/build_assets.py      (writes into ./assets)
"""
from __future__ import annotations

import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

SANS = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"

THEMES = {
    "light": dict(
        tile="#F5F5F7", text="#1D1D1F", gray="#6E6E73", gray2="#86868B", hair="#D2D2D7",
        link="#0066CC", blue="#0071E3",
        green="#248A3D", red="#D70015", purple="#8944AB", orange="#C93400", teal="#0071A4",
        g1="#0071E3", g2="#8944AB", g3="#E3007A",
    ),
    "dark": dict(
        tile="#161B22", text="#F5F5F7", gray="#A1A1A6", gray2="#86868B", hair="#30363D",
        link="#2997FF", blue="#2997FF",
        green="#30D158", red="#FF453A", purple="#BF5AF2", orange="#FF9F0A", teal="#64D2FF",
        g1="#2997FF", g2="#BF5AF2", g3="#FF6482",
    ),
}

REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


# ----------------------------------------------------------------- helpers
def tw(s: str, size: float, k: float = 0.52) -> float:
    return len(s) * size * k


def svg(w: int, h: int, body: str, label: str, style: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{label}">\n<title>{label}</title>\n'
        + (f"<style>{style}</style>\n" if style else "")
        + body + "\n</svg>\n"
    )


def text(x, y, s, size, fill, weight=400, anchor="start", ls=0):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    return (f'<text x="{x}" y="{y}" font-family="{SANS}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}"{a}{l}>{s}</text>')


def tile(x, y, w, h, t, r=22):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{t["tile"]}"/>'


def grad(id_, t, a="g1", b="g2", c="g3", units=""):
    return (f'<linearGradient id="{id_}" x1="0" x2="1"{units}>'
            f'<stop offset="0" stop-color="{t[a]}"/><stop offset="0.5" stop-color="{t[b]}"/>'
            f'<stop offset="1" stop-color="{t[c]}"/></linearGradient>')


# -------------------------------------------------------------------- hero
def hero(t) -> str:
    W, H = 1000, 448
    b = [f"<defs>{grad('eb', t)}"
         f'<linearGradient id="arc" gradientUnits="userSpaceOnUse" x1="250" x2="750">'
         f'<stop offset="0" stop-color="{t["g1"]}"/><stop offset="1" stop-color="{t["g2"]}"/></linearGradient>'
         f'<linearGradient id="cas" x1="0" x2="1"><stop offset="0" stop-color="{t["g1"]}"/>'
         f'<stop offset="1" stop-color="{t["g2"]}"/></linearGradient></defs>']
    b.append(text(500, 62, "Bioinformatics Scientist", 21, "url(#eb)", 600, "middle", -0.2))
    b.append(text(500, 150, "Yongjun Li", 88, t["text"], 700, "middle", -2.6))
    b.append(text(500, 204, "Decoding full-length transcriptomes", 26, t["gray"], 500, "middle", -0.4))
    b.append(text(500, 238, "to illuminate rare genetic disease.", 26, t["gray"], 500, "middle", -0.4))

    # minimal splicing diagram: three exons, two inclusion arcs, one skip arc
    y = 348
    E = [(250, 360), (450, 550), (640, 750)]
    b.append(f'<line x1="232" y1="{y}" x2="768" y2="{y}" stroke="{t["hair"]}" stroke-width="2" stroke-linecap="round"/>')
    b.append(f'<path class="inc" d="M360,{y - 13} C360,{y - 74} 450,{y - 74} 450,{y - 13}" fill="none" stroke="url(#arc)" stroke-width="2.5" stroke-linecap="round"/>')
    b.append(f'<path class="inc" d="M550,{y - 13} C550,{y - 74} 640,{y - 74} 640,{y - 13}" fill="none" stroke="url(#arc)" stroke-width="2.5" stroke-linecap="round"/>')
    b.append(f'<path class="skip" d="M360,{y + 13} C360,{y + 78} 640,{y + 78} 640,{y + 13}" fill="none" stroke="{t["gray2"]}" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="6 6"/>')
    for k, (a, z) in enumerate(E):
        fill = "url(#cas)" if k == 1 else t["text"]
        cls = ' class="breathe"' if k == 1 else ""
        b.append(f'<rect{cls} x="{a}" y="{y - 12}" width="{z - a}" height="24" rx="12" fill="{fill}"/>')
    b.append(text(500, y + 84, "exon skipping", 14, t["gray2"], 500, "middle"))
    style = (
        ".breathe,.inc{animation:br 5s ease-in-out infinite}@keyframes br{0%,100%{opacity:1}50%{opacity:.55}}"
        ".skip{animation:sk 5s ease-in-out infinite}@keyframes sk{0%,100%{opacity:.45}50%{opacity:1}}"
        + REDUCED
    )
    return svg(W, H, "\n".join(b), "Yongjun Li — Bioinformatics Scientist. Decoding full-length transcriptomes to illuminate rare genetic disease.", style)


# ------------------------------------------------------- call-to-action
def cta_button() -> str:
    W, H = 188, 48
    b = [f'<rect width="{W}" height="{H}" rx="24" fill="#0071E3"/>',
         text(W / 2, 30, "Get in touch", 17, "#FFFFFF", 500, "middle", -0.2)]
    return svg(W, H, "\n".join(b), "Get in touch by email")


def cta_link(t) -> str:
    W, H = 220, 48
    b = [text(110, 30, "View publications ›", 17, t["link"], 500, "middle", -0.2)]
    return svg(W, H, "\n".join(b), "View publications on PubMed")


# --------------------------------------------------------- section title
def section(t, head: str, sub: str) -> str:
    W, H = 1000, 76
    s = (f'<text x="0" y="54" font-family="{SANS}" font-size="40" font-weight="700" letter-spacing="-1.2" '
         f'fill="{t["text"]}">{head} <tspan fill="{t["gray2"]}">{sub}</tspan></text>')
    return svg(W, H, s, f"{head} {sub}")


# ------------------------------------------------------------------ about
def about(t) -> str:
    W, H = 1000, 272
    b = [f"<defs>{grad('pg', t, 'g1', 'g1', 'g2')}{grad('wg', t, 'g2', 'g3', 'g3')}</defs>"]
    b.append(tile(0, 0, 624, H, t))
    b.append(text(40, 72, "Long reads. Full isoforms.", 30, t["text"], 700, ls=-0.8))
    b.append(text(40, 108, "Clearer answers for rare disease.", 30, t["gray2"], 700, ls=-0.8))
    lines = [
        "I combine long-read sequencing, short-read RNA-seq and",
        "single-cell transcriptomics to build isoform-resolved maps",
        "and uncover the splicing mechanisms behind",
        "neurodevelopmental and rare genetic disorders.",
    ]
    for i, s in enumerate(lines):
        b.append(text(40, 156 + i * 25, s, 17, t["gray"], 400, ls=-0.1))
    for i, (top, big, cap, g) in enumerate((
        ("Doctorate", "Penn", "University of Pennsylvania", "pg"),
        ("Master of Science", "Wharton", "The Wharton School", "wg"),
    )):
        x, y = 640, i * 140
        b.append(tile(x, y, 360, 132, t))
        b.append(text(x + 30, y + 38, top, 15, t["gray"], 600))
        b.append(text(x + 28, y + 86, big, 42, f"url(#{g})", 700, ls=-1.4))
        b.append(text(x + 30, y + 112, cap, 15, t["gray"]))
    return svg(W, H, "\n".join(b), "Long reads. Full isoforms. Clearer answers for rare disease. Ph.D., University of Pennsylvania; M.S., The Wharton School.")


# --------------------------------------------------------------- research
def icon(kind, ox, oy, c):
    s = f'stroke="{c}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    if kind == "splice":
        return (f'<line x1="{ox}" y1="{oy+28}" x2="{ox+36}" y2="{oy+28}" stroke="{c}" stroke-opacity="0.35" stroke-width="2"/>'
                f'<rect x="{ox}" y="{oy+22}" width="11" height="12" rx="4" fill="{c}"/>'
                f'<rect x="{ox+25}" y="{oy+22}" width="11" height="12" rx="4" fill="{c}"/>'
                f'<path d="M{ox+11},{oy+22} Q{ox+18},{oy+4} {ox+25},{oy+22}" {s}/>')
    if kind == "nanopore":
        d = f"M{ox},{oy+20} " + " ".join(
            f"L{ox+k*4.5},{oy+20+v} L{ox+4.5+k*4.5},{oy+20+v}" for k, v in enumerate((0, -9, 5, -4, 10, -11, 3, 7)))
        return f'<path d="{d}" {s}/>'
    if kind == "target":
        return (f'<circle cx="{ox+18}" cy="{oy+18}" r="14" {s}/>'
                f'<circle cx="{ox+18}" cy="{oy+18}" r="5" fill="{c}"/>')
    if kind == "layers":
        return "".join(
            f'<path d="M{ox+18},{oy+3+k*8} L{ox+36},{oy+11+k*8} L{ox+18},{oy+19+k*8} L{ox},{oy+11+k*8} Z" '
            f'stroke="{c}" stroke-width="2.2" stroke-linejoin="round" fill="{c}" fill-opacity="{0.1 + k * 0.25:.2f}"/>'
            for k in range(3))
    if kind == "network":
        n = [(3, 6), (3, 30), (18, 18), (33, 4), (33, 32)]
        e = [(0, 2), (1, 2), (2, 3), (2, 4)]
        return ("".join(f'<line x1="{ox+n[a][0]}" y1="{oy+n[a][1]}" x2="{ox+n[z][0]}" y2="{oy+n[z][1]}" stroke="{c}" stroke-width="2"/>' for a, z in e)
                + "".join(f'<circle cx="{ox+x}" cy="{oy+y}" r="{5 if i == 2 else 3.6}" fill="{c}"/>' for i, (x, y) in enumerate(n)))
    if kind == "moon":
        return f'<path d="M{ox+30},{oy+27} A15,15 0 1 1 {ox+17},{oy+2} A11.5,11.5 0 0 0 {ox+30},{oy+27} Z" fill="{c}"/>'
    return ""


def research(t) -> str:
    W = 1000
    items = [
        ("RNA Splicing", "splice", "blue", ["Isoform-resolved transcriptomes and", "alternative splicing quantification."]),
        ("Long-read Sequencing", "nanopore", "green", ["Oxford Nanopore full-length cDNA", "and direct RNA for diagnostics."]),
        ("Rare Disease Genomics", "target", "red", ["Splice variant interpretation in", "neurodevelopmental disorders."]),
        ("Multi-omic Integration", "layers", "purple", ["Joint models across long-read,", "short-read and single-cell data."]),
        ("Machine Learning", "network", "orange", ["Predictive statistical models for", "high-dimensional genomic data."]),
        ("Sleep &amp; Circadian Biology", "moon", "teal", ["RNA processing, glia and circadian", "rhythms. My neuroscience roots."]),
    ]
    TW, TH, GX, GY = 322, 204, 17, 16
    b = []
    for i, (title, ic, c, desc) in enumerate(items):
        x, y = (i % 3) * (TW + GX), (i // 3) * (TH + GY)
        b.append(f'<g transform="translate({x},{y})">')
        b.append(tile(0, 0, TW, TH, t))
        b.append(icon(ic, 30, 30, t[c]))
        b.append(text(30, 116, title, 21, t["text"], 700, ls=-0.4))
        for k, s in enumerate(desc):
            b.append(text(30, 146 + k * 23, s, 15.5, t["gray"]))
        b.append("</g>")
    H = TH * 2 + GY
    return svg(W, H, "\n".join(b), "Research: RNA splicing, long-read sequencing, rare disease genomics, multi-omic integration, machine learning, sleep and circadian biology.")


# ------------------------------------------------------------------- tech
def tech(t) -> str:
    W, H, TW, GX = 1000, 330, 322, 17
    cols = [
        ("Languages", [("Python · R", "Analysis &amp; Bioconductor"), ("Statistics", "Modeling &amp; inference"),
                       ("Bash · Linux", "Cluster automation"), ("Git", "Version control")]),
        ("Genomics", [("Long-read RNA-seq", "Oxford Nanopore · isoforms"), ("Single-cell RNA-seq", "scRNA-seq"),
                      ("Splicing analysis", "Junctions · PSI"), ("Machine learning", "scikit-learn")]),
        ("Infrastructure", [("Snakemake", "Reproducible pipelines"), ("HPC · SLURM", "Cluster compute"),
                            ("Jupyter", "Interactive notebooks"), ("RStudio", "Statistical modeling")]),
    ]
    b = []
    for ci, (lab, rows) in enumerate(cols):
        x = ci * (TW + GX)
        b.append(f'<g transform="translate({x},0)">')
        b.append(tile(0, 0, TW, H, t))
        b.append(text(30, 48, lab, 15, t["gray"], 600))
        for r, (n, m) in enumerate(rows):
            y = 70 + r * 64
            if r:
                b.append(f'<line x1="30" y1="{y}" x2="{TW - 30}" y2="{y}" stroke="{t["hair"]}" stroke-width="1"/>')
            b.append(text(30, y + 28, n, 18, t["text"], 600, ls=-0.3))
            b.append(text(30, y + 50, m, 14.5, t["gray"]))
        b.append("</g>")
    return svg(W, H, "\n".join(b), "Toolkit: Python, R, statistics, Bash, Linux, Git; long-read and single-cell RNA-seq, splicing analysis, machine learning; Snakemake, HPC/SLURM, Jupyter, RStudio.")


# ------------------------------------------------------------------- main
def main() -> None:
    OUT.mkdir(exist_ok=True)
    sections = [("about", "About.", "The short version."),
                ("research", "Research.", "Where RNA meets computation."),
                ("toolkit", "Toolkit.", "The tools behind the work."),
                ("publications", "Publications.", "Selected work.")]
    files = {"cta-email.svg": cta_button()}
    for name, t in THEMES.items():
        files.update({
            f"header-{name}.svg": hero(t),
            f"cta-publications-{name}.svg": cta_link(t),
            f"about-{name}.svg": about(t),
            f"research-{name}.svg": research(t),
            f"tech-{name}.svg": tech(t),
        })
        for key, head, sub in sections:
            files[f"section-{key}-{name}.svg"] = section(t, head, sub)
    for fn, content in files.items():
        (OUT / fn).write_text(content, encoding="utf-8")
        print("wrote", fn)


if __name__ == "__main__":
    main()
