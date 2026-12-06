
#!/usr/bin/env python3
"""
NEON.EXE Dashboard
GitHub profile statistics generator.
Style: Catppuccin Mocha x Cyberpunk

Usage:
    python generate_dashboard.py --demo
    GITHUB_TOKEN=your_token python generate_dashboard.py
"""

import os
import json
import argparse
import urllib.request
import urllib.error
from collections import Counter
from datetime import datetime

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

OUTPUT_FILE = "assets/dashboard.svg"

COLORS = {
    "base": "#1e1e2e",
    "mantle": "#181825",
    "surface": "#313244",
    "overlay": "#45475a",
    "text": "#cdd6f4",
    "subtext": "#a6adc8",
    "mauve": "#cba6f7",
    "blue": "#89b4fa",
    "teal": "#94e2d5",
    "pink": "#f5c2e7",
    "green": "#a6e3a1",
    "yellow": "#f9e2af",
    "peach": "#fab387",
    "red": "#f38ba8",
}

LANGUAGE_COLORS = {
    "Python": "#f9e2af",
    "Java": "#fab387",
    "JavaScript": "#f9e2af",
    "TypeScript": "#89b4fa",
    "HTML": "#fab387",
    "CSS": "#cba6f7",
    "C": "#94e2d5",
    "C++": "#89b4fa",
    "C#": "#b4befe",
    "PHP": "#cba6f7",
    "Dart": "#89dceb",
    "Go": "#94e2d5",
    "Rust": "#fab387",
    "Shell": "#a6e3a1",
}

# --------------------------------------------------
# GITHUB GRAPHQL
# --------------------------------------------------

GRAPHQL_URL = "https://api.github.com/graphql"

QUERY = """
query {
  viewer {
    login
    repositories(
      first: 100,
      ownerAffiliations: OWNER,
      isFork: false
    ) {
      totalCount
      nodes {
        name
        stargazerCount
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
            }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
    }
    pullRequests(first: 1) {
      totalCount
    }
  }
}
"""


def fetch_github_data(token):
    """Fetch public repository and contribution statistics."""

    payload = json.dumps({"query": QUERY}).encode("utf-8")

    request = urllib.request.Request(
        GRAPHQL_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "NEON-EXE-Dashboard",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))

        if "errors" in result:
            raise RuntimeError(result["errors"])

        return result["data"]["viewer"]

    except urllib.error.HTTPError as error:
        raise RuntimeError(
            f"GitHub API error: {error.code} {error.reason}"
        )


def process_github_data(data):
    """Transform GitHub response into dashboard statistics."""

    repositories = data["repositories"]["nodes"]

    languages = Counter()
    total_stars = 0

    for repo in repositories:
        total_stars += repo["stargazerCount"]

        for edge in repo["languages"]["edges"]:
            languages[edge["node"]["name"]] += edge["size"]

    return {
        "username": data["login"],
        "repositories": data["repositories"]["totalCount"],
        "stars": total_stars,
        "commits": data["contributionsCollection"][
            "totalCommitContributions"
        ],
        "pull_requests": data["pullRequests"]["totalCount"],
        "languages": languages,
    }


# --------------------------------------------------
# DEMO DATA
# --------------------------------------------------

def get_demo_data():
    """Fictional statistics for local preview."""

    return {
        "username": "your-username",
        "repositories": 18,
        "stars": 42,
        "commits": 156,
        "pull_requests": 23,
        "languages": Counter({
            "Java": 45000,
            "Python": 32000,
            "JavaScript": 28000,
            "HTML": 21000,
            "CSS": 16000,
            "C": 12000,
            "PHP": 9000,
            "Dart": 5000,
        }),
    }


# --------------------------------------------------
# SVG HELPERS
# --------------------------------------------------

def escape_xml(value):
    """Escape characters that are special in XML."""
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


def language_color(language):
    return LANGUAGE_COLORS.get(language, COLORS["overlay"])


def svg_text(x, y, value, size=12, color=None, weight=400):
    color = color or COLORS["text"]

    return f"""
    <text x="{x}" y="{y}"
      fill="{color}"
      font-family="JetBrains Mono, monospace"
      font-size="{size}"
      font-weight="{weight}">
      {escape_xml(value)}
    </text>
    """


# --------------------------------------------------
# DASHBOARD GENERATOR
# --------------------------------------------------

def generate_dashboard(stats):

    languages = stats["languages"]
    total_bytes = sum(languages.values())

    if total_bytes == 0:
        languages = Counter({"No data": 1})
        total_bytes = 1

    top_languages = languages.most_common(6)
    other_bytes = sum(
        value for _, value in languages.most_common()[6:]
    )

    if other_bytes:
        top_languages.append(("Other", other_bytes))

    # Language distribution
    language_bars = ""
    language_legend = ""
    current_x = 40
    bar_width = 720

    for language, size in top_languages:
        percentage = size / total_bytes * 100
        width = bar_width * size / total_bytes
        color = (
            COLORS["overlay"]
            if language == "Other"
            else language_color(language)
        )

        language_bars += f"""
        <rect x="{current_x}" y="185"
          width="{width:.2f}" height="12"
          rx="4" fill="{color}"/>
        """

        language_legend += f"""
        <circle cx="52" cy="{current_y := 226 + len(language_legend.split('<circle')) * 0}"
          r="0" fill="none"/>
        """

        current_x += width

    # Rebuild legend cleanly
    language_legend = ""

    for index, (language, size) in enumerate(top_languages):
        percentage = size / total_bytes * 100
        color = (
            COLORS["overlay"]
            if language == "Other"
            else language_color(language)
        )

        y = 232 + index * 25

        language_legend += f"""
        <circle cx="50" cy="{y - 4}" r="5" fill="{color}"/>
        {svg_text(65, y, language, 11)}
        {svg_text(350, y, f"{percentage:.1f}%", 11, COLORS["subtext"])}
        """

    # Language ranking
    ranking = ""

    for index, (language, size) in enumerate(top_languages):
        percentage = size / total_bytes * 100
        y = 300 + index * 28
        color = (
            COLORS["overlay"]
            if language == "Other"
            else language_color(language)
        )

        ranking += f"""
        {svg_text(40, y, language, 11)}
        <rect x="180" y="{y - 10}"
          width="390" height="8"
          rx="4" fill="{COLORS['surface']}"/>
        <rect x="180" y="{y - 10}"
          width="{390 * percentage / 100:.2f}" height="8"
          rx="4" fill="{color}">
          <animate attributeName="width"
            from="0"
            to="{390 * percentage / 100:.2f}"
            dur="1.2s" fill="freeze"/>
        </rect>
        {svg_text(590, y, f"{percentage:.1f}%", 10, COLORS["subtext"])}
        """

    # Metric cards
    metrics = [
        ("PUBLIC REPOS", stats["repositories"], COLORS["mauve"]),
        ("COMMITS", stats["commits"], COLORS["blue"]),
        ("PULL REQUESTS", stats["pull_requests"], COLORS["teal"]),
        ("STARS EARNED", stats["stars"], COLORS["pink"]),
    ]

    metric_svg = ""

    for index, (label, value, color) in enumerate(metrics):
        x = 40 + index * 190

        metric_svg += f"""
        <rect x="{x}" y="545"
          width="170" height="85"
          rx="12"
          fill="{COLORS['mantle']}"
          stroke="{COLORS['surface']}"
          stroke-width="1"/>

        {svg_text(x + 15, 572, label, 9, COLORS["subtext"], 600)}

        {svg_text(x + 15, 610, value, 25, color, 700)}
        """

    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
    <svg xmlns="http://www.w3.org/2000/svg"
      width="820" height="680"
      viewBox="0 0 820 680">

      <defs>
        <linearGradient id="background" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="{COLORS['base']}"/>
          <stop offset="100%" stop-color="{COLORS['mantle']}"/>
        </linearGradient>

        <filter id="glow">
          <feGaussianBlur stdDeviation="3" result="blur"/>
          <feMerge>
            <feMergeNode in="blur"/>
            <feMergeNode in="SourceGraphic"/>
          </feMerge>
        </filter>
      </defs>

      <rect width="820" height="680" rx="20"
        fill="url(#background)"/>

      <rect x="1" y="1" width="818" height="678"
        rx="20" fill="none"
        stroke="{COLORS['mauve']}"
        stroke-opacity="0.35"/>

      <!-- HEADER -->
      {svg_text(40, 48, "NEON.EXE", 23, COLORS["mauve"], 700)}
      {svg_text(40, 72, "GITHUB DEVELOPER DASHBOARD", 10, COLORS["subtext"])}

      <circle cx="750" cy="42" r="5" fill="{COLORS['green']}">
        <animate attributeName="opacity"
          values="1;0.3;1" dur="2s" repeatCount="indefinite"/>
      </circle>

      {svg_text(765, 46, "ONLINE", 9, COLORS["green"])}
      {svg_text(40, 105, f"USER // {stats['username']}", 12, COLORS["blue"])}

      <line x1="40" y1="125" x2="780" y2="125"
        stroke="{COLORS['surface']}" />

      <!-- LANGUAGE DISTRIBUTION -->
      {svg_text(40, 158, "01 // LANGUAGE DISTRIBUTION", 11, COLORS["mauve"], 600)}

      <rect x="40" y="175" width="740" height="32"
        rx="8" fill="{COLORS['surface']}"/>

      {language_bars}
      {language_legend}

      <!-- LANGUAGE RANKING -->
      {svg_text(40, 420, "02 // LANGUAGE BREAKDOWN", 11, COLORS["blue"], 600)}

      {ranking}

      <!-- METRICS -->
      {svg_text(40, 520, "03 // SYSTEM METRICS", 11, COLORS["teal"], 600)}

      {metric_svg}

      <!-- FOOTER -->
      <line x1="40" y1="650" x2="780" y2="650"
        stroke="{COLORS['surface']}"/>

      {svg_text(40, 670, f"LAST UPDATE // {now}", 8, COLORS["subtext"])}
      {svg_text(780, 670, "POWERED BY NEON.EXE", 8, COLORS["mauve"])}
    </svg>
    """

    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        file.write(svg)

    print(f"Dashboard generated: {OUTPUT_FILE}")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="Generate your NEON.EXE GitHub dashboard."
    )

    parser.add_argument(
        "--demo",
        action="store_true",
        help="Use fictional demo data."
    )

    args = parser.parse_args()

    if args.demo:
        print("Running in demo mode...")
        stats = get_demo_data()

    else:
        token = os.getenv("GITHUB_TOKEN")

        if not token:
            raise SystemExit(
                "Missing GITHUB_TOKEN environment variable. "
                "Use --demo for a preview."
            )

        print("Fetching GitHub data...")
        raw_data = fetch_github_data(token)
        stats = process_github_data(raw_data)

    generate_dashboard(stats)


if __name__ == "__main__":
    main()
