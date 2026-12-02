from html import escape
from pathlib import Path

from github_api import GitHubAPI
from language_calculator import calculate_statistics


# =====================================
# DESIGN CONFIGURATION
# =====================================

WIDTH = 760

BACKGROUND = "#0D1117"
CARD_BACKGROUND = "#161B22"
BORDER_COLOR = "#30363D"

TITLE_COLOR = "#E6EDF3"
TEXT_COLOR = "#E6EDF3"
MUTED_COLOR = "#8B949E"

BAR_BACKGROUND = "#30363D"

TITLE = "Github Language Statistic"
SUBTITLE = "Programming language distribution"


# =====================================
# LANGUAGE COLORS
# =====================================

LANGUAGE_COLORS = {
    "JavaScript": "#F1E05A",
    "TypeScript": "#3178C6",
    "Python": "#3572A5",
    "Java": "#B07219",
    "HTML": "#E34C26",
    "CSS": "#563D7C",
    "C": "#555555",
    "C++": "#F34B7D",
    "C#": "#178600",
    "PHP": "#4F5D95",
    "Go": "#00ADD8",
    "Rust": "#DEA584",
    "Kotlin": "#A97BFF",
    "Swift": "#F05138",
    "Dart": "#00B4AB",
    "Ruby": "#701516",
    "Shell": "#89E051",
    "Vue": "#41B883",
    "GLSL": "#89E051"
}

DEFAULT_COLORS = [
    "#58A6FF",
    "#A371F7",
    "#3FB950",
    "#F0883E",
    "#DB61A2",
    "#79C0FF",
    "#D29922",
    "#56D4DD"
]


# =====================================
# HELPER FUNCTIONS
# =====================================

def get_color(language, index):

    return LANGUAGE_COLORS.get(
        language,
        DEFAULT_COLORS[index % len(DEFAULT_COLORS)]
    )


def format_size(byte_count):

    byte_count = float(byte_count)

    if byte_count < 1_000:
        return f"{byte_count:.0f} B"

    elif byte_count < 1_000_000:
        return f"{byte_count / 1_000:.3f} KB"

    elif byte_count < 1_000_000_000:
        return f"{byte_count / 1_000_000:.3f} MB"

    else:
        return f"{byte_count / 1_000_000_000:.3f} GB"


# =====================================
# SVG GENERATOR
# =====================================

def generate_svg(statistics, repository_count):

    entries = list(statistics.items())

    # Total code size
    total_bytes = sum(statistics.values())

    # Layout
    top = 165
    row_height = 49
    bottom = 20

    height = top + len(entries) * row_height + bottom

    svg = [

        # SVG header
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}">',

        # Background
        f'<rect width="100%" height="100%" '
        f'rx="14" fill="{BACKGROUND}"/>',

        # Main card
        f'<rect x="1" y="1" '
        f'width="{WIDTH - 2}" height="{height - 2}" '
        f'rx="13" fill="{CARD_BACKGROUND}" '
        f'stroke="{BORDER_COLOR}" stroke-width="1"/>',

        # Title
        f'<text x="32" y="38" '
        f'font-family="Arial, sans-serif" '
        f'font-size="23" font-weight="bold" '
        f'fill="{TITLE_COLOR}">'
        f'{escape(TITLE)}</text>',

        # Subtitle
        f'<text x="32" y="61" '
        f'font-family="Arial, sans-serif" '
        f'font-size="12" fill="{MUTED_COLOR}">'
        f'{escape(SUBTITLE)}</text>'

    ]

    # =================================
    # STATISTIC CARDS
    # =================================

    card_y = 79

    # Repository count
    svg.extend([

        f'<rect x="32" y="{card_y}" '
        f'width="335" height="65" rx="8" '
        f'fill="{BACKGROUND}" '
        f'stroke="{BORDER_COLOR}"/>',

        f'<text x="47" y="{card_y + 22}" '
        f'font-family="Arial, sans-serif" '
        f'font-size="11" fill="{MUTED_COLOR}">'
        f'Repositories</text>',

        f'<text x="47" y="{card_y + 48}" '
        f'font-family="Arial, sans-serif" '
        f'font-size="21" font-weight="bold" '
        f'fill="{TITLE_COLOR}">'
        f'{repository_count}</text>'
    ])

    # Total code size
    svg.extend([

        f'<rect x="379" y="{card_y}" '
        f'width="349" height="65" rx="8" '
        f'fill="{BACKGROUND}" '
        f'stroke="{BORDER_COLOR}"/>',

        f'<text x="394" y="{card_y + 22}" '
        f'font-family="Arial, sans-serif" '
        f'font-size="11" fill="{MUTED_COLOR}">'
        f'Total code size</text>',

        f'<text x="394" y="{card_y + 48}" '
        f'font-family="Arial, sans-serif" '
        f'font-size="21" font-weight="bold" '
        f'fill="{TITLE_COLOR}">'
        f'{format_size(total_bytes)}</text>'
    ])

    # =================================
    # LANGUAGE BARS
    # =================================

    for index, (language, byte_count) in enumerate(entries):

        y = top + index * row_height

        color = get_color(language, index)

        # Proportional width based on total code size
        bar_width = (
            460 * byte_count / total_bytes
            if total_bytes > 0 else 0
        )

        # Format size using ONE function
        size_label = format_size(byte_count)

        svg.extend([

            # Language name
            f'<text x="32" y="{y}" '
            f'font-family="Arial, sans-serif" '
            f'font-size="13" font-weight="bold" '
            f'fill="{TEXT_COLOR}">'
            f'{escape(language)}</text>',

            # Code size on the right
            f'<text x="728" y="{y + 17}" '
            f'text-anchor="end" '
            f'font-family="Arial, sans-serif" '
            f'font-size="12" fill="{MUTED_COLOR}">'
            f'{size_label}</text>',

            # Background bar
            f'<rect x="32" y="{y + 10}" '
            f'width="460" height="9" '
            f'rx="5" fill="{BAR_BACKGROUND}"/>',

            # Proportional progress bar
            f'<rect x="32" y="{y + 10}" '
            f'width="{bar_width:.2f}" '
            f'height="9" rx="5" '
            f'fill="{color}"/>'
        ])

    # =================================
    # EMPTY DATA
    # =================================

    if not entries:

        svg.append(
            f'<text x="32" y="{top}" '
            f'font-family="Arial, sans-serif" '
            f'font-size="13" fill="{MUTED_COLOR}">'
            f'No language data available'
            f'</text>'
        )

    # Close SVG
    svg.append("</svg>")

    return "\n".join(svg)


# =====================================
# MAIN
# =====================================

def main():

    api = GitHubAPI()

    print("Loading repositories...")

    repositories = api.get_repositories()

    print(f"Found {len(repositories)} repositories.")

    repository_data = []

    for repository in repositories:

        owner = repository["owner"]["login"]
        name = repository["name"]

        print(f"Loading languages: {name}")

        languages = api.get_languages(owner, name)

        repository_data.append(languages)

    print("Calculating language statistics...")

    statistics = calculate_statistics(repository_data)

    svg = generate_svg(
        statistics,
        len(repositories)
    )

    project_root = Path(__file__).resolve().parent.parent
    
    output_path = project_root / "output" / "languages.svg"

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path.write_text(
        svg,
        encoding="utf-8"
    )

    print("SVG successfully generated.")

    print(f"Repositories: {len(repositories)}")
    print(f"Languages: {len(statistics)}")
    print(f"Total code size: {format_size(sum(statistics.values()))}")

    print(f"Output: {output_path}")


if __name__ == "__main__":
    main()
