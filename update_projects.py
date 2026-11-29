import html
import json
import os
import textwrap
import urllib.request

USERNAME = "youssefsorror2004"
API_URL = f"https://api.github.com/users/{USERNAME}/repos?sort=pushed&per_page=15"


def fetch_repos():
    headers = {"User-Agent": "github-profile-svg-generator"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(API_URL, headers=headers)
    with urllib.request.urlopen(req) as resp:
        repos = json.loads(resp.read().decode("utf-8"))
    filtered = [
        r for r in repos
        if r.get("name", "").lower() != USERNAME.lower() and not r.get("fork")
    ]
    return filtered[:4]


def truncate(text, length):
    if len(text) <= length:
        return text
    return text[: length - 1].rstrip() + "…"


def build_svg(repos):
    positions = [(24, 54), (462, 54), (24, 178), (462, 178)]
    height = 186 if len(repos) <= 2 else 310
    cards_svg = []

    for idx, repo in enumerate(repos):
        x, y = positions[idx]
        name = html.escape(truncate(repo.get("name", "Repository"), 26))
        desc_raw = repo.get("description") or "No description provided."
        lines = textwrap.wrap(desc_raw, width=50)[:2]
        line1 = html.escape(lines[0]) if len(lines) > 0 else ""
        line2 = html.escape(truncate(lines[1], 50)) if len(lines) > 1 else ""
        lang = html.escape(repo.get("language") or "Code")
        stars = repo.get("stargazers_count", 0)
        forks = repo.get("forks_count", 0)
        pushed = (repo.get("pushed_at") or "")[:10]
        accent = "#e11d48" if idx % 2 == 1 else "#3b82f6"
        lang_color = "#fb7185" if idx % 2 == 1 else "#60a5fa"

        card = f"""
  <g transform="translate({x}, {y})">
    <rect width="414" height="110" rx="10" fill="#0f172a" fill-opacity="0.82" stroke="#1e293b" stroke-width="1.2"/>
    <rect x="0" y="16" width="3" height="24" rx="1.5" fill="{accent}"/>
    <text x="18" y="30" fill="#f8fafc" font-family="system-ui, -apple-system, sans-serif" font-size="14.5" font-weight="700">{name}</text>
    <text x="396" y="29" fill="{lang_color}" font-family="monospace" font-size="10.5" font-weight="bold" text-anchor="end">{lang.upper()}</text>
    <text x="18" y="54" fill="#94a3b8" font-family="system-ui, -apple-system, sans-serif" font-size="11.5">{line1}</text>
    <text x="18" y="71" fill="#94a3b8" font-family="system-ui, -apple-system, sans-serif" font-size="11.5">{line2}</text>
    <text x="18" y="96" fill="#64748b" font-family="monospace" font-size="10">STARS {stars}  ·  FORKS {forks}</text>
    <text x="396" y="96" fill="#64748b" font-family="monospace" font-size="10" text-anchor="end">UPDATED {pushed}</text>
  </g>"""
        cards_svg.append(card)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {height}" width="100%">
  <defs>
    <linearGradient id="projBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070a12"/>
      <stop offset="100%" stop-color="#0b1120"/>
    </linearGradient>
    <pattern id="projGrid" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.7" fill="#334155" fill-opacity="0.35"/>
    </pattern>
  </defs>

  <rect x="1" y="1" width="898" height="{height - 2}" rx="12" fill="url(#projBg)" stroke="#1e293b" stroke-width="1.5"/>
  <rect x="1" y="1" width="898" height="{height - 2}" rx="12" fill="url(#projGrid)"/>

  <text x="24" y="34" fill="#60a5fa" font-family="monospace" font-size="11.5" font-weight="bold" letter-spacing="1.8">LATEST GITHUB REPOSITORIES // AUTO-SYNCED</text>
  <circle cx="808" cy="30" r="3.5" fill="#e11d48">
    <animate attributeName="opacity" values="1;0.25;1" dur="2s" repeatCount="indefinite"/>
  </circle>
  <text x="876" y="34" fill="#94a3b8" font-family="monospace" font-size="10.5" text-anchor="end" letter-spacing="1.2">LIVE API</text>
{"".join(cards_svg)}
</svg>
"""
    return svg


if __name__ == "__main__":
    repositories = fetch_repos()
    output = build_svg(repositories)
    with open("projects.svg", "w", encoding="utf-8") as f:
        f.write(output)
