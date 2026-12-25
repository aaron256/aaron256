"""Generate live Vellum-themed Neofetch & Vibe/Fortune Bento SVGs (Dark & Light).

Pulls real statistics for GitHub user `aaron256` via GitHub API (using GITHUB_TOKEN
when running inside GitHub Actions, or graceful verified defaults locally).
"""

from __future__ import annotations

import datetime as dt
import json
import os
import urllib.request
from html import escape
from pathlib import Path

from vellum_palette import VELLUM_DARK, VELLUM_LIGHT

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

USERNAME = "aaron256"
JOINED_DATE = dt.date(2020, 4, 16)

FORTUNES = [
    ("字体强迫症定律", "调了 3 小时 1.36x 行距与单层 a，只为让控制台报错看起来更优雅。"),
    ("OKLCH 护眼哲学", "拒绝 #000000 配 #FFFFFF 的 21:1 眩光，夜砚与素纸才是终极归宿。"),
    ("程序员冷知识", "There are only 10 types of devs: those who tweak terminals and those who lie."),
    ("Terminal Zen", "一个好用的终端配色，能让深夜 Debug 时的血压降低 42%。"),
    ("Vellum Mood", "Ink on vellum, crisp at 11.9:1 — 写代码也该像在宣纸上落笔。"),
    ("像素哲学", "如果一个 README 没有会跑的小狗和贪吃蛇，那它和普通文档有什么区别？"),
    ("调试玄学", "加了一行 print() 后 Bug 消失了——这叫量子纠缠式编程。"),
]

TRACKS = [
    ("Midnight Vellum Lo-Fi", "88 BPM · Warm Rain & Mechanical Keys"),
    ("OKLCH Chillwave Mix", "92 BPM · Soft Synth & Terminal Hum"),
    ("Paper Mono Study Beats", "84 BPM · Vinyl Crackle & Lo-Fi Piano"),
    ("Pixel Shiba Afternoon", "96 BPM · Cozy Chiptune & Coffee"),
]

# Crisp pixel-block 'V' emblem (11x9) — 100% font-independent geometry
V_EMBLEM = [
    "11.......11",
    "11.......11",
    "22.......22",
    "22.......22",
    ".33.....33.",
    "..44...44..",
    "...55.55...",
    "....666....",
    ".....6.....",
]


def fetch_github_stats() -> dict:
    """Fetch live public stats via GitHub GraphQL/REST API."""
    defaults = {
        "repos": 2,
        "stars": 1,
        "commits": 7,
        "followers": 0,
        "top_langs": [("Python", 100)],
        "repo_names": ["vellum-mono", "vellum-theme"],
    }
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        try:
            req = urllib.request.Request(
                f"https://api.github.com/users/{USERNAME}/repos?per_page=100",
                headers={"User-Agent": "aaron256-profile-bot"},
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                repos = json.loads(resp.read().decode("utf-8"))
            own = [r for r in repos if not r.get("fork")]
            defaults["repos"] = len(own)
            defaults["stars"] = sum(int(r.get("stargazers_count", 0)) for r in own)
            defaults["repo_names"] = [r["name"] for r in own if r["name"] != USERNAME][:3]
            return defaults
        except Exception:
            return defaults

    query = """
    query($login: String!) {
      user(login: $login) {
        followers { totalCount }
        repositories(first: 50, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
          totalCount
          nodes {
            name
            stargazerCount
            languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
              edges { size node { name } }
            }
          }
        }
        contributionsCollection {
          contributionCalendar { totalContributions }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "aaron256-profile-bot",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))["data"]["user"]
        nodes = data["repositories"]["nodes"]
        lang_bytes: dict[str, int] = {}
        stars = 0
        names = []
        for n in nodes:
            stars += int(n.get("stargazerCount", 0))
            if n["name"] != USERNAME:
                names.append(n["name"])
            for edge in n.get("languages", {}).get("edges", []):
                lname = edge["node"]["name"]
                lang_bytes[lname] = lang_bytes.get(lname, 0) + int(edge["size"])
        total_b = sum(lang_bytes.values()) or 1
        top_langs = sorted(
            [(k, round(v * 100 / total_b)) for k, v in lang_bytes.items()],
            key=lambda x: -x[1],
        )[:3]
        return {
            "repos": int(data["repositories"]["totalCount"]),
            "stars": stars,
            "commits": int(data["contributionsCollection"]["contributionCalendar"]["totalContributions"]),
            "followers": int(data["followers"]["totalCount"]),
            "top_langs": top_langs or [("Python", 100)],
            "repo_names": names[:3] or ["vellum-mono", "vellum-theme"],
        }
    except Exception:
        return defaults


def format_uptime(today: dt.date) -> str:
    years = today.year - JOINED_DATE.year
    months = today.month - JOINED_DATE.month
    if today.day < JOINED_DATE.day:
        months -= 1
    if months < 0:
        years -= 1
        months += 12
    return f"{years}y {months}m (since 2020-04)"


def _render_emblem(p: dict[str, str], ox: int, oy: int, cell: int = 11) -> str:
    cmap = {
        "1": p["cursor"],
        "2": p["yellow"],
        "3": p["green"],
        "4": p["cyan"],
        "5": p["blue"],
        "6": p["magenta"],
    }
    rects = []
    for r, row in enumerate(V_EMBLEM):
        for c, ch in enumerate(row):
            if ch in cmap:
                rects.append(
                    f'<rect x="{ox + c * cell}" y="{oy + r * cell}" width="{cell - 2}" height="{cell - 2}" rx="2" fill="{cmap[ch]}"/>'
                )
    return "\n".join(rects)


def build_neofetch_svg(p: dict[str, str], stats: dict, today: dt.date) -> str:
    uptime = format_uptime(today)
    lang_str = " · ".join(f"{name} {pct}%" for name, pct in stats["top_langs"])
    projects_str = ", ".join(stats["repo_names"][:2])

    emblem_svg = _render_emblem(p, ox=84, oy=100, cell=11)

    info_rows = [
        ("Host", "GitHub · Vellum Craftspace", p["blue"]),
        ("Uptime", uptime, p["green"]),
        ("Font", "Vellum Mono NF (Paper + 寒蝉 · 1.36×)", p["cursor"]),
        ("Theme", f"{p['name']} (OKLCH · APCA Verified)", p["magenta"]),
        ("Craft", projects_str, p["cyan"]),
        ("Stack", f"{lang_str} · FontTools · Terminals", p["yellow"]),
        (
            "Stats",
            f"{stats['repos']} Public Repos · ★ {stats['stars']} Stars · {stats['commits']} Contribs/yr",
            p["red"],
        ),
        ("Updated", today.isoformat() + " (Auto via Actions)", p["muted"]),
    ]

    # Fixed X coordinates for razor-sharp column alignment on every font/OS
    rows_svg = "\n".join(
        f'<text x="292" y="{104 + i * 21}" class="mono" font-size="12.5" fill="{col}" font-weight="700">{escape(k)}</text>'
        f'<text x="356" y="{104 + i * 21}" class="mono" font-size="12.5" fill="{p["muted"]}">:</text>'
        f'<text x="370" y="{104 + i * 21}" class="mono" font-size="12.5" fill="{p["fg"]}">{escape(v)}</text>'
        for i, (k, v, col) in enumerate(info_rows)
    )

    swatches = [
        p["black"], p["red"], p["green"], p["yellow"],
        p["blue"], p["magenta"], p["cyan"], p["white"],
    ]
    swatch_svg = "\n".join(
        f'<rect x="{292 + i * 28}" y="276" width="22" height="14" rx="4" fill="{col}" stroke="{p["border"]}" stroke-width="0.8"/>'
        for i, col in enumerate(swatches)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="312" viewBox="0 0 840 312" role="img" aria-label="aaron256 Neofetch Terminal Profile">
  <style>
    .mono {{
      font-family: 'Vellum Mono NF', 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }}
    .blink {{ animation: blink 1.1s step-end infinite; }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
  </style>

  <!-- Terminal Outer Frame -->
  <rect x="1" y="1" width="838" height="310" rx="12" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1.5"/>
  <path d="M12 1 H828 A11 11 0 0 1 839 12 V34 H1 V12 A11 11 0 0 1 12 1 Z" fill="{p['elevated']}"/>
  <line x1="1" y1="34" x2="839" y2="34" stroke="{p['border']}" stroke-width="1"/>

  <!-- Window Buttons -->
  <circle cx="22" cy="18" r="5" fill="{p['red']}"/>
  <circle cx="38" cy="18" r="5" fill="{p['yellow']}"/>
  <circle cx="54" cy="18" r="5" fill="{p['green']}"/>
  <text x="74" y="22" class="mono" font-size="12" font-weight="600" fill="{p['fg']}">aaron256@vellum: ~ — fastfetch</text>
  <text x="822" y="22" text-anchor="end" class="mono" font-size="11" fill="{p['muted']}">zsh · {p['label']}</text>

  <!-- Prompt line -->
  <text x="26" y="58" class="mono" font-size="12.5">
    <tspan fill="{p['green']}" font-weight="700">❯ </tspan>
    <tspan fill="{p['cyan']}">neofetch</tspan>
    <tspan fill="{p['muted']}"> --theme </tspan>
    <tspan fill="{p['cursor']}">vellum</tspan>
  </text>

  <!-- Left Vellum Geometric Emblem Card -->
  <rect x="34" y="76" width="220" height="206" rx="10" fill="{p['elevated']}" stroke="{p['border']}" stroke-width="1"/>
  {emblem_svg}
  <text x="144" y="228" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="{p['fg']}" letter-spacing="1.6">VELLUM STUDIO</text>
  <text x="144" y="248" text-anchor="middle" class="mono" font-size="10.5" fill="{p['muted']}">aaron256 · OKLCH</text>
  <line x1="78" y1="262" x2="210" y2="262" stroke="{p['border']}" stroke-width="1" stroke-dasharray="3 3"/>

  <!-- Right Header -->
  <text x="292" y="76" class="mono" font-size="14" font-weight="700">
    <tspan fill="{p['cursor']}">aaron256</tspan><tspan fill="{p['muted']}">@</tspan><tspan fill="{p['blue']}">github</tspan>
  </text>
  <line x1="292" y1="84" x2="540" y2="84" stroke="{p['border']}" stroke-width="1" stroke-dasharray="4 3"/>

  <!-- Neofetch Live Key-Value Rows -->
  {rows_svg}

  <!-- Vellum Palette Swatches -->
  {swatch_svg}
  <text x="526" y="287" class="mono" font-size="11" fill="{p['muted']}">ANSI 0-7 · {p['name']}</text>
  <rect x="808" y="276" width="8" height="14" rx="1.5" fill="{p['cursor']}" class="blink"/>
</svg>
"""


def build_vibe_svg(p: dict[str, str], today: dt.date) -> str:
    day_idx = today.toordinal()
    fortune_title, fortune_body = FORTUNES[day_idx % len(FORTUNES)]
    track_name, track_meta = TRACKS[day_idx % len(TRACKS)]

    if len(fortune_body) > 34:
        split_at = 32
        for sep in ("，", "—", "·", " "):
            pos = fortune_body.find(sep, 18, 38)
            if pos != -1:
                split_at = pos + 1
                break
        line1 = fortune_body[:split_at].strip()
        line2 = fortune_body[split_at:].strip()
    else:
        line1 = fortune_body
        line2 = ""

    eq_colors = [p["cyan"], p["green"], p["cursor"], p["blue"], p["magenta"], p["red"], p["yellow"]]
    eq_bars = "\n".join(
        f'<rect x="{34 + i * 11}" y="78" width="6" height="32" rx="3" fill="{col}" class="eq b{i}"/>'
        for i, col in enumerate(eq_colors)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="142" viewBox="0 0 840 142" role="img" aria-label="Coding Radio and Daily Dev Fortune">
  <style>
    .mono {{
      font-family: 'Vellum Mono NF', 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }}
    .sans {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans SC', sans-serif;
    }}
    .eq {{ transform-box: fill-box; transform-origin: bottom center; }}
    .b0 {{ animation: eqA 1.1s ease-in-out infinite; }}
    .b1 {{ animation: eqB 0.85s ease-in-out infinite 0.12s; }}
    .b2 {{ animation: eqC 1.25s ease-in-out infinite 0.25s; }}
    .b3 {{ animation: eqA 0.95s ease-in-out infinite 0.35s; }}
    .b4 {{ animation: eqB 1.15s ease-in-out infinite 0.18s; }}
    .b5 {{ animation: eqC 0.90s ease-in-out infinite 0.42s; }}
    .b6 {{ animation: eqA 1.20s ease-in-out infinite 0.08s; }}

    @keyframes eqA {{
      0%, 100% {{ transform: scaleY(0.28); }}
      50% {{ transform: scaleY(0.95); }}
    }}
    @keyframes eqB {{
      0%, 100% {{ transform: scaleY(0.75); }}
      50% {{ transform: scaleY(0.22); }}
    }}
    @keyframes eqC {{
      0%, 100% {{ transform: scaleY(0.45); }}
      40% {{ transform: scaleY(1.00); }}
      80% {{ transform: scaleY(0.30); }}
    }}
  </style>

  <!-- Left Bento Card: Coding Radio / Vibe -->
  <rect x="1" y="1" width="388" height="140" rx="12" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1.5"/>
  <rect x="14" y="14" width="96" height="22" rx="11" fill="{p['elevated']}" stroke="{p['border']}" stroke-width="1"/>
  <circle cx="26" cy="25" r="3.5" fill="{p['green']}"/>
  <text x="36" y="29" class="mono" font-size="10.5" fill="{p['green']}">ON AIR</text>
  <text x="372" y="29" text-anchor="end" class="mono" font-size="10.5" fill="{p['muted']}">LO-FI RADIO</text>

  <!-- Equalizer + Track Info -->
  <rect x="24" y="68" width="94" height="52" rx="8" fill="{p['elevated']}" stroke="{p['border']}" stroke-width="1"/>
  {eq_bars}

  <text x="134" y="78" class="mono" font-size="14" font-weight="700" fill="{p['bright_fg']}">{escape(track_name)}</text>
  <text x="134" y="99" class="mono" font-size="11" fill="{p['muted']}">{escape(track_meta)}</text>

  <!-- Faux progress bar -->
  <rect x="134" y="112" width="232" height="5" rx="2.5" fill="{p['elevated']}"/>
  <rect x="134" y="112" width="148" height="5" rx="2.5" fill="{p['cursor']}"/>

  <!-- Right Bento Card: Daily Dev Fortune / Joke -->
  <rect x="405" y="1" width="434" height="140" rx="12" fill="{p['bg']}" stroke="{p['border']}" stroke-width="1.5"/>
  <rect x="420" y="14" width="144" height="22" rx="11" fill="{p['elevated']}" stroke="{p['border']}" stroke-width="1"/>
  <text x="434" y="29" class="mono" font-size="10.5" fill="{p['cursor']}">🎲 {escape(fortune_title)}</text>
  <text x="822" y="29" text-anchor="end" class="mono" font-size="10.5" fill="{p['muted']}">fortune #{day_idx % 999}</text>

  <text x="422" y="72" class="sans" font-size="13.5" font-weight="500" fill="{p['fg']}">“{escape(line1)}{'”' if not line2 else ''}</text>
  {f'<text x="422" y="96" class="sans" font-size="13.5" font-weight="500" fill="{p["fg"]}">{escape(line2)}”</text>' if line2 else ''}

  <line x1="422" y1="114" x2="822" y2="114" stroke="{p['border']}" stroke-width="1" stroke-dasharray="3 3"/>
  <text x="422" y="130" class="mono" font-size="10.5" fill="{p['muted']}">$ daily-refresh · auto-rotated on {today.isoformat()}</text>
</svg>
"""


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    today = dt.date.today()
    stats = fetch_github_stats()

    (ASSETS / "neofetch-dark.svg").write_text(build_neofetch_svg(VELLUM_DARK, stats, today), encoding="utf-8")
    (ASSETS / "neofetch-light.svg").write_text(build_neofetch_svg(VELLUM_LIGHT, stats, today), encoding="utf-8")
    (ASSETS / "vibe-dark.svg").write_text(build_vibe_svg(VELLUM_DARK, today), encoding="utf-8")
    (ASSETS / "vibe-light.svg").write_text(build_vibe_svg(VELLUM_LIGHT, today), encoding="utf-8")
    print(f"Generated neofetch & vibe SVGs for {USERNAME} (repos={stats['repos']}, stars={stats['stars']})")


if __name__ == "__main__":
    main()
