"""Generate publication-style assets/architecture.svg with zero external dependencies."""
from pathlib import Path
from xml.sax.saxutils import escape

FONT_SANS = "'Helvetica Neue', Helvetica, Arial, 'DejaVu Sans', sans-serif"


def esc(text: str) -> str:
    return escape(text, {"'": "&apos;", '"': "&quot;"})


def centered_text_block(cx: float, top_y: float, title: str, lines: list[str],
                        title_color: str = "#0F172A", body_color: str = "#334155",
                        title_size: float = 12.5, body_size: float = 11.0,
                        title_gap: float = 18.0, line_step: float = 15.5) -> str:
    parts = [
        f'<text x="{cx:.1f}" y="{top_y:.1f}" text-anchor="middle" '
        f'font-family="{FONT_SANS}" font-size="{title_size}" font-weight="700" '
        f'fill="{title_color}">{esc(title)}</text>'
    ]
    for i, line in enumerate(lines):
        ly = top_y + title_gap + i * line_step
        parts.append(
            f'<text x="{cx:.1f}" y="{ly:.1f}" text-anchor="middle" '
            f'font-family="{FONT_SANS}" font-size="{body_size}" font-weight="400" '
            f'fill="{body_color}">{esc(line)}</text>'
        )
    return "\n".join(parts)


def masked_label(cx: float, cy: float, text: str, font_size: float = 10.5,
                 color: str = "#334155") -> str:
    # Borderless white mask behind text on orthogonal connectors (TikZ fill=white style)
    w = len(text) * font_size * 0.52 + 10.0
    h = font_size + 5.0
    return (
        f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" '
        f'width="{w:.1f}" height="{h:.1f}" fill="#FFFFFF"/>'
        f'<text x="{cx:.1f}" y="{cy + font_size * 0.34:.1f}" text-anchor="middle" '
        f'font-family="{FONT_SANS}" font-size="{font_size}" font-weight="400" '
        f'fill="{color}">{esc(text)}</text>'
    )


def build_svg() -> str:
    # Compact publication figure geometry: 980 x 464, pure flat white background
    W, H = 980, 464
    col_w = 276.0
    xs = [32.0, 352.0, 672.0]  # 44px gutters, 32px outer margins
    cxs = [x + col_w / 2.0 for x in xs]  # 170.0, 490.0, 810.0

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}" role="img" '
        f'aria-label="MCPair pre-transport verification architecture">',
        "<defs>",
        '  <marker id="stealth" viewBox="0 0 10 8" refX="9" refY="4" '
        'markerWidth="7" markerHeight="6" orient="auto">',
        '    <path d="M 0 0.5 L 10 4 L 0 7.5 L 2.2 4 Z" fill="#334155"/>',
        "  </marker>",
        "</defs>",
        # Flat pure white publication canvas (matches assets/iron-yield-ratios.svg)
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="#FFFFFF"/>',
    ]

    # ROW 1: Input and evidence sources (y = 22..104, h = 82)
    y1, h1 = 22.0, 82.0
    # Box 1: Untrusted LLM (dashed border signals untrusted external generator)
    out.append(
        f'<rect x="{xs[0]}" y="{y1}" width="{col_w}" height="{h1}" rx="3" '
        f'fill="#FFFFFF" stroke="#475569" stroke-width="1.15" stroke-dasharray="4.5,3"/>'
    )
    out.append(centered_text_block(
        cxs[0], y1 + 26,
        "Untrusted LLM",
        ["Authors native inputs &", "optional structured declarations"],
    ))

    # Box 2: Lightweight native runs
    out.append(
        f'<rect x="{xs[1]}" y="{y1}" width="{col_w}" height="{h1}" rx="3" '
        f'fill="#FFFFFF" stroke="#334155" stroke-width="1.15"/>'
    )
    out.append(centered_text_block(
        cxs[1], y1 + 26,
        "Lightweight native runs",
        ["Initialization & short probes", "(Geant4, FLUKA, PHITS)"],
    ))

    # Box 3: Fixed hosts & scoring (subtle flat gray distinguishes static code)
    out.append(
        f'<rect x="{xs[2]}" y="{y1}" width="{col_w}" height="{h1}" rx="3" '
        f'fill="#F8FAFC" stroke="#334155" stroke-width="1.15"/>'
    )
    out.append(centered_text_block(
        cxs[2], y1 + 26,
        "Fixed hosts & scoring",
        ["Crossing logic, binning &", "unit normalization"],
    ))

    # Horizontal arrow: Untrusted LLM -> Lightweight native runs
    ay1 = y1 + h1 / 2.0
    out.append(
        f'<line x1="{xs[0] + col_w:.1f}" y1="{ay1:.1f}" x2="{xs[1] - 2:.1f}" y2="{ay1:.1f}" '
        f'stroke="#334155" stroke-width="1.2" marker-end="url(#stealth)"/>'
    )
    mid_x12 = (xs[0] + col_w + xs[1]) / 2.0
    out.append(
        f'<text x="{mid_x12:.1f}" y="{ay1 - 8:.1f}" text-anchor="middle" '
        f'font-family="{FONT_SANS}" font-size="10.2" fill="#334155">Native</text>'
        f'<text x="{mid_x12:.1f}" y="{ay1 + 14:.1f}" text-anchor="middle" '
        f'font-family="{FONT_SANS}" font-size="10.2" fill="#334155">inputs</text>'
    )

    # Connectors: Row 1 -> Row 2 Kernel (three straight vertical arrows, zero crossings)
    y2, h2 = 160.0, 118.0
    labels_12 = [
        "Inputs & declarations",
        "Runtime readback & echoes",
        "Shared spec & scoring code",
    ]
    for cx, lbl in zip(cxs, labels_12):
        out.append(
            f'<line x1="{cx:.1f}" y1="{y1 + h1:.1f}" x2="{cx:.1f}" y2="{y2 - 2:.1f}" '
            f'stroke="#334155" stroke-width="1.2" marker-end="url(#stealth)"/>'
        )
        out.append(masked_label(cx, (y1 + h1 + y2) / 2.0 - 2.0, lbl, font_size=10.5))

    # ROW 2: Focal MCPair Deterministic Verification Kernel (single restrained blue accent)
    kx, kw = xs[0], (xs[2] + col_w) - xs[0]  # x=32, w=916
    out.append(
        f'<rect x="{kx}" y="{y2}" width="{kw}" height="{h2}" rx="3" '
        f'fill="#EFF6FF" stroke="#1D4ED8" stroke-width="1.5"/>'
    )
    out.append(
        f'<text x="{cxs[1]:.1f}" y="{y2 + 25:.1f}" text-anchor="middle" '
        f'font-family="{FONT_SANS}" font-size="13.2" font-weight="700" '
        f'fill="#1E3A8A">MCPair deterministic verification kernel</text>'
    )
    out.append(
        f'<text x="{cxs[1]:.1f}" y="{y2 + 43:.1f}" text-anchor="middle" '
        f'font-family="{FONT_SANS}" font-size="11" font-weight="400" '
        f'fill="#334155">Binds native inputs, receipts, and scoring code into one paired record separating four judgments</text>'
    )

    # Four equal inner sub-cells (a)-(d): 4 * 212 + 3 * 12 = 884, x = 48..932 (16px padding)
    sub_cells = [
        ("(a) Effective setting", "Executed values, evidence", "grades & native locators"),
        ("(b) Declaration accuracy", "Structured declarations", "vs. runtime readback"),
        ("(c) Task conformance", "Effective settings & tallies", "vs. shared specification"),
        ("(d) Cross-code relation", "Aligned, registered difference,", "conflict, or unprinted"),
    ]
    sy, sh, sw, sgap = y2 + 54.0, 52.0, 212.0, 12.0
    for i, (stitle, sl1, sl2) in enumerate(sub_cells):
        sx = kx + 16.0 + i * (sw + sgap)
        scx = sx + sw / 2.0
        out.append(
            f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{sw:.1f}" height="{sh:.1f}" rx="2" '
            f'fill="#FFFFFF" stroke="#93C5FD" stroke-width="1.0"/>'
            f'<text x="{scx:.1f}" y="{sy + 16.5:.1f}" text-anchor="middle" '
            f'font-family="{FONT_SANS}" font-size="11.2" font-weight="700" '
            f'fill="#0F172A">{esc(stitle)}</text>'
            f'<text x="{scx:.1f}" y="{sy + 31.0:.1f}" text-anchor="middle" '
            f'font-family="{FONT_SANS}" font-size="10.2" font-weight="400" '
            f'fill="#475569">{esc(sl1)}</text>'
            f'<text x="{scx:.1f}" y="{sy + 43.5:.1f}" text-anchor="middle" '
            f'font-family="{FONT_SANS}" font-size="10.2" font-weight="400" '
            f'fill="#475569">{esc(sl2)}</text>'
        )

    # ROW 3: Researcher review bar (y = 304..336, h = 32)
    y3, h3 = 304.0, 32.0
    out.append(
        f'<line x1="{cxs[1]:.1f}" y1="{y2 + h2:.1f}" x2="{cxs[1]:.1f}" y2="{y3 - 2:.1f}" '
        f'stroke="#334155" stroke-width="1.2" marker-end="url(#stealth)"/>'
    )
    out.append(
        f'<rect x="{kx}" y="{y3}" width="{kw}" height="{h3}" rx="3" '
        f'fill="#F8FAFC" stroke="#475569" stroke-width="1.05"/>'
        f'<text x="{cxs[1]:.1f}" y="{y3 + 20.5:.1f}" text-anchor="middle" '
        f'font-family="{FONT_SANS}" font-size="11.5" fill="#0F172A">'
        f'<tspan font-weight="700">Researcher review</tspan>'
        f'<tspan font-weight="400" fill="#334155"> — acts on per-corner evidence before production transport</tspan>'
        f'</text>'
    )

    # Clean orthogonal 1-to-3 fork from Review bar (y = 336) to Row 4 (y = 370)
    y4, h4 = 370.0, 74.0
    bus_y = 352.0
    out.append(
        f'<line x1="{cxs[1]:.1f}" y1="{y3 + h3:.1f}" x2="{cxs[1]:.1f}" y2="{y4 - 2:.1f}" '
        f'stroke="#334155" stroke-width="1.2" marker-end="url(#stealth)"/>'
    )
    out.append(
        f'<path d="M {cxs[1]:.1f} {bus_y:.1f} L {cxs[0]:.1f} {bus_y:.1f} L {cxs[0]:.1f} {y4 - 2:.1f}" '
        f'fill="none" stroke="#334155" stroke-width="1.2" marker-end="url(#stealth)"/>'
    )
    out.append(
        f'<path d="M {cxs[1]:.1f} {bus_y:.1f} L {cxs[2]:.1f} {bus_y:.1f} L {cxs[2]:.1f} {y4 - 2:.1f}" '
        f'fill="none" stroke="#334155" stroke-width="1.2" marker-end="url(#stealth)"/>'
    )

    # ROW 4: Three actionable outcomes (y = 370..444, h = 74)
    # Harmonized strictly with iron-yield-ratios.svg palette: Slate / Terracotta #9A3412 / Blue #1D4ED8
    outcomes = [
        (xs[0], cxs[0], "#475569", 1.15, "#0F172A",
         "Conforming input, wrong declaration",
         ["Update declarations only;", "native decks stay unchanged"]),
        (xs[1], cxs[1], "#9A3412", 1.25, "#7C2D12",
         "Scoring defect or open task item",
         ["Repair native inputs or close open", "requirements, then re-verify"]),
        (xs[2], cxs[2], "#1D4ED8", 1.25, "#1E3A8A",
         "Verified settings & shared observable",
         ["Select aligned reference &", "quantify physical differences"]),
    ]
    for ox, ocx, bcol, bw, tcol, otitle, olines in outcomes:
        out.append(
            f'<rect x="{ox}" y="{y4}" width="{col_w}" height="{h4}" rx="3" '
            f'fill="#FFFFFF" stroke="{bcol}" stroke-width="{bw}"/>'
        )
        out.append(centered_text_block(
            ocx, y4 + 24,
            otitle, olines,
            title_color=tcol, body_color="#334155",
            title_size=12.0, body_size=10.8,
            title_gap=17.5, line_step=15.0,
        ))

    out.append("</svg>\n")
    return "\n".join(out)


def main() -> None:
    repo = Path(__file__).resolve().parent.parent
    out_path = repo / "assets" / "architecture.svg"
    out_path.write_text(build_svg(), encoding="utf-8")
    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
