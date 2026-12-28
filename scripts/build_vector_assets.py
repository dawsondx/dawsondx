#!/usr/bin/env python3
"""Generate pure-vector animated SVG assets (header, dividers, footer) for dawsondx GitHub profile."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

FONT_SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif'
FONT_MONO = 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", monospace'
FONT_SERIF = 'Georgia, "Times New Roman", "Songti SC", serif'


def grid_paths(width: int, height: int, step: int = 26) -> str:
    parts = []
    for x in range(0, width + 1, step):
        parts.append(f"M{x} 0V{height}")
    for y in range(0, height + 1, step):
        parts.append(f"M0 {y}H{width}")
    return "".join(parts)


def build_header() -> str:
    w, h = 1300, 210
    grid = grid_paths(w, h, 26)
    chapters = [
        ("01", "SKILLS-RADAR", "#4C8DFF", 552),
        ("02", "SKILL-CHECKUP", "#0F9D7A", 726),
        ("03", "DOC2EXAM", "#E86A4A", 900),
        ("04", "DSH-PLUGINS", "#4D6BFE", 1074),
    ]
    chapter_svg = []
    for num, label, color, x in chapters:
        chapter_svg.append(
            f'<rect x="{x}" y="156" width="10" height="10" rx="2.2" fill="{color}"/>'
            f'<text x="{x + 18}" y="165" font-family=\'{FONT_MONO}\' font-size="12.5" font-weight="600" '
            f'letter-spacing="0.6" fill="#C9D1D9">{num} {label}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="hdr-t hdr-d">
  <title id="hdr-t">Dawson · 把复杂，做成清晰的答案。Make it clear. Make it work.</title>
  <desc id="hdr-d">Dawson GitHub profile header featuring blueprint grid, signature tagline, and four flagship AI engineering project chapters.</desc>
  <style>
    @keyframes hl {{
      0%, 8% {{ transform: scaleX(0); }}
      24%, 86% {{ transform: scaleX(1); }}
      100% {{ transform: scaleX(0); }}
    }}
    .hl {{
      transform-box: fill-box;
      transform-origin: left center;
      animation: hl 7.2s cubic-bezier(.6, 0, .2, 1) infinite;
    }}
    @keyframes cur {{
      0%, 49.9% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    .cur {{ animation: cur 1.05s steps(1) infinite; }}
    @keyframes spin {{
      0% {{ transform: rotate(0deg); }}
      100% {{ transform: rotate(360deg); }}
    }}
    .star {{
      transform-box: fill-box;
      transform-origin: center;
      animation: spin 16s linear infinite;
    }}
    @keyframes ux {{
      0.00%, 24.99% {{ transform: translateX(552px); fill: #4C8DFF; }}
      25.00%, 49.99% {{ transform: translateX(726px); fill: #0F9D7A; }}
      50.00%, 74.99% {{ transform: translateX(900px); fill: #E86A4A; }}
      75.00%, 99.99% {{ transform: translateX(1074px); fill: #4D6BFE; }}
    }}
    .ux {{ animation: ux 8.8s steps(1) infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; }}
      .hl {{ transform: scaleX(1); }}
      .ux {{ transform: translateX(552px); fill: #4C8DFF; }}
    }}
  </style>
  <defs>
    <clipPath id="hc"><rect width="{w}" height="{h}" rx="20"/></clipPath>
    <radialGradient id="glow" cx="0.18" cy="0.35" r="0.55">
      <stop offset="0" stop-color="#3B6EF6" stop-opacity="0.14"/>
      <stop offset="1" stop-color="#0E1117" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#hc)">
    <rect width="{w}" height="{h}" fill="#0E1117"/>
    <rect width="{w}" height="{h}" fill="url(#glow)"/>
    <path d="{grid}" stroke="rgba(255,255,255,0.036)" stroke-width="1"/>

    <!-- Left Identity Block -->
    <g transform="translate(88, 0)">
      <!-- Dawson 8-point Star Motif -->
      <g transform="translate(0, 74)">
        <g class="star" stroke="#F0B429" stroke-width="2.2" stroke-linecap="round">
          <line x1="0" y1="-11" x2="0" y2="11"/>
          <line x1="-11" y1="0" x2="11" y2="0"/>
          <line x1="-7.8" y1="-7.8" x2="7.8" y2="7.8"/>
          <line x1="7.8" y1="-7.8" x2="-7.8" y2="7.8"/>
        </g>
      </g>
      <text x="26" y="92" font-family='{FONT_SANS}' font-size="52" font-weight="800" letter-spacing="-0.8" fill="#F4F5F7">Dawson</text>
      <text x="2" y="130" font-family='{FONT_MONO}' font-size="14.5" fill="#C9D1D9">@dawsondx  ·  view.dawsondx.top</text>
      <text x="2" y="164" font-family='{FONT_MONO}' font-size="12.5" letter-spacing="1.4" fill="#8B949E">AI WORKFLOW ARCHITECT  ·  INDIE DEV</text>
    </g>

    <!-- Vertical Hairline Divider -->
    <rect x="498" y="38" width="1" height="134" fill="rgba(255,255,255,0.12)"/>

    <!-- Right Editorial Statement Block -->
    <rect class="hl" x="698" y="95" width="212" height="4.5" rx="2.25" fill="#F0B429"/>
    <text x="552" y="88" font-family='{FONT_SANS}' font-size="35" font-weight="700" letter-spacing="0.5" fill="#F4F5F7">把复杂，做成清晰的答案。</text>
    <rect class="cur" x="966" y="61" width="11" height="30" rx="1.8" fill="#F0B429"/>

    <text x="552" y="126" font-family='{FONT_SERIF}' font-size="18.5" font-style="italic" fill="#9CA3AF">Make it clear. Make it work. Deterministic engineering for AI workflows.</text>

    <!-- 4 Chapter Index -->
    {"".join(chapter_svg)}
    <rect class="ux" x="0" y="177" width="136" height="2.6" rx="1.3" fill="#4C8DFF"/>
  </g>
</svg>
'''


def build_divider(color: str, title: str) -> str:
    w, h = 1300, 44
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="dt">
  <title id="dt">{title}</title>
  <style>
    @keyframes sw {{
      0% {{ transform: translateX(0); }}
      72%, 100% {{ transform: translateX(1620px); }}
    }}
    .sw {{ animation: sw 4.6s cubic-bezier(.45, 0, .25, 1) infinite; }}
    @keyframes rot {{
      0% {{ transform: rotate(0deg); }}
      100% {{ transform: rotate(180deg); }}
    }}
    .rot {{
      transform-box: fill-box;
      transform-origin: center;
      animation: rot 9s linear infinite;
    }}
    @keyframes pulse {{
      0%, 100% {{ opacity: 0.45; }}
      50% {{ opacity: 1; }}
    }}
    .ring {{ animation: pulse 3.2s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{color}" stop-opacity="0"/>
      <stop offset="0.5" stop-color="{color}"/>
      <stop offset="1" stop-color="{color}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="ln">
      <rect x="0" y="19" width="614" height="6"/>
      <rect x="686" y="19" width="614" height="6"/>
    </clipPath>
  </defs>
  <path d="M0 22H614M686 22H1300" stroke="rgba(140,148,158,0.42)" stroke-width="1.4"/>
  <g clip-path="url(#ln)">
    <rect class="sw" x="-320" y="20.5" width="320" height="3" rx="1.5" fill="url(#g)"/>
  </g>
  <circle cx="621" cy="22" r="2.2" fill="rgba(140,148,158,0.45)"/>
  <circle cx="679" cy="22" r="2.2" fill="rgba(140,148,158,0.45)"/>
  <!-- Dawson Precision Compass Star Emblem -->
  <circle class="ring" cx="650" cy="22" r="12.5" fill="none" stroke="{color}" stroke-width="1.6"/>
  <g class="rot" stroke="{color}" stroke-width="1.8" stroke-linecap="round">
    <line x1="650" y1="14.5" x2="650" y2="29.5"/>
    <line x1="642.5" y1="22" x2="657.5" y2="22"/>
    <line x1="644.7" y1="16.7" x2="655.3" y2="27.3"/>
    <line x1="655.3" y1="16.7" x2="644.7" y2="27.3"/>
  </g>
</svg>
'''


def build_footer() -> str:
    w, h = 1300, 170
    grid = grid_paths(w, h, 26)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="ft fd">
  <title id="ft">如果这里的某个工具替你省下了十分钟，一颗 Star 就是最好的鼓励。If any tool here saves you ten minutes, a star means the world.</title>
  <desc id="fd">Closing footer card for Dawson's GitHub profile linking to view.dawsondx.top.</desc>
  <style>
    @keyframes cur {{
      0%, 49.9% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    .cur {{ animation: cur 1.1s steps(1) infinite; }}
    @keyframes dot {{
      0%, 100% {{ opacity: 0.45; }}
      50% {{ opacity: 1; }}
    }}
    .d1 {{ animation: dot 3.2s ease-in-out infinite; }}
    .d2 {{ animation: dot 3.2s ease-in-out -0.8s infinite; }}
    .d3 {{ animation: dot 3.2s ease-in-out -1.6s infinite; }}
    .d4 {{ animation: dot 3.2s ease-in-out -2.4s infinite; }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <defs>
    <clipPath id="fc"><rect width="{w}" height="{h}" rx="20"/></clipPath>
    <radialGradient id="fglow" cx="0.82" cy="0.5" r="0.55">
      <stop offset="0" stop-color="#F0B429" stop-opacity="0.11"/>
      <stop offset="1" stop-color="#0E1117" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <g clip-path="url(#fc)">
    <rect width="{w}" height="{h}" fill="#0E1117"/>
    <rect width="{w}" height="{h}" fill="url(#fglow)"/>
    <path d="{grid}" stroke="rgba(255,255,255,0.036)" stroke-width="1"/>

    <text x="86" y="74" font-family='{FONT_SANS}' font-size="26" font-weight="700" fill="#F4F5F7">如果这里的某个工具替你省下了十分钟，一颗 Star 就是最好的鼓励。</text>
    <rect class="cur" x="872" y="52" width="9" height="24" rx="1.5" fill="#F0B429"/>

    <text x="86" y="108" font-family='{FONT_SERIF}' font-size="17" font-style="italic" fill="#9CA3AF">If any tool here saves you ten minutes, a star means the world. Thanks for stopping by.</text>

    <g transform="translate(86, 134)">
      <rect class="d1" x="0" y="0" width="9" height="9" rx="2" fill="#4C8DFF"/>
      <rect class="d2" x="15" y="0" width="9" height="9" rx="2" fill="#0F9D7A"/>
      <rect class="d3" x="30" y="0" width="9" height="9" rx="2" fill="#E86A4A"/>
      <rect class="d4" x="45" y="0" width="9" height="9" rx="2" fill="#4D6BFE"/>
      <text x="68" y="8.5" font-family='{FONT_MONO}' font-size="12.5" letter-spacing="1.1" fill="#8B949E">IDEAS INTO SYSTEMS  ·  DAWSON  ·  VIEW.DAWSONDX.TOP</text>
    </g>

    <g transform="translate(1032, 62)">
      <rect x="0" y="0" width="188" height="46" rx="23" fill="rgba(255,255,255,0.06)" stroke="rgba(240,180,41,0.58)" stroke-width="1.3"/>
      <text x="94" y="28" text-anchor="middle" font-family='{FONT_MONO}' font-size="13.5" font-weight="600" fill="#F4F5F7">view.dawsondx.top ↗</text>
    </g>
  </g>
</svg>
'''


def main() -> None:
    (ASSETS / "header.svg").write_text(build_header(), encoding="utf-8")
    dividers = [
        ("divider-radar.svg", "#4C8DFF", "Section divider for dawson-skills-radar"),
        ("divider-checkup.svg", "#0F9D7A", "Section divider for dawson-skill-checkup"),
        ("divider-doc2exam.svg", "#E86A4A", "Section divider for dawson-doc2exam"),
        ("divider-dsh.svg", "#4D6BFE", "Section divider for DeepSeek Harness plugins"),
        ("divider-end.svg", "#F0B429", "Closing section divider"),
    ]
    for fname, color, title in dividers:
        (ASSETS / fname).write_text(build_divider(color, title), encoding="utf-8")
    (ASSETS / "footer.svg").write_text(build_footer(), encoding="utf-8")
    print("Generated header.svg, 5 dividers, and footer.svg in", ASSETS)


if __name__ == "__main__":
    main()
