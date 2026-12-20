"""The first-run welcome of the two sessions.

    python3 -m pytest -q tests/standard/test_welcome.py

Slate's session shows Slate's welcome (slate-first-run) and never KDE's
Welcome Center. KDE Plasma (standard) is the opposite: no Slate welcome,
KDE's own Welcome Center once, dressed in Slate's logo and links, with no
page that leads to Slate Settings.
"""
import configparser
import os
import pathlib
import re
import subprocess

TOP = pathlib.Path(__file__).resolve().parents[2]
TOOL = TOP / "session/standard/slate-desktop-profile"
BRAND = TOP / "session/standard/plasma-welcome"
INTRO = BRAND / "intro-customization.desktop"
PAGE = BRAND / "extra-pages/10-slate.qml"


def ini(path):
    cp = configparser.ConfigParser(interpolation=None, strict=False)
    cp.optionxform = str
    cp.read(path)
    return cp


def make_view(tmp_path, owners):
    xdg = tmp_path / "xdg"
    (xdg / "autostart").mkdir(parents=True)
    (xdg / "autostart/slate-first-run.desktop").write_text("[Desktop Entry]\nExec=slate-first-run\n")
    (xdg / "autostart/other.desktop").write_text("[Desktop Entry]\nExec=other\n")
    (xdg / "kded5rc").write_text((TOP / "config/kded5rc").read_text())
    bindir = tmp_path / "bin"
    bindir.mkdir()
    dq = bindir / "dpkg-query"
    dq.write_text("#!/bin/sh\n" + "".join(
        f'case " $* " in *" {pkg} "*) echo {xdg}/autostart/slate-first-run.desktop;; esac\n'
        for pkg in owners))
    dq.chmod(0o755)
    out = tmp_path / "run/slate-standard-xdg"
    out.parent.mkdir()
    env = {"PATH": f"{bindir}:{os.environ['PATH']}", "SLATE_XDG_DIR": str(xdg)}
    r = subprocess.run(["sh", str(TOOL), "mirror", str(out)], env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return out


def test_standard_session_does_not_see_the_slate_first_run_autostart(tmp_path):
    view = make_view(tmp_path, ["slate-first-run"])
    assert not (view / "autostart/slate-first-run.desktop").exists()
    assert (view / "autostart/other.desktop").exists()


def test_first_run_unit_is_skipped_by_systemd_in_the_standard_session():
    # systemd's autostart generator reads the real /etc/xdg, so the mirror
    # cannot hide the unit: the unit carries the condition
    inst = (TOP / "debian/slate-plasma-standard.install").read_text()
    line = [x for x in inst.splitlines() if x.startswith("session/standard/slate-first-run-not-in-standard.conf ")]
    assert line and line[0].endswith(r"usr/lib/systemd/user/app-slate\x2dfirst\x2drun@autostart.service.d")
    cond = ini(TOP / "session/standard/slate-first-run-not-in-standard.conf")
    assert cond["Unit"]["ConditionEnvironment"] == "!SLATE_PROFILE=standard"


def test_slates_own_kded_never_starts_the_welcome_center():
    cp = ini(TOP / "config/kded5rc")
    # the module is kded_plasma-welcome in Plasma 6.3 and kded_plasma_welcome from 6.6 on
    assert cp["Module-kded_plasma-welcome"]["autoload"] == "false"
    assert cp["Module-kded_plasma_welcome"]["autoload"] == "false"
    assert cp["Module-donationmessage"]["autoload"] == "false"


def test_standard_view_lets_the_welcome_center_start_and_keeps_the_rest_quiet(tmp_path):
    view = make_view(tmp_path, [])
    cp = ini(view / "kded5rc")
    assert "Module-kded_plasma-welcome" not in cp
    assert "Module-kded_plasma_welcome" not in cp
    assert cp["Module-donationmessage"]["autoload"] == "false"


def test_slates_menu_hides_the_welcome_center():
    assert '"org.kde.plasma-welcome.desktop"' in (TOP / "shell/menus/gen-menu.py").read_text()


def test_intro_is_slates():
    d = ini(INTRO)["Desktop Entry"]
    assert "Slate" in d["Name"]
    assert d["Url"] == "https://slateinside.com"
    assert d["Icon"].startswith("file:/usr/share/slate/")
    assert (TOP / "assets/logo" / pathlib.Path(d["Icon"]).name).is_file()
    assert d["Comment"]


def test_page_links_to_the_site_and_discord():
    q = PAGE.read_text()
    for url in ("https://slateinside.com", "https://www.slateinside.com/discord"):
        assert url in q
    # Slate Community is not open yet (2026-12-20): no link until it is
    assert "community.slateinside.com" not in q
    assert "#666B77" in q


def test_page_has_no_slate_settings_page():
    text = PAGE.read_text()
    for word in ("slate-settings", "org.slate.settings", "slate settings"):
        assert word not in text.lower()
    for m in re.finditer(r'openSystemSettings\("([^"]+)"', text):
        assert m.group(1).startswith("kcm_")


def test_branding_ships_in_the_standard_package():
    inst = (TOP / "debian/slate-plasma-standard.install").read_text()
    assert "session/standard/plasma-welcome/intro-customization.desktop usr/share/plasma/plasma-welcome" in inst
    assert "session/standard/plasma-welcome/extra-pages/10-slate.qml usr/share/plasma/plasma-welcome/extra-pages" in inst
    block = (TOP / "debian/control").read_text().split("Package: slate-plasma-standard")[1].split("\nPackage:")[0]
    assert "plasma-welcome" in block.split("Description:")[0]
