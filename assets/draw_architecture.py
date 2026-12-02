"""Generate assets/architecture.svg with zero external dependencies."""
from pathlib import Path
from xml.sax.saxutils import escape

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def esc(text: str) -> str:
    return escape(text, {"'": "&apos;", '"': "&quot;"})


def measure_pill_width(text: str, font_size: float, pad_x: float, mono: bool = False) -> float:
    if mono:
        factor = 0.60
    elif text == text.upper() and any(c.isalpha() for c in text):
        factor = 0.60
    else:
        factor = 0.51
    return max(44.0, len(text) * font_size * factor + 2 * pad_x)


def pill(x: float, y: float, text: str, fill: str, fg: str, stroke: str = "none",
         font_size: float = 10.5, pad_x: float = 9.0, height: float = 20.0,
         weight: int = 600, anchor: str = "left", mono: bool = False) -> tuple[str, float]:
    w = measure_pill_width(text, font_size, pad_x, mono=mono)
    if anchor == "center":
        rx_left = x - w / 2.0
        tx = x
    elif anchor == "right":
        rx_left = x - w
        tx = x - w / 2.0
    else:
        rx_left = x
        tx = x + w / 2.0
    ry = y - height / 2.0
    ff = FONT_MONO if mono else FONT_SANS
    stroke_attr = f' stroke="{stroke}" stroke-width="1"' if stroke != "none" else ""
    svg = (
        f'<g>'
        f'<rect x="{rx_left:.1f}" y="{ry:.1f}" width="{w:.1f}" height="{height:.1f}" '
        f'rx="{height/2:.1f}" fill="{fill}"{stroke_attr}/>'
        f'<text x="{tx:.1f}" y="{y + font_size*0.35:.1f}" text-anchor="middle" '
        f'font-family="{ff}" font-size="{font_size}" font-weight="{weight}" '
        f'fill="{fg}" letter-spacing="0.2">{esc(text)}</text>'
        f'</g>'
    )
    return svg, w


def top_bar_card(cid: str, x: float, y: float, w: float, h: float,
                 accent: str, border: str, fill: str,
                 tag: str, tag_fill: str, tag_fg: str,
                 icon_svg: str, title: str, lines: list[str],
                 title_y_off: float = 59.0, line1_y_off: float = 82.0,
                 line_step: float = 19.0, sub_muted: bool = False) -> str:
    clip_id = f"clip-{cid}"
    parts = [
        f'<defs><clipPath id="{clip_id}">'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>'
        f'</clipPath></defs>',
        f'<g filter="url(#card-shadow)">',
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" '
        f'stroke="{border}" stroke-width="1.2"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="4" fill="{accent}" '
        f'clip-path="url(#{clip_id})"/>',
        f'</g>',
        f'<g transform="translate({x + 18}, {y + 18})">{icon_svg}</g>',
        pill(x + w - 16, y + 26, tag, tag_fill, tag_fg, font_size=9.5,
             pad_x=8.5, height=19.0, weight=700, anchor="right")[0],
        f'<text x="{x + 18}" y="{y + title_y_off}" font-family="{FONT_SANS}" '
        f'font-size="14" font-weight="700" fill="#0F172A">{esc(title)}</text>',
    ]
    for i, line in enumerate(lines):
        ly = y + line1_y_off + i * line_step
        color = "#64748B" if (sub_muted and i == len(lines) - 1) else "#475569"
        size = "10.8" if (sub_muted and i == len(lines) - 1) else "11.2"
        parts.append(
            f'<text x="{x + 18}" y="{ly:.1f}" font-family="{FONT_SANS}" '
            f'font-size="{size}" font-weight="400" fill="{color}">{esc(line)}</text>'
        )
    return "\n".join(parts)


def build_svg() -> str:
    W, H = 1120, 648
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}" role="img" '
        f'aria-label="MCPair Pre-Transport Verification Architecture">',
        "<defs>",
        # Subtle elevation shadows
        '  <filter id="card-shadow" x="-6%" y="-10%" width="112%" height="126%">',
        '    <feDropShadow dx="0" dy="2" stdDeviation="3.5" flood-color="#0F172A" flood-opacity="0.06"/>',
        "  </filter>",
        '  <filter id="hero-shadow" x="-4%" y="-10%" width="108%" height="126%">',
        '    <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#1D4ED8" flood-opacity="0.10"/>',
        "  </filter>",
        # Soft hero gradient
        '  <linearGradient id="kernel-bg" x1="0%" y1="0%" x2="100%" y2="100%">',
        '    <stop offset="0%" stop-color="#EFF6FF"/>',
        '    <stop offset="55%" stop-color="#F5F9FF"/>',
        '    <stop offset="100%" stop-color="#F8FAFC"/>',
        "  </linearGradient>",
        # Sleek arrow marker
        '  <marker id="arrow-slate" viewBox="0 0 10 10" refX="8.5" refY="5" '
        'markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">',
        '    <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="#64748B"/>',
        "  </marker>",
        '  <marker id="arrow-blue" viewBox="0 0 10 10" refX="8.5" refY="5" '
        'markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">',
        '    <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="#2563EB"/>',
        "  </marker>",
        "</defs>",
        # Outer white card (safe on both GitHub Light and Dark themes)
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" '
        f'fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.5"/>',
        # Header band
        f'<text x="36" y="38" font-family="{FONT_SANS}" font-size="16.5" '
        f'font-weight="700" fill="#0F172A" letter-spacing="-0.2">'
        f'MCPair Pre-Transport Verification Architecture</text>',
        f'<text x="36" y="58" font-family="{FONT_SANS}" font-size="12" '
        f'font-weight="400" fill="#64748B">'
        f'Separating untrusted LLM generation from runtime readback, contract checks, and production transport</text>',
        # Version badges top-right (dynamically spaced with exact 8px gaps)
        "",
    ]
    rx_cursor = 1084.0
    for badge in ["PHITS 3.370", "FLUKA 4-5.2", "Geant4 11.4.3"]:
        b_svg, b_w = pill(rx_cursor, 42, badge, "#F8FAFC", "#334155", "#CBD5E1",
                          font_size=10.5, pad_x=10, height=22, weight=600, anchor="right")
        out.append(b_svg)
        rx_cursor -= b_w + 8.0
    out.append(
        f'<line x1="36" y1="74" x2="{W - 36}" y2="74" stroke="#F1F5F9" stroke-width="1.5"/>'
    )

    # Minimal crisp vector icons (18x18)
    icon_llm = (
        '<rect x="1" y="2" width="16" height="12" rx="3" fill="none" stroke="#7C3AED" stroke-width="1.7"/>'
        '<circle cx="6.5" cy="8" r="1.2" fill="#7C3AED"/>'
        '<circle cx="11.5" cy="8" r="1.2" fill="#7C3AED"/>'
        '<path d="M 6 17 L 12 17" stroke="#7C3AED" stroke-width="1.7" stroke-linecap="round"/>'
    )
    icon_run = (
        '<rect x="1" y="2" width="16" height="14" rx="2.5" fill="none" stroke="#0284C7" stroke-width="1.7"/>'
        '<path d="M 5 7 L 8 9.5 L 5 12" fill="none" stroke="#0284C7" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
        '<line x1="10" y1="12" x2="13.5" y2="12" stroke="#0284C7" stroke-width="1.7" stroke-linecap="round"/>'
    )
    icon_host = (
        '<path d="M 9 1.5 L 16 5 L 16 12.5 L 9 16 L 2 12.5 L 2 5 Z" fill="none" stroke="#475569" stroke-width="1.6" stroke-linejoin="round"/>'
        '<path d="M 2 5 L 9 8.5 L 16 5 M 9 8.5 L 9 16" fill="none" stroke="#475569" stroke-width="1.5" stroke-linejoin="round"/>'
    )
    icon_shield = (
        '<path d="M 10 1.5 L 17.5 4.5 L 17.5 10 C 17.5 14.5 14.2 17.5 10 19 C 5.8 17.5 2.5 14.5 2.5 10 L 2.5 4.5 Z" '
        'fill="#DBEAFE" stroke="#1D4ED8" stroke-width="1.8" stroke-linejoin="round"/>'
        '<path d="M 6.8 10.2 L 9.1 12.5 L 13.5 7.8" fill="none" stroke="#1D4ED8" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    icon_decl = (
        '<rect x="2.5" y="1.5" width="13" height="15" rx="2" fill="none" stroke="#D97706" stroke-width="1.7"/>'
        '<line x1="5.5" y1="6" x2="12.5" y2="6" stroke="#D97706" stroke-width="1.6" stroke-linecap="round"/>'
        '<line x1="5.5" y1="9.5" x2="12.5" y2="9.5" stroke="#D97706" stroke-width="1.6" stroke-linecap="round"/>'
        '<line x1="5.5" y1="13" x2="9.5" y2="13" stroke="#D97706" stroke-width="1.6" stroke-linecap="round"/>'
    )
    icon_fix = (
        '<path d="M 9 2 L 16.5 15 L 1.5 15 Z" fill="none" stroke="#DC2626" stroke-width="1.7" stroke-linejoin="round"/>'
        '<line x1="9" y1="7" x2="9" y2="10.5" stroke="#DC2626" stroke-width="1.8" stroke-linecap="round"/>'
        '<circle cx="9" cy="12.9" r="0.95" fill="#DC2626"/>'
    )
    icon_pass = (
        '<circle cx="9" cy="9" r="7.5" fill="none" stroke="#059669" stroke-width="1.7"/>'
        '<path d="M 5.8 9.2 L 8.1 11.5 L 12.6 6.8" fill="none" stroke="#059669" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # TIER 1: 3 columns (x = 36, 408, 780; w = 304; centers = 188, 560, 932; gutter = 68)
    y1, h1, w1 = 92, 126, 304
    out.append(top_bar_card(
        "llm", 36, y1, w1, h1,
        accent="#7C3AED", border="#DDD6FE", fill="#FFFFFF",
        tag="UNTRUSTED", tag_fill="#F3E8FF", tag_fg="#6D28D9",
        icon_svg=icon_llm,
        title="Language Model",
        lines=[
            "• Native decks (geometry, beam, physics, tallies)",
            "• Optional structured setting declarations",
        ],
    ))
    out.append(top_bar_card(
        "run", 408, y1, w1, h1,
        accent="#0284C7", border="#BAE6FD", fill="#FFFFFF",
        tag="NATIVE RECEIPTS", tag_fill="#E0F2FE", tag_fg="#0369A1",
        icon_svg=icon_run,
        title="Init Runs & Short Probes",
        lines=[
            "• Zero-event / 1-primary init (thin target)",
            "• Short interface probes (Kyoto thick target)",
        ],
    ))
    out.append(top_bar_card(
        "host", 780, y1, w1, h1,
        accent="#475569", border="#CBD5E1", fill="#F8FAFC",
        tag="HASH-BOUND", tag_fill="#E2E8F0", tag_fg="#334155",
        icon_svg=icon_host,
        title="Fixed Hosts & Scoring",
        lines=[
            "• Surface crossing logic & energy-angle bins",
            "• Unit conversion & normalization rules",
        ],
    ))

    # Horizontal arrow from LLM -> Init Runs (x = 340 -> 408, y = 155)
    ay = y1 + h1 / 2
    out.append(
        f'<line x1="341" y1="{ay:.1f}" x2="405" y2="{ay:.1f}" '
        f'stroke="#64748B" stroke-width="1.6" marker-end="url(#arrow-slate)"/>'
    )
    out.append(
        f'<text x="374" y="{ay - 10:.1f}" text-anchor="middle" font-family="{FONT_SANS}" '
        f'font-size="10.5" font-weight="600" fill="#475569">Native</text>'
        f'<text x="374" y="{ay + 18:.1f}" text-anchor="middle" font-family="{FONT_SANS}" '
        f'font-size="10.5" font-weight="600" fill="#475569">inputs</text>'
    )

    # TIER 1 -> TIER 2 straight vertical arrows (ZERO crossings!)
    y2 = 282
    connectors = [
        (188, "Inputs & declarations"),
        (560, "Runtime readback & echoes"),
        (932, "Shared spec & scoring code"),
    ]
    for cx, label in connectors:
        out.append(
            f'<line x1="{cx}" y1="{y1 + h1}" x2="{cx}" y2="{y2 - 3}" '
            f'stroke="#64748B" stroke-width="1.6" marker-end="url(#arrow-slate)"/>'
        )
        out.append(
            pill(cx, (y1 + h1 + y2) / 2 - 2, label, "#FFFFFF", "#334155", "#CBD5E1",
                 font_size=10.5, pad_x=11, height=21, weight=600, anchor="center")[0]
        )

    # TIER 2: Hero Kernel Card (x = 36, w = 1048, y = 282, h = 148)
    h2 = 148
    out.append(
        f'<g filter="url(#hero-shadow)">'
        f'<rect x="36" y="{y2}" width="1048" height="{h2}" rx="12" '
        f'fill="url(#kernel-bg)" stroke="#2563EB" stroke-width="1.8"/>'
        f'</g>'
    )
    out.append(f'<g transform="translate(54, {y2 + 16})">{icon_shield}</g>')
    out.append(
        f'<text x="82" y="{y2 + 31}" font-family="{FONT_SANS}" font-size="15" '
        f'font-weight="700" fill="#1E3A8A">'
        f'MCPair Deterministic Verification Kernel</text>'
    )
    out.append(
        pill(1066, y2 + 26, "PRE-TRANSPORT · AUDITABLE PAIRED RECORD",
             "#DBEAFE", "#1D4ED8", "#93C5FD", font_size=9.5, pad_x=11,
             height=21, weight=700, anchor="right")[0]
    )

    # 4 equal inner judgment cards inside Kernel (x = 54, w = 241, gap = 16 -> 54+4*241+3*16 = 1066)
    judgments = [
        ("1", "Effective setting", "Executed values, evidence", "grades & native locators"),
        ("2", "Declaration accuracy", "Author declarations checked", "against runtime readback"),
        ("3", "Task conformance", "Effective settings & tallies", "against shared specification"),
        ("4", "Cross-code relation", "Aligned, registered diff,", "conflict, or unprinted item"),
    ]
    jy, jh, jw, jgap = y2 + 52, 78, 241, 16
    for idx, (num, jtitle, jl1, jl2) in enumerate(judgments):
        jx = 54 + idx * (jw + jgap)
        out.append(
            f'<rect x="{jx}" y="{jy}" width="{jw}" height="{jh}" rx="8" '
            f'fill="#FFFFFF" stroke="#BFDBFE" stroke-width="1.2"/>'
            f'<circle cx="{jx + 20}" cy="{jy + 22}" r="9.5" fill="#DBEAFE"/>'
            f'<text x="{jx + 20}" y="{jy + 25.8}" text-anchor="middle" '
            f'font-family="{FONT_SANS}" font-size="10.5" font-weight="700" '
            f'fill="#1D4ED8">{num}</text>'
            f'<text x="{jx + 37}" y="{jy + 26}" font-family="{FONT_SANS}" '
            f'font-size="12.2" font-weight="700" fill="#0F172A">{esc(jtitle)}</text>'
            f'<text x="{jx + 14}" y="{jy + 47}" font-family="{FONT_SANS}" '
            f'font-size="11" font-weight="400" fill="#475569">{esc(jl1)}</text>'
            f'<text x="{jx + 14}" y="{jy + 63}" font-family="{FONT_SANS}" '
            f'font-size="11" font-weight="400" fill="#475569">{esc(jl2)}</text>'
        )

    # TIER 2 -> TIER 3 Human Review Gate + clean symmetrical 1-to-3 orthogonal fork
    y3 = 508
    bus_y = 486
    # Stem from Kernel bottom (560, 430) straight down to center outcome (560, 505)
    out.append(
        f'<line x1="560" y1="{y2 + h2}" x2="560" y2="{y3 - 3}" '
        f'stroke="#2563EB" stroke-width="1.7" marker-end="url(#arrow-blue)"/>'
    )
    # Left & Right clean rounded orthogonal branches from (560, bus_y) -> (188, y3-3) and (932, y3-3)
    r = 10
    out.append(
        f'<path d="M 560 {bus_y} L {188 + r} {bus_y} Q 188 {bus_y} 188 {bus_y + r} L 188 {y3 - 3}" '
        f'fill="none" stroke="#2563EB" stroke-width="1.7" marker-end="url(#arrow-blue)"/>'
    )
    out.append(
        f'<path d="M 560 {bus_y} L {932 - r} {bus_y} Q 932 {bus_y} 932 {bus_y + r} L 932 {y3 - 3}" '
        f'fill="none" stroke="#2563EB" stroke-width="1.7" marker-end="url(#arrow-blue)"/>'
    )
    # Centered crisp dark-slate researcher review gate pill (y = 456)
    out.append(
        pill(560, 456, "Researcher review · act on per-corner record before production",
             "#0F172A", "#FFFFFF", "none", font_size=10.8, pad_x=16,
             height=25, weight=600, anchor="center")[0]
    )

    # TIER 3: 3 Actionable Outcome Cards (aligned pixel-for-pixel with Tier 1)
    h3 = 114
    out.append(top_bar_card(
        "decl", 36, y3, w1, h3,
        accent="#D97706", border="#FDE68A", fill="#FFFDF5",
        tag="RETAIN DECKS", tag_fill="#FEF3C7", tag_fg="#B45309",
        icon_svg=icon_decl,
        title="Declaration Error Only",
        lines=[
            "Update declarations; inputs stay byte-identical",
            "Thin Fe/Pb r1 → r2 (P23, P26, P28)",
        ],
        title_y_off=58.0, line1_y_off=80.0, line_step=18.5, sub_muted=True,
    ))
    out.append(top_bar_card(
        "fix", 408, y3, w1, h3,
        accent="#DC2626", border="#FECACA", fill="#FFFBFB",
        tag="REPAIR & RE-VERIFY", tag_fill="#FEE2E2", tag_fg="#B91C1C",
        icon_svg=icon_fix,
        title="Scoring Defect or Task Gap",
        lines=[
            "Repair native cards or close open task items",
            "20.534 mb tally bug; PHITS variance & echo",
        ],
        title_y_off=58.0, line1_y_off=80.0, line_step=18.5, sub_muted=True,
    ))
    out.append(top_bar_card(
        "pass", 780, y3, w1, h3,
        accent="#059669", border="#A7F3D0", fill="#F6FEF9",
        tag="READY FOR TRANSPORT", tag_fill="#D1FAE5", tag_fg="#047857",
        icon_svg=icon_pass,
        title="Verified Settings & Observable",
        lines=[
            "Select aligned reference & quantify shifts",
            "Thin iron: 1.022 default → 1.315 aligned",
        ],
        title_y_off=58.0, line1_y_off=80.0, line_step=18.5, sub_muted=True,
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
