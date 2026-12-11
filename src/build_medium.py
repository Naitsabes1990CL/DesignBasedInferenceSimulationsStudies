"""Assemble the Medium post from its Markdown sections as HTML.

Usage (from the repo root)::

    python -m src.build_medium                    # images from GitHub
    python -m src.build_medium --branch main      # another branch
    python -m src.build_medium --repo owner/name  # another repository

The GitHub repository defaults to the clone's ``origin`` remote, so a
fork's post points at the fork's figures.

Writes two files:

- ``medium/post.html``: images point at the public GitHub copies in
  ``figures/post``. Open it in a browser, select all, copy and paste
  into a new Medium story; Medium fetches the images from GitHub.
- ``medium/post_local.html``: the same page with local image paths,
  for checking the layout before the figures are pushed.

Medium does not read Markdown, and a pasted line break starts a new
line, so the sections (wrapped at 72 characters for editing) are
rendered to HTML, where a wrapped paragraph is one paragraph again.
An image followed by an italic paragraph becomes a figure with that
paragraph as its caption.
"""

from __future__ import annotations

import argparse
import html
import re
import subprocess
from pathlib import Path

import mistune

ROOT = Path(__file__).resolve().parents[1]
MEDIUM = ROOT / "medium"
RAW = "https://raw.githubusercontent.com"
"""Host of GitHub's raw files."""

_GITHUB = re.compile(r"github\.com[:/](?P<repo>[^/]+/[^/]+?)(?:\.git)?/?$")
"""``owner/name`` in an HTTPS or SSH GitHub remote URL."""


def origin_repo(root: Path = ROOT) -> str:
    """``owner/name`` of the clone's ``origin`` remote on GitHub.

    Raises:
        ValueError: If there is no ``origin`` or it is not on GitHub.
    """
    try:
        url = subprocess.run(
            ["git", "-C", str(root), "remote", "get-url", "origin"],
            capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as error:
        raise ValueError("no git remote 'origin'; pass --repo") from error
    match = _GITHUB.search(url)
    if match is None:
        raise ValueError(f"origin {url!r} is not on GitHub; pass --repo")
    return match["repo"]

_FIGURE = re.compile(
    r"!\[(?P<alt>[^\]]*)\]\(\.\./(?P<path>figures/[^)]+)\)"
    r"(?:\n\n\*(?P<caption>[^*]+(?:\n[^*]+)*)\*(?=\n\n|\Z))?")
"""An image, optionally followed by an italic caption paragraph."""

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>
body {{ max-width: 700px; margin: 3em auto; padding: 0 1em;
        font: 20px/1.6 Georgia, serif; color: #242424; }}
h1, h2, h3 {{ font-family: Helvetica, Arial, sans-serif; }}
figure {{ margin: 2em 0; }}
img {{ max-width: 100%; }}
figcaption {{ font-size: 15px; color: #6b6b6b; text-align: center; }}
</style>
</head>
<body>
<!-- Select all, copy and paste into a new Medium story. -->
{body}
</body>
</html>
"""


def section_files(folder: Path = MEDIUM) -> list[Path]:
    """The section drafts in order: ``01_*.md``, ``02_*.md``, ..."""
    return sorted(folder.glob("[0-9][0-9]_*.md"))


def _figure(match: re.Match, image_root: str) -> str:
    """Raw HTML for one image and its optional caption."""
    src = f"{image_root}/{match['path']}"
    alt = html.escape(match["alt"], quote=True)
    caption = match["caption"]
    inner = f'<img src="{src}" alt="{alt}">'
    if caption:
        text = mistune.html(" ".join(caption.split())).strip()
        text = text.removeprefix("<p>").removesuffix("</p>")
        inner += f"\n<figcaption>{text}</figcaption>"
    return f"<figure>\n{inner}\n</figure>"


def unwrap(markdown: str) -> str:
    """Join the wrapped lines of each paragraph and list item.

    Reason: some paste handlers keep source line breaks, which Medium
    shows as breaks inside a paragraph.
    """
    starts = ("- ", "* ", "#", "|", "!", "<")
    blocks = []
    for block in markdown.split("\n\n"):
        lines: list[str] = []
        for line in block.splitlines():
            if lines and not line.lstrip().startswith(starts):
                lines[-1] += " " + line.strip()
            else:
                lines.append(line)
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)


def render(markdown: str, image_root: str) -> str:
    """Markdown of the whole post to an HTML body.

    Args:
        markdown: The joined sections.
        image_root: Prefix that replaces ``..`` in image paths.

    Returns:
        HTML for the page body.
    """
    text = _FIGURE.sub(lambda m: _figure(m, image_root), unwrap(markdown))
    return mistune.html(text)


def build(repo: str, branch: str = "develop", folder: Path = MEDIUM
          ) -> dict[str, Path]:
    """Write ``post.html`` (GitHub images) and ``post_local.html``.

    Args:
        repo: GitHub ``owner/name`` serving the images; must be public.
        branch: Branch whose ``figures/post`` the images come from.
        folder: The ``medium`` folder.

    Returns:
        ``{"github": path, "local": path}``.
    """
    sections = [p.read_text(encoding="utf-8").strip()
                for p in section_files(folder)]
    markdown = "\n\n".join(sections) + "\n"
    title = markdown.splitlines()[0].lstrip("# ").strip()
    roots = {"github": f"{RAW}/{repo}/{branch}", "local": ".."}
    names = {"github": "post.html", "local": "post_local.html"}
    written = {}
    for key, root in roots.items():
        page = PAGE.format(title=html.escape(title),
                           body=render(markdown, root))
        path = folder / names[key]
        path.write_text(page, encoding="utf-8")
        written[key] = path
    return written


def main(argv: list[str] | None = None) -> int:
    """Build both HTML files and print their paths."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--branch", default="develop",
                        help="branch the GitHub image URLs point at")
    parser.add_argument("--repo", default=None,
                        help="GitHub owner/name (default: origin)")
    args = parser.parse_args(argv)
    repo = args.repo or origin_repo()
    for key, path in build(repo, args.branch).items():
        print(f"{key}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
