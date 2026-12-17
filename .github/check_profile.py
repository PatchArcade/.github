"""Validate links served from this repository without contacting external sites."""
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

root = Path(__file__).resolve().parents[1]
readme = root / "profile" / "README.md"
body = readme.read_text(encoding="utf-8")
links = re.findall(r"\]\(([^)]+)\)", body)
if "https://patcharcade.github.io/patch-arcade/" not in links:
    raise SystemExit("Add a link to the daily puzzle.")
if not (root / "profile/banner.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
    raise SystemExit("Invalid profile banner.")

prefixes = (
    "https://raw.githubusercontent.com/PatchArcade/.github/main/",
    "https://github.com/PatchArcade/.github/blob/main/",
)
for url in links:
    if any(char.isspace() for char in url):
        raise SystemExit(f"Unescaped whitespace in {url}")
    parts = urlsplit(url)
    if parts.scheme and (parts.scheme != "https" or not parts.netloc):
        raise SystemExit(f"Expected a valid HTTPS link: {url}")
    for prefix in prefixes:
        if url.startswith(prefix):
            path = root / unquote(urlsplit(url[len(prefix):]).path)
            break
    else:
        if parts.scheme or not parts.path:
            continue
        path = readme.parent / unquote(parts.path)
    if not path.resolve().is_relative_to(root) or not path.is_file():
        raise SystemExit(f"Missing file for {url}")
print(f"Checked the profile, banner and repository paths in {len(links)} links.")
