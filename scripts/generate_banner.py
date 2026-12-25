"""Generate Vellum Dark & Vellum Light animated header banners (SVG).

Features smooth undulating dual-layer waves, floating sparkles, and a pure-CSS
cycling typewriter prompt with blinking cursor — zero external dependencies.
"""

from __future__ import annotations

from pathlib import Path

from vellum_palette import VELLUM_DARK, VELLUM_LIGHT

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"


def build_banner_svg(p: dict[str, str], is_dark: bool) -> str:
    wave1 = p["selection"] if is_dark else p["elevated"]
    wave2 = p["elevated"] if is_dark else "#E3DDD0"
    accent_grad_a = p["cursor"]
    accent_grad_b = p["cyan"]
    accent_grad_c = p["blue"]
    grid_opacity = "0.08" if is_dark else "0.10"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="176" viewBox="0 0 840 176" role="img" aria-label="aaron256 Vellum Animated Header">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{p['bg']}"/>
      <stop offset="100%" stop-color="{p['elevated']}"/>
    </linearGradient>
    <linearGradient id="titleAccent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{accent_grad_a}"/>
      <stop offset="52%" stop-color="{accent_grad_b}"/>
      <stop offset="100%" stop-color="{accent_grad_c}"/>
    </linearGradient>
    <pattern id="dotGrid" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="{p['muted']}" opacity="{grid_opacity}"/>
    </pattern>
    <clipPath id="cardClip">
      <rect x="1" y="1" width="838" height="174" rx="14"/>
    </clipPath>
  </defs>

  <style>
    .mono {{
      font-family: 'Vellum Mono NF', 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }}
    .sans {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans SC', sans-serif;
    }}
    .wave-a {{ animation: driftA 11s ease-in-out infinite; }}
    .wave-b {{ animation: driftB 15s ease-in-out infinite; }}
    .spark {{ animation: pulse 3.4s ease-in-out infinite; }}
    .sp2 {{ animation-delay: 1.1s; }}
    .sp3 {{ animation-delay: 2.2s; }}
    .cursor-blink {{ animation: blink 1.05s step-end infinite; }}

    /* Smooth 3-line cycling terminal subtitle */
    .line1 {{ animation: show1 12s ease-in-out infinite; }}
    .line2 {{ animation: show2 12s ease-in-out infinite; }}
    .line3 {{ animation: show3 12s ease-in-out infinite; }}

    @keyframes driftA {{
      0%, 100% {{ transform: translateX(0px); }}
      50% {{ transform: translateX(-36px); }}
    }}
    @keyframes driftB {{
      0%, 100% {{ transform: translateX(-28px); }}
      50% {{ transform: translateX(24px); }}
    }}
    @keyframes pulse {{
      0%, 100% {{ opacity: 0.28; }}
      50% {{ opacity: 0.95; }}
    }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @keyframes show1 {{
      0%, 28%   {{ opacity: 1; transform: translateY(0px); }}
      33%, 95%  {{ opacity: 0; transform: translateY(-5px); }}
      100%      {{ opacity: 1; transform: translateY(0px); }}
    }}
    @keyframes show2 {{
      0%, 29%   {{ opacity: 0; transform: translateY(5px); }}
      34%, 61%  {{ opacity: 1; transform: translateY(0px); }}
      66%, 100% {{ opacity: 0; transform: translateY(-5px); }}
    }}
    @keyframes show3 {{
      0%, 62%   {{ opacity: 0; transform: translateY(5px); }}
      67%, 94%  {{ opacity: 1; transform: translateY(0px); }}
      99%, 100% {{ opacity: 0; transform: translateY(-5px); }}
    }}
  </style>

  <g clip-path="url(#cardClip)">
    <rect x="0" y="0" width="840" height="176" fill="url(#bgGrad)"/>
    <rect x="0" y="0" width="840" height="176" fill="url(#dotGrid)"/>

    <!-- Dual undulating Vellum waves -->
    <g class="wave-b" opacity="0.72">
      <path d="M-40 132 Q 110 96, 260 128 T 560 124 T 880 130 L 880 185 L -40 185 Z" fill="{wave2}"/>
    </g>
    <g class="wave-a" opacity="0.62">
      <path d="M-20 144 Q 140 112, 300 140 T 620 136 T 900 142 L 900 185 L -20 185 Z" fill="{wave1}"/>
    </g>

    <!-- Subtle top accent bar -->
    <rect x="0" y="0" width="840" height="3" fill="url(#titleAccent)"/>

    <!-- Decorative ASCII sparkles -->
    <text x="58" y="42" class="mono spark" font-size="13" fill="{p['cursor']}">✦</text>
    <text x="772" y="48" class="mono spark sp2" font-size="13" fill="{p['cyan']}">✦</text>
    <text x="720" y="34" class="mono spark sp3" font-size="11" fill="{p['muted']}">°</text>
    <text x="112" y="138" class="mono spark sp2" font-size="11" fill="{p['green']}">+</text>
    <text x="742" y="132" class="mono spark" font-size="11" fill="{p['magenta']}">·</text>

    <!-- Mode Pill Badge -->
    <g transform="translate(322, 22)">
      <rect x="0" y="0" width="196" height="22" rx="11" fill="{p['elevated']}" stroke="{p['border']}" stroke-width="1"/>
      <circle cx="14" cy="11" r="3.5" fill="{p['green']}"/>
      <text x="26" y="15" class="mono" font-size="10.5" fill="{p['muted']}">{p['label']} · OKLCH</text>
    </g>

    <!-- Main Greeting Title -->
    <text x="420" y="88" text-anchor="middle" class="mono" font-size="34" font-weight="700" fill="{p['bright_fg']}" letter-spacing="0.5">
      Hi, I'm <tspan fill="url(#titleAccent)">aaron256</tspan>
    </text>

    <!-- Cycling Terminal Prompt Pill -->
    <g transform="translate(150, 108)">
      <rect x="0" y="0" width="540" height="32" rx="8" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1" opacity="0.92"/>
      <text x="16" y="20" class="mono" font-size="12.5" font-weight="700" fill="{p['green']}">❯</text>

      <g class="line1">
        <text x="34" y="20" class="mono" font-size="12.5" fill="{p['fg']}">crafting <tspan fill="{p['cursor']}" font-weight="600">Vellum Mono</tspan> &amp; OKLCH eye-friendly themes</text>
      </g>
      <g class="line2">
        <text x="34" y="20" class="mono" font-size="12.5" fill="{p['fg']}">Python · Typography · Terminal Aesthetics · Craft</text>
      </g>
      <g class="line3">
        <text x="34" y="20" class="mono" font-size="12.5" fill="{p['fg']}">anti-halation dev · saying no to #000 on #FFF</text>
      </g>

      <rect x="516" y="9" width="7" height="14" rx="1.5" fill="{p['cursor']}" class="cursor-blink"/>
    </g>
  </g>

  <!-- Crisp Outer Border -->
  <rect x="1" y="1" width="838" height="174" rx="14" fill="none" stroke="{p['border']}" stroke-width="1.5"/>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "banner-dark.svg").write_text(build_banner_svg(VELLUM_DARK, True), encoding="utf-8")
    (ASSETS / "banner-light.svg").write_text(build_banner_svg(VELLUM_LIGHT, False), encoding="utf-8")
    print("Generated banner-dark.svg & banner-light.svg")


if __name__ == "__main__":
    main()
