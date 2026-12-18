#!/usr/bin/env python3
"""Generate the profile README SVG assets in light + dark variants.

Personal scientific-editorial style built on clean typography and generous
whitespace:
- Palette: Penn-inspired Slate Navy + Nanopore Teal + subtle Crimson accent,
  on crisp neutral surfaces with 1px hairline borders.
- Hero visual: a calm, publication-style splicing & isoform track (5'->3'
  axis, sharp rectangular exons, inclusion/skipping splice arcs, and two
  full-length long-read isoforms).
- Section headers: understated monospace index (01-04) + title + hairline.

Usage:  python3 scripts/build_assets.py      (writes into ./assets)
"""
from __future__ import annotations

from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "light": dict(
        surface="#F8FAFC",
        surface_alt="#FFFFFF",
        border="#E2E8F0",
        hair="#CBD5E1",
        text="#0F172A",
        muted="#475569",
        faint="#64748B",
        navy="#1B365D",       # Penn-inspired deep navy
        teal="#0F766E",       # Nanopore / genomics teal
        crimson="#9E1B32",    # Penn-inspired crimson
        indigo="#3730A3",     # Deep slate-indigo
        ochre="#B45309",      # Warm amber-ochre
        slate="#334155",      # Cool slate
        btn_bg="#1B365D",
        btn_fg="#FFFFFF",
    ),
    "dark": dict(
        surface="#131922",
        surface_alt="#0D1117",
        border="#243040",
        hair="#334155",
        text="#F1F5F9",
        muted="#94A3B8",
        faint="#64748B",
        navy="#7CB2FF",       # Luminous slate-blue for dark mode
        teal="#2DD4BF",       # Bright nanopore teal
        crimson="#F87171",    # Soft warm crimson
        indigo="#A5B4FC",     # Soft indigo
        ochre="#FBBF24",      # Warm amber
        slate="#CBD5E1",      # Light slate
        btn_bg="#2DD4BF",
        btn_fg="#0B1218",
    ),
}

REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


# ----------------------------------------------------------------- helpers
def svg(w: int, h: int, body: str, label: str, style: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{label}">\n<title>{label}</title>\n'
        + (f"<style>{style}</style>\n" if style else "")
        + body + "\n</svg>\n"
    )


def text(x, y, s, size, fill, weight=400, family=SANS, anchor="start", ls=0):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}"{a}{l}>{s}</text>'
    )


def card(x, y, w, h, t, r=14, fill=None):
    return (
        f'<rect x="{x + 0.5}" y="{y + 0.5}" width="{w - 1}" height="{h - 1}" rx="{r}" '
        f'fill="{fill or t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>'
    )


# -------------------------------------------------------------------- hero
def hero(t) -> str:
    W, H = 1000, 480
    b = []

    # Centered editorial typography
    b.append(text(500, 56, "BIOINFORMATICS SCIENTIST", 13.5, t["teal"], 600, MONO, "middle", 2.4))
    b.append(text(500, 140, "Yongjun Li", 80, t["text"], 700, SANS, "middle", -2.2))
    b.append(text(500, 188, "Long-read transcriptomics, RNA splicing &amp; rare disease genomics.", 21.5, t["muted"], 400, SANS, "middle", -0.2))

    # Calm publication-style splicing & isoform figure (inside a subtle framed panel)
    px, py, pw, ph = 110, 224, 780, 244
    b.append(card(px, py, pw, ph, t, r=16))

    # Subtle top coordinate ruler
    ry = py + 32
    b.append(text(px + 28, ry + 4, "5′", 12, t["faint"], 600, MONO))
    b.append(text(px + pw - 28, ry + 4, "3′", 12, t["faint"], 600, MONO, "end"))
    b.append(f'<line x1="{px + 54}" y1="{ry}" x2="{px + pw - 54}" y2="{ry}" stroke="{t["border"]}" stroke-width="1"/>')
    for tx in range(px + 90, px + pw - 70, 88):
        b.append(f'<line x1="{tx}" y1="{ry - 3.5}" x2="{tx}" y2="{ry + 3.5}" stroke="{t["hair"]}" stroke-width="1"/>')
    b.append(text(500, ry - 10, "ALTERNATIVE SPLICING · LONG-READ ISOFORMS", 10.5, t["faint"], 600, MONO, "middle", 1.4))

    # Gene model track: 3 crisp rectangular exons + intron arrows
    gy = py + 114
    exons = [(220, 344), (446, 554), (656, 780)]
    b.append(f'<line x1="192" y1="{gy}" x2="808" y2="{gy}" stroke="{t["hair"]}" stroke-width="1.6"/>')
    # Intron directionality chevrons
    for cx in (378, 396, 414, 586, 604, 622):
        b.append(f'<path d="M{cx - 3},{gy - 3.5} L{cx + 1.5},{gy} L{cx - 3},{gy + 3.5}" fill="none" stroke="{t["hair"]}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>')

    # Splice junction arcs: canonical inclusion above (teal), exon skipping below (crimson dashed)
    b.append(f'<path class="inc" d="M344,{gy - 10} C344,{gy - 58} 446,{gy - 58} 446,{gy - 10}" fill="none" stroke="{t["teal"]}" stroke-width="2" stroke-linecap="round"/>')
    b.append(f'<path class="inc" d="M554,{gy - 10} C554,{gy - 58} 656,{gy - 58} 656,{gy - 10}" fill="none" stroke="{t["teal"]}" stroke-width="2" stroke-linecap="round"/>')
    b.append(f'<path class="skip" d="M344,{gy + 10} C344,{gy + 58} 656,{gy + 58} 656,{gy + 10}" fill="none" stroke="{t["crimson"]}" stroke-width="1.9" stroke-linecap="round" stroke-dasharray="5 5"/>')

    # Crisp exons (sharp biological figure corners rx=3)
    for k, (a, z) in enumerate(exons):
        fill = t["crimson"] if k == 1 else t["navy"]
        cls = ' class="cas"' if k == 1 else ""
        b.append(f'<rect{cls} x="{a}" y="{gy - 9}" width="{z - a}" height="18" rx="3" fill="{fill}"/>')

    # Minimal splice annotations with clean breathing room from arcs
    b.append(text(395, gy - 54, "inclusion", 11, t["teal"], 500, MONO, "middle"))
    b.append(text(605, gy - 54, "inclusion", 11, t["teal"], 500, MONO, "middle"))
    b.append(text(500, gy + 61, "exon skipping (Δ exon 2)", 11, t["crimson"], 500, MONO, "middle"))

    # Two clean full-length long-read isoforms underneath
    y1, y2 = py + 198, py + 220
    b.append(text(px + 28, y1 + 4, "ISOFORM A", 10.5, t["teal"], 600, MONO, ls=0.8))
    b.append(f'<line x1="220" y1="{y1}" x2="780" y2="{y1}" stroke="{t["teal"]}" stroke-opacity="0.45" stroke-width="1.4"/>')
    for a, z in exons:
        b.append(f'<rect x="{a}" y="{y1 - 3.5}" width="{z - a}" height="7" rx="2" fill="{t["teal"]}"/>')

    b.append(text(px + 28, y2 + 4, "ISOFORM B", 10.5, t["crimson"], 600, MONO, ls=0.8))
    b.append(f'<line x1="220" y1="{y2}" x2="780" y2="{y2}" stroke="{t["crimson"]}" stroke-opacity="0.45" stroke-width="1.4"/>')
    for a, z in (exons[0], exons[2]):
        b.append(f'<rect x="{a}" y="{y2 - 3.5}" width="{z - a}" height="7" rx="2" fill="{t["crimson"]}"/>')

    style = (
        ".cas,.inc{animation:br 5.5s ease-in-out infinite}@keyframes br{0%,100%{opacity:1}50%{opacity:.58}}"
        ".skip{animation:sk 5.5s ease-in-out infinite}@keyframes sk{0%,100%{opacity:.52}50%{opacity:1}}"
        + REDUCED
    )
    return svg(W, H, "\n".join(b), "Yongjun Li — Bioinformatics Scientist. Long-read transcriptomics, RNA splicing and rare disease genomics.", style)


# ------------------------------------------------------- call-to-action
def cta_primary(t) -> str:
    W, H = 156, 42
    b = [
        f'<rect width="{W}" height="{H}" rx="10" fill="{t["btn_bg"]}"/>',
        text(W / 2, 26.5, "Email me", 15, t["btn_fg"], 600, SANS, "middle"),
    ]
    return svg(W, H, "\n".join(b), "Email Yongjun Li")


def cta_secondary(t, label: str, w: int) -> str:
    H = 42
    b = [
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{H - 1}" rx="10" fill="{t["surface"]}" stroke="{t["border"]}" stroke-width="1"/>',
        text(w / 2, 26.5, label, 15, t["text"], 500, SANS, "middle"),
    ]
    return svg(w, H, "\n".join(b), label)


# --------------------------------------------------------- section title
def section(t, idx: str, title: str, accent: str) -> str:
    W, H = 1000, 62
    c = t[accent]
    b = [
        text(0, 42, idx, 14, c, 700, MONO, ls=1.2),
        text(34, 44, title, 28, t["text"], 700, SANS, ls=-0.6),
    ]
    lx = 34 + len(title) * 16.2 + 22
    b.append(f'<line x1="{lx:.0f}" y1="35" x2="{W}" y2="35" stroke="{t["border"]}" stroke-width="1.2"/>')
    return svg(W, H, "\n".join(b), f"{idx} {title}")


# ------------------------------------------------------------------ about
def about(t) -> str:
    W, H = 1000, 264
    b = [card(0, 0, 624, H, t, r=16)]
    b.append(text(36, 44, "FOCUS", 12, t["teal"], 700, MONO, ls=1.6))
    b.append(text(36, 84, "Decoding full-length transcriptomes", 26, t["text"], 700, SANS, ls=-0.5))
    b.append(text(36, 118, "to illuminate rare genetic disease.", 26, t["teal"], 700, SANS, ls=-0.5))
    lines = [
        "I combine long-read sequencing, short-read RNA-seq, and",
        "single-cell transcriptomics to build isoform-resolved maps",
        "and uncover the splicing mechanisms behind",
        "neurodevelopmental and rare genetic disorders.",
    ]
    for i, s in enumerate(lines):
        b.append(text(36, 158 + i * 24, s, 16, t["muted"]))

    # Penn Navy & Penn Crimson education cards
    for i, (top, big, cap, col) in enumerate((
        ("DOCTORATE", "Penn Ph.D.", "University of Pennsylvania", "navy"),
        ("QUANTITATIVE", "Wharton M.S.", "The Wharton School", "crimson"),
    )):
        x, y = 642, i * 138
        b.append(card(x, y, 358, 126, t, r=16))
        # Subtle left accent bar
        b.append(f'<rect x="{x + 1}" y="{y + 24}" width="3.5" height="78" rx="1.75" fill="{t[col]}"/>')
        b.append(text(x + 28, y + 36, top, 11.5, t[col], 700, MONO, ls=1.4))
        b.append(text(x + 28, y + 76, big, 30, t["text"], 700, SANS, ls=-0.7))
        b.append(text(x + 28, y + 104, cap, 14.5, t["muted"]))
    return svg(W, H, "\n".join(b), "About: Decoding full-length transcriptomes to illuminate rare genetic disease. Penn Ph.D., Wharton M.S.")


# --------------------------------------------------------------- research
def icon(kind, ox, oy, c):
    s = f'stroke="{c}" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    if kind == "splice":
        return (f'<line x1="{ox}" y1="{oy + 24}" x2="{ox + 34}" y2="{oy + 24}" stroke="{c}" stroke-opacity="0.35" stroke-width="1.8"/>'
                f'<rect x="{ox}" y="{oy + 19}" width="10" height="10" rx="2.5" fill="{c}"/>'
                f'<rect x="{ox + 24}" y="{oy + 19}" width="10" height="10" rx="2.5" fill="{c}"/>'
                f'<path d="M{ox + 10},{oy + 19} Q{ox + 17},{oy + 4} {ox + 24},{oy + 19}" {s}/>')
    if kind == "nanopore":
        d = f"M{ox},{oy + 18} " + " ".join(
            f"L{ox + k * 4.2},{oy + 18 + v} L{ox + 4.2 + k * 4.2},{oy + 18 + v}" for k, v in enumerate((0, -8, 4, -4, 9, -10, 3, 6)))
        return f'<path d="{d}" {s}/>'
    if kind == "target":
        return (f'<circle cx="{ox + 17}" cy="{oy + 17}" r="12.5" {s}/>'
                f'<circle cx="{ox + 17}" cy="{oy + 17}" r="4.5" fill="{c}"/>')
    if kind == "layers":
        return "".join(
            f'<path d="M{ox + 17},{oy + 3 + k * 7.5} L{ox + 34},{oy + 10.5 + k * 7.5} L{ox + 17},{oy + 18 + k * 7.5} L{ox},{oy + 10.5 + k * 7.5} Z" '
            f'stroke="{c}" stroke-width="2" stroke-linejoin="round" fill="{c}" fill-opacity="{0.08 + k * 0.2:.2f}"/>'
            for k in range(3))
    if kind == "network":
        n = [(3, 6), (3, 28), (17, 17), (31, 4), (31, 30)]
        e = [(0, 2), (1, 2), (2, 3), (2, 4)]
        return ("".join(f'<line x1="{ox + n[a][0]}" y1="{oy + n[a][1]}" x2="{ox + n[z][0]}" y2="{oy + n[z][1]}" stroke="{c}" stroke-width="1.8"/>' for a, z in e)
                + "".join(f'<circle cx="{ox + x}" cy="{oy + y}" r="{4.4 if i == 2 else 3.2}" fill="{c}"/>' for i, (x, y) in enumerate(n)))
    if kind == "moon":
        return f'<path d="M{ox + 28},{oy + 25} A13.5,13.5 0 1 1 {ox + 16},{oy + 3} A10.5,10.5 0 0 0 {ox + 28},{oy + 25} Z" fill="{c}"/>'
    return ""


def research(t) -> str:
    W = 1000
    items = [
        ("RNA Splicing", "ISOFORMS", "splice", "teal", ["Isoform-resolved transcriptomes and", "alternative splicing quantification."]),
        ("Long-read Sequencing", "NANOPORE", "nanopore", "navy", ["Oxford Nanopore full-length cDNA", "and direct RNA for diagnostics."]),
        ("Rare Disease Genomics", "DIAGNOSTICS", "target", "crimson", ["Splice variant interpretation in", "neurodevelopmental disorders."]),
        ("Multi-omic Integration", "MULTI-OMIC", "layers", "indigo", ["Joint models across long-read,", "short-read, and single-cell data."]),
        ("Machine Learning", "MODELING", "network", "ochre", ["Predictive statistical models for", "high-dimensional genomic data."]),
        ("Sleep &amp; Circadian Biology", "NEUROSCIENCE", "moon", "slate", ["RNA processing, glia, and circadian", "rhythms — my neuroscience roots."]),
    ]
    TW, TH, GX, GY = 322, 196, 17, 16
    b = []
    for i, (title, tag, ic, c, desc) in enumerate(items):
        x, y = (i % 3) * (TW + GX), (i // 3) * (TH + GY)
        b.append(f'<g transform="translate({x},{y})">')
        b.append(card(0, 0, TW, TH, t, r=16))
        b.append(icon(ic, 28, 28, t[c]))
        b.append(text(TW - 28, 46, tag, 11, t["faint"], 600, MONO, "end", 1.0))
        b.append(text(28, 108, title, 19.5, t["text"], 700, SANS, ls=-0.3))
        for k, s in enumerate(desc):
            b.append(text(28, 138 + k * 23, s, 15, t["muted"]))
        b.append("</g>")
    H = TH * 2 + GY
    return svg(W, H, "\n".join(b), "Research focus: RNA splicing, long-read sequencing, rare disease genomics, multi-omic integration, machine learning, sleep and circadian biology.")


# ------------------------------------------------------------------- tech
def tech(t) -> str:
    W, H, TW, GX = 1000, 324, 322, 17
    cols = [
        ("LANGUAGES", "navy", [
            ("Python · R", "Analysis &amp; Bioconductor"),
            ("Statistics", "Modeling &amp; inference"),
            ("Bash · Linux", "Cluster automation"),
            ("Git", "Version control"),
        ]),
        ("GENOMICS", "teal", [
            ("Long-read RNA-seq", "Oxford Nanopore · isoforms"),
            ("Single-cell RNA-seq", "scRNA-seq"),
            ("Splicing analysis", "Junctions · PSI"),
            ("Machine learning", "scikit-learn"),
        ]),
        ("INFRASTRUCTURE", "crimson", [
            ("Snakemake", "Reproducible pipelines"),
            ("HPC · SLURM", "Cluster compute"),
            ("Jupyter", "Interactive notebooks"),
            ("RStudio", "Statistical modeling"),
        ]),
    ]
    b = []
    for ci, (lab, col, rows) in enumerate(cols):
        x = ci * (TW + GX)
        b.append(f'<g transform="translate({x},0)">')
        b.append(card(0, 0, TW, H, t, r=16))
        b.append(text(28, 42, lab, 12, t[col], 700, MONO, ls=1.5))
        for r, (n, m) in enumerate(rows):
            y = 64 + r * 63
            if r:
                b.append(f'<line x1="28" y1="{y}" x2="{TW - 28}" y2="{y}" stroke="{t["border"]}" stroke-width="1"/>')
            b.append(text(28, y + 27, n, 17, t["text"], 600, SANS, ls=-0.2))
            b.append(text(28, y + 48, m, 14, t["muted"]))
        b.append("</g>")
    return svg(W, H, "\n".join(b), "Toolkit: Python, R, statistics, Bash, Linux, Git; long-read and single-cell RNA-seq, splicing analysis, machine learning; Snakemake, HPC/SLURM, Jupyter, RStudio.")


# ------------------------------------------------------------------- main
def main() -> None:
    OUT.mkdir(exist_ok=True)
    sections = [
        ("about", "01", "About", "teal"),
        ("research", "02", "Research Focus", "navy"),
        ("toolkit", "03", "Toolkit", "crimson"),
        ("publications", "04", "Selected Publications", "teal"),
    ]
    files = {}
    for name, t in THEMES.items():
        files.update({
            f"header-{name}.svg": hero(t),
            f"cta-email-{name}.svg": cta_primary(t),
            f"cta-publications-{name}.svg": cta_secondary(t, "PubMed ↗", 136),
            f"cta-github-{name}.svg": cta_secondary(t, "GitHub", 112),
            f"about-{name}.svg": about(t),
            f"research-{name}.svg": research(t),
            f"tech-{name}.svg": tech(t),
        })
        for key, idx, title, acc in sections:
            files[f"section-{key}-{name}.svg"] = section(t, idx, title, acc)
    for fn, content in files.items():
        (OUT / fn).write_text(content, encoding="utf-8")
        print("wrote", fn)


if __name__ == "__main__":
    main()
