"""Render the Komarev total once, using the two original Moe Counter themes."""

import base64
import re
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET

BADGE = "https://komarev.com/ghpvc/?username=Xinqwq&style=for-the-badge"
THEMES = ("https://raw.githubusercontent.com/journey-ad/Moe-Counter/"
          "0d942bdd5b1903246a57e8e54a7088bf634f677b/assets/theme")
OUTPUT = Path("assets/profile-views.svg")
HISTORY_OFFSET = 1405 - 563  # Previous total minus Komarev's reading at migration.


def get_count():
    # Only the README pixel goes through GitHub Camo and increments the counter.
    with urlopen(BADGE, timeout=15) as response:
        label = ET.fromstring(response.read()).get("aria-label", "")
    match = re.fullmatch(r"PROFILE VIEWS: ([0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)", label)
    if not match:
        raise ValueError("Unexpected Komarev badge")
    return int(match[1].replace(",", ""))


def render(count):
    digits = str(count).zfill(7)
    width = max(760, 80 * len(digits))
    badge_width = 24 + 8 * len(f"{count:,}")
    parts = [f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
  width="{width}" height="289" viewBox="0 0 {width} 289" role="img" aria-label="Profile views: {count}">
  <title>Profile views: {count:,}</title>
  <desc>Komarev count with pixel art and mahjong digits from journey-ad/Moe-Counter.</desc>
  <rect width="113" height="28" fill="#555"/>
  <rect x="113" width="{badge_width}" height="28" fill="#007ec6"/>
  <g fill="white" text-anchor="middle" font-family="Verdana,DejaVu Sans,sans-serif" font-size="10" letter-spacing="1">
    <text x="56.5" y="18">PROFILE VIEWS</text>
    <text x="{113 + badge_width // 2}" y="18" font-weight="bold">{count:,}</text>
  </g>"""]
    for theme, w, h, y in [("booru-lewd", 45, 100, 44), ("booru-mjg", 80, 129, 160)]:
        parts.append("  <defs>")
        for digit in sorted(set(digits)):
            with urlopen(f"{THEMES}/{theme}/{digit}.gif", timeout=15) as response:
                gif = response.read()
            if not gif.startswith((b"GIF87a", b"GIF89a")) or not gif.endswith(b";"):
                raise ValueError(f"Invalid GIF for {theme}/{digit}")
            data = base64.b64encode(gif).decode("ascii")
            parts.append(f'    <image id="{theme}-{digit}" width="{w}" height="{h}" '
                         f'xlink:href="data:image/gif;base64,{data}"/>')
        parts.append("  </defs>")
        left = (width - w * len(digits)) // 2
        for i, digit in enumerate(digits):
            parts.append(f'  <use x="{left + i * w}" y="{y}" xlink:href="#{theme}-{digit}"/>')
    return "\n".join(parts) + "\n</svg>\n"


if __name__ == "__main__":
    count = get_count() + HISTORY_OFFSET
    print(f"Profile views including history: {count}")
    if OUTPUT.exists() and ET.parse(OUTPUT).getroot().get("aria-label") == f"Profile views: {count}":
        raise SystemExit(0)
    svg = render(count)
    root = ET.fromstring(svg)
    assert len(root.findall("{*}use")) == 2 * len(str(count).zfill(7))
    OUTPUT.write_text(svg, encoding="utf-8", newline="\n")
