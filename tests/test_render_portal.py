"""The portal asks for exact pixel sizes, unlike GitHub and LinkedIn.

The tests pin the requested sizes, the scale factor 1 that keeps them
exact, the logo geometry that clips the tagline, and the same asset
check that guards the other renderers.
"""

import pytest

import render_banner
import render_portal

BANNER_TEMPLATE = "<body style='background:__BG__'><p>__EYEBROW__</p><h1>__PAYOFF__</h1></body>"
LOGO_TEMPLATE = (
    "<body style='background:__BACKGROUND__'>"
    "<div style='height:__WINDOW__px'><img style='height:__IMAGE__px'></div></body>"
)


@pytest.fixture
def build(tmp_path, monkeypatch):
    """A complete `build/`: both templates and every asset present."""
    monkeypatch.setattr(render_portal, "BUILD", tmp_path)
    monkeypatch.setattr(render_portal, "OUT", tmp_path / "out")
    (tmp_path / "portal-banner.html.tpl").write_text(BANNER_TEMPLATE, encoding="utf-8")
    (tmp_path / "portal-logo.html.tpl").write_text(LOGO_TEMPLATE, encoding="utf-8")
    for name in render_portal.REQUIRED_ASSETS:
        (tmp_path / name).write_bytes(b"asset")
    return tmp_path


# --- asset check ----------------------------------------------------------


def test_find_missing_assets_reports_nothing_when_all_present(build):
    assert render_portal.find_missing_assets() == []


def test_find_missing_assets_lists_only_the_missing_ones(build):
    (build / "linkalab-logo-color.png").unlink()

    assert render_portal.find_missing_assets() == ["linkalab-logo-color.png"]


# --- logo geometry --------------------------------------------------------


def test_logo_visible_height_leaves_one_pixel_each_side():
    assert render_portal.LOGO_VISIBLE_HEIGHT == 37


def test_full_lockup_shows_the_whole_image():
    assert render_portal.logo_image_height("full") == pytest.approx(37)


def test_wordmark_lockup_pushes_the_tagline_below_the_window():
    image = render_portal.logo_image_height("wordmark")
    tagline_top = image * 981 / render_portal.LOGO_SOURCE_HEIGHT

    assert image == pytest.approx(37 * 1128 / 882)
    assert tagline_top > render_portal.LOGO_VISIBLE_HEIGHT


@pytest.mark.parametrize("lockup", ["full", "wordmark"])
def test_logo_width_fits_the_requested_box(lockup):
    width = render_portal.logo_image_height(lockup) * 2674 / render_portal.LOGO_SOURCE_HEIGHT

    assert width <= render_portal.LOGO_SIZE[0]


# --- banner ---------------------------------------------------------------


def test_banner_applies_variant_background_and_shared_copy(build, chrome):
    render_portal.render_portal_banner(
        lang="en", variant="dark", template=BANNER_TEMPLATE, chrome="chrome"
    )

    page = (build / "_portal-banner-en-dark.html").read_text(encoding="utf-8")
    assert render_banner.VARIANTS["dark"] in page
    assert render_banner.VARIANTS["light"] not in page
    assert render_banner.COPY["en"]["payoff"] in page
    assert "__" not in page


def test_banner_is_shot_at_the_exact_requested_size(build, chrome):
    out = render_portal.render_portal_banner(
        lang="it", variant="light", template=BANNER_TEMPLATE, chrome="chrome"
    )

    argv = chrome[0]
    assert out == build / "out" / "portal-banner-it-light.png"
    assert "--window-size=1920,250" in argv
    assert "--force-device-scale-factor=1" in argv


# --- logo -----------------------------------------------------------------


def test_transparent_logo_keeps_the_alpha_channel(build, chrome):
    render_portal.render_portal_logo(
        lockup="wordmark", background="transparent", template=LOGO_TEMPLATE, chrome="chrome"
    )

    page = (build / "_portal-logo-wordmark-transparent.html").read_text(encoding="utf-8")
    assert "background:transparent" in page
    assert "--default-background-color=00000000" in chrome[0]


def test_white_logo_fills_the_background(build, chrome):
    render_portal.render_portal_logo(
        lockup="full", background="white", template=LOGO_TEMPLATE, chrome="chrome"
    )

    page = (build / "_portal-logo-full-white.html").read_text(encoding="utf-8")
    assert "background:#FFFFFF" in page
    assert "height:37px" in page
    assert "__" not in page


def test_logo_is_shot_at_the_exact_requested_size(build, chrome):
    render_portal.render_portal_logo(
        lockup="full", background="transparent", template=LOGO_TEMPLATE, chrome="chrome"
    )

    argv = chrome[0]
    assert "--window-size=139,39" in argv
    assert "--force-device-scale-factor=1" in argv


# --- main -----------------------------------------------------------------


def test_main_stops_when_chrome_is_not_installed(senza_chrome, capsys):
    assert render_portal.main() == 1
    assert "no Chrome binary" in capsys.readouterr().err


def test_main_stops_before_rendering_when_an_asset_is_missing(build, chrome, capsys):
    (build / "manrope-400.woff2").unlink()

    assert render_portal.main() == 1
    assert chrome == []
    err = capsys.readouterr().err
    assert "build/manrope-400.woff2" in err
    assert "Design System" in err


def test_main_renders_four_banners_and_four_logos(build, chrome, capsys):
    assert render_portal.main() == 0

    produced = sorted(p.name for p in (build / "out").iterdir())
    assert produced == [
        "portal-banner-en-dark.png",
        "portal-banner-en-light.png",
        "portal-banner-it-dark.png",
        "portal-banner-it-light.png",
        "portal-logo-full-transparent.png",
        "portal-logo-full-white.png",
        "portal-logo-wordmark-transparent.png",
        "portal-logo-wordmark-white.png",
    ]
    lines = capsys.readouterr().out.strip().splitlines()
    assert len(lines) == 8


def test_main_reports_a_hung_chrome_instead_of_waiting(build, monkeypatch, capsys):
    import shutil
    import subprocess

    def hung(argv, **kwargs):
        raise subprocess.TimeoutExpired(argv, kwargs["timeout"])

    monkeypatch.setattr(shutil, "which", lambda name: "/usr/bin/chrome")
    monkeypatch.setattr(subprocess, "run", hung)

    assert render_portal.main() == 1
    assert f"within {render_portal.SHOT_TIMEOUT_S}s" in capsys.readouterr().err
