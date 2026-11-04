#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Render the corporate portal assets: a 1920x250 banner and a 139x39 logo.

The portal asks for exact pixel sizes, so both are shot at device scale
factor 1: a @2x or @3x image would be resized again by the portal. The
banner reuses the LinkedIn cover composition and copy; the logo is the
design system PNG fitted into the box, with and without the tagline.
"""

import shutil
import subprocess
import sys
from pathlib import Path

import render_banner

BUILD = Path(__file__).parent
OUT = BUILD.parent / "profile" / "assets" / "portal"

BANNER_SIZE = (1920, 250)
LOGO_SIZE = (139, 39)

# Source logo: 2674x1128, wordmark on rows 0-881, tagline from row 981
# (measured on the alpha channel of build/linkalab-logo-color.png).
LOGO_SOURCE_HEIGHT = 1128
WORDMARK_HEIGHT = 882

# 1px of air above and below, so antialiased edges are not clipped
# by the box; height is the binding side for both lockups.
LOGO_VISIBLE_HEIGHT = LOGO_SIZE[1] - 2

# "full" keeps the tagline under the wordmark, "wordmark" clips it away.
LOGO_LOCKUPS = {
    "full": LOGO_SOURCE_HEIGHT,
    "wordmark": WORDMARK_HEIGHT,
}

# Transparent for portals that place the logo on their own header colour,
# white for those that flatten transparency to black.
LOGO_BACKGROUNDS = {
    "transparent": "transparent",
    "white": "#FFFFFF",
}

# A shot takes seconds; one headless Chrome hung for over an hour on a
# 139x39 logo, so a stuck shot fails loudly instead of waiting forever.
SHOT_TIMEOUT_S = 90

REQUIRED_ASSETS = [
    "linkalab-logo-color.png",
    "space-grotesk-700.woff2",
    "manrope-400.woff2",
    "jetbrains-mono-500.woff2",
]


def find_missing_assets() -> list[str]:
    """Return the names of the design system assets missing from build/."""
    return [name for name in REQUIRED_ASSETS if not (BUILD / name).is_file()]


def logo_image_height(lockup: str) -> float:
    """Height of the source image so that `lockup` fills the visible window."""
    return LOGO_VISIBLE_HEIGHT * LOGO_SOURCE_HEIGHT / LOGO_LOCKUPS[lockup]


def shoot(*, chrome: str, page: Path, out: Path, size: tuple[int, int]) -> Path:
    """Screenshot `page` at `size` CSS pixels, scale factor 1, alpha preserved."""
    subprocess.run(
        [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--default-background-color=00000000",
            f"--window-size={size[0]},{size[1]}",
            f"--screenshot={out}",
            page.as_uri(),
        ],
        check=True,
        capture_output=True,
        timeout=SHOT_TIMEOUT_S,
    )
    return out


def render_portal_banner(*, lang: str, variant: str, template: str, chrome: str) -> Path:
    html = (
        template.replace("__BG__", render_banner.VARIANTS[variant])
        .replace("__EYEBROW__", render_banner.COPY[lang]["eyebrow"])
        .replace("__PAYOFF__", render_banner.COPY[lang]["payoff"])
    )
    name = f"portal-banner-{lang}-{variant}"
    page = BUILD / f"_{name}.html"
    page.write_text(html, encoding="utf-8")
    return shoot(chrome=chrome, page=page, out=OUT / f"{name}.png", size=BANNER_SIZE)


def render_portal_logo(*, lockup: str, background: str, template: str, chrome: str) -> Path:
    html = (
        template.replace("__BACKGROUND__", LOGO_BACKGROUNDS[background])
        .replace("__WINDOW__", str(LOGO_VISIBLE_HEIGHT))
        .replace("__IMAGE__", f"{logo_image_height(lockup):.3f}")
    )
    name = f"portal-logo-{lockup}-{background}"
    page = BUILD / f"_{name}.html"
    page.write_text(html, encoding="utf-8")
    return shoot(chrome=chrome, page=page, out=OUT / f"{name}.png", size=LOGO_SIZE)


def render_all(chrome: str) -> list[Path]:
    banner = (BUILD / "portal-banner.html.tpl").read_text(encoding="utf-8")
    logo = (BUILD / "portal-logo.html.tpl").read_text(encoding="utf-8")
    outputs = [
        render_portal_banner(lang=lang, variant=variant, template=banner, chrome=chrome)
        for lang in render_banner.COPY
        for variant in render_banner.VARIANTS
    ]
    outputs += [
        render_portal_logo(lockup=lockup, background=background, template=logo, chrome=chrome)
        for lockup in LOGO_LOCKUPS
        for background in LOGO_BACKGROUNDS
    ]
    return outputs


def main() -> int:
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if chrome is None:
        print("ERROR: no Chrome binary found", file=sys.stderr)
        return 1

    missing = find_missing_assets()
    if missing:
        print("ERROR: design system assets missing:", file=sys.stderr)
        for name in missing:
            print(f"  - build/{name}", file=sys.stderr)
        print(render_banner.DOVE_PRENDERLI, file=sys.stderr)
        return 1

    OUT.mkdir(parents=True, exist_ok=True)
    try:
        outputs = render_all(chrome)
    except subprocess.TimeoutExpired as err:
        print(f"ERROR: Chrome did not finish within {err.timeout}s: rerun", file=sys.stderr)
        return 1
    for out in outputs:
        print(f"{out.relative_to(BUILD.parent)}  {out.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
