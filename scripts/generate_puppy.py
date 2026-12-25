"""Generate minimalist monochrome (black & white) 2D animated pixel puppy SVGs.

Zero UI chrome, zero dialogue bubbles — just a clean framed enclosure with a
cute 1-bit monochrome animated floppy-ear puppy roaming freely (Dark & Light).
"""

from __future__ import annotations

from pathlib import Path

from vellum_palette import VELLUM_DARK, VELLUM_LIGHT

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# 24x16 1-bit monochrome floppy-ear puppy facing RIGHT
# Legend:
#   . = transparent
#   # = foreground ink (dark ink in Light mode, luminous off-white in Dark mode)
#   o = interior fill (canvas bg so outline & floppy ear pop cleanly)

WALK_1 = [
    "...........######.......",
    ".........##oooooo##.....",
    "........#oo##oooooo#....",
    "........#o####ooo#o#....",
    "........#o####ooo#oo###.",
    "..##....#oo###oooooo###.",
    ".#oo#...#ooo##ooooooo##.",
    ".#ooo####oooooooooooo#..",
    "..#oooooooooooooo####...",
    "..#ooooooooooooooo#.....",
    "...#ooooooooooooo#......",
    "...#ooooooooooooo#......",
    "....##oo#####oo##.......",
    "...#oo##ooooo##oo#......",
    "...#oo#.......#oo#......",
    "...###.........###......",
]

WALK_2 = [
    "........................",
    "...........######.......",
    ".........##oooooo##.....",
    "........#oo##oooooo#....",
    "........#o####ooo#o#....",
    "...##...#o####ooo#oo###.",
    "..#oo#..#oo###oooooo###.",
    "..#ooo###ooo##ooooooo##.",
    "..#oooooooooooooooooo#..",
    "..#oooooooooooooo####...",
    "...#oooooooooooooo#.....",
    "...#ooooooooooooo#......",
    "....###o#####o###.......",
    ".....#o#.....#o#........",
    ".....#o#.....#o#........",
    ".....###.....###........",
]

WALK_3 = [
    "...........######.......",
    ".........##oooooo##.....",
    "........#oo##oooooo#....",
    "........#o####ooo#o#....",
    "........#o####ooo#oo###.",
    ".##.....#oo###oooooo###.",
    "#oo#....#ooo##ooooooo##.",
    "#oooo####oooooooooooo#..",
    ".#ooooooooooooooo####...",
    "..#ooooooooooooooo#.....",
    "...#ooooooooooooo#......",
    "...#ooooooooooooo#......",
    "....##oo#####oo##.......",
    ".....##oo#o#oo##........",
    "......#oo#.#oo#.........",
    "......###...###.........",
]

SIT_1 = [
    "...........######.......",
    ".........##oooooo##.....",
    "........#oo##oooooo#....",
    "........#o####ooo#o#....",
    "........#o####ooo#oo###.",
    "........#oo###oooooo###.",
    "........#ooo##ooooooo##.",
    ".........#ooooooooooo#..",
    "....##....#oooooo####...",
    "...#oo#..#oooooooo#.....",
    "...#ooo##ooooooooo#.....",
    "....#ooooooooooooo#.....",
    ".....#ooooooooooo#......",
    ".....#oooo#oooooo#......",
    ".....##ooo#ooooo##......",
    "......###########.......",
]

SIT_2 = [
    "...........######.......",
    ".........##oooooo##.....",
    "........#oo##oooooo#....",
    "........#o####ooooo#....",
    "........#o####oo##oo###.",
    "........#oo###oooooo###.",
    "........#ooo##ooooooo##.",
    "...##....#ooooooooooo#..",
    "..#oo#....#oooooo####...",
    "..#ooo###ooooooooo#.....",
    "...#oooooooooooooo#.....",
    "....#ooooooooooooo#.....",
    ".....#ooooooooooo#......",
    ".....#oooo#oooooo#......",
    ".....##ooo#ooooo##......",
    "......###########.......",
]


def _render_grid(grid: list[str], ink: str, fill: str, scale: int) -> str:
    cmap = {"#": ink, "o": fill}
    rects: list[str] = []
    for r, row in enumerate(grid):
        c = 0
        n = len(row)
        while c < n:
            ch = row[c]
            if ch not in cmap:
                c += 1
                continue
            start = c
            while c < n and row[c] == ch:
                c += 1
            rects.append(
                f'<rect x="{start * scale}" y="{r * scale}" width="{(c - start) * scale}" height="{scale}" fill="{cmap[ch]}"/>'
            )
    return "\n".join(rects)


def build_puppy_svg(is_dark: bool) -> str:
    p = VELLUM_DARK if is_dark else VELLUM_LIGHT
    bg = p["bg"]
    ink = p["bright_fg"] if is_dark else p["fg"]
    border = p["border"]
    floor = p["muted"]
    scale = 4  # 24*4 = 96px wide, 16*4 = 64px tall

    walk1 = _render_grid(WALK_1, ink, bg, scale)
    walk2 = _render_grid(WALK_2, ink, bg, scale)
    walk3 = _render_grid(WALK_3, ink, bg, scale)
    sit1 = _render_grid(SIT_1, ink, bg, scale)
    sit2 = _render_grid(SIT_2, ink, bg, scale)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="148" viewBox="0 0 840 148" role="img" aria-label="Minimalist Monochrome 2D Animated Pixel Puppy">
  <defs>
    <clipPath id="boxClip">
      <rect x="2" y="2" width="836" height="144" rx="10"/>
    </clipPath>
  </defs>

  <style>
    .pup-mover {{
      animation: pup-patrol 16s linear infinite;
    }}
    .pup-facing {{
      transform-origin: 48px 32px;
      animation: pup-flip 16s step-end infinite;
    }}
    .walk-cycle {{
      animation: show-walk 16s step-end infinite;
    }}
    .sit-cycle {{
      animation: show-sit 16s step-end infinite;
    }}
    .wf1 {{ animation: wf-1 0.42s step-end infinite; }}
    .wf2 {{ animation: wf-2 0.42s step-end infinite; }}
    .wf3 {{ animation: wf-3 0.42s step-end infinite; }}
    .sf1 {{ animation: sf-1 1.1s step-end infinite; }}
    .sf2 {{ animation: sf-2 1.1s step-end infinite; }}

    @keyframes pup-patrol {{
      0%   {{ transform: translateX(76px); }}
      36%  {{ transform: translateX(664px); }}
      50%  {{ transform: translateX(664px); }}
      86%  {{ transform: translateX(76px); }}
      100% {{ transform: translateX(76px); }}
    }}
    @keyframes pup-flip {{
      0%   {{ transform: scaleX(1); }}
      50%  {{ transform: scaleX(-1); }}
      100% {{ transform: scaleX(1); }}
    }}
    @keyframes show-walk {{
      0%   {{ opacity: 1; }}
      36%  {{ opacity: 0; }}
      50%  {{ opacity: 1; }}
      86%  {{ opacity: 0; }}
      100% {{ opacity: 1; }}
    }}
    @keyframes show-sit {{
      0%   {{ opacity: 0; }}
      36%  {{ opacity: 1; }}
      50%  {{ opacity: 0; }}
      86%  {{ opacity: 1; }}
      100% {{ opacity: 0; }}
    }}
    @keyframes wf-1 {{
      0%   {{ opacity: 1; }}
      25%  {{ opacity: 0; }}
      100% {{ opacity: 0; }}
    }}
    @keyframes wf-2 {{
      0%   {{ opacity: 0; }}
      25%  {{ opacity: 1; }}
      50%  {{ opacity: 0; }}
      75%  {{ opacity: 1; }}
      100% {{ opacity: 0; }}
    }}
    @keyframes wf-3 {{
      0%   {{ opacity: 0; }}
      50%  {{ opacity: 1; }}
      75%  {{ opacity: 0; }}
      100% {{ opacity: 0; }}
    }}
    @keyframes sf-1 {{
      0%   {{ opacity: 1; }}
      72%  {{ opacity: 0; }}
      100% {{ opacity: 1; }}
    }}
    @keyframes sf-2 {{
      0%   {{ opacity: 0; }}
      72%  {{ opacity: 1; }}
      100% {{ opacity: 0; }}
    }}
  </style>

  <!-- Minimalist Monochrome Box -->
  <g clip-path="url(#boxClip)">
    <rect x="0" y="0" width="840" height="148" fill="{bg}"/>

    <!-- Subtle monochrome floor baseline -->
    <line x1="28" y1="118" x2="812" y2="118" stroke="{floor}" stroke-width="1" stroke-dasharray="3 5" opacity="0.45"/>

    <!-- Minimalist Monochrome Puppy -->
    <g class="pup-mover">
      <g transform="translate(0, 54)" shape-rendering="crispEdges">
        <g class="pup-facing">
          <g class="walk-cycle">
            <g class="wf1">{walk1}</g>
            <g class="wf2">{walk2}</g>
            <g class="wf3">{walk3}</g>
          </g>
          <g class="sit-cycle">
            <g class="sf1">{sit1}</g>
            <g class="sf2">{sit2}</g>
          </g>
        </g>
      </g>
    </g>
  </g>

  <rect x="1" y="1" width="838" height="146" rx="10" fill="none" stroke="{border}" stroke-width="1.5"/>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "puppy-dark.svg").write_text(build_puppy_svg(is_dark=True), encoding="utf-8")
    (ASSETS / "puppy-light.svg").write_text(build_puppy_svg(is_dark=False), encoding="utf-8")
    print("Generated minimalist monochrome floppy-ear puppy SVGs")


if __name__ == "__main__":
    main()
