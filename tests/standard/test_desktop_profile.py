"""session/standard: the standard KDE Plasma next to Slate's, on one account.

    python3 -m pytest -q tests/standard

A switch moves the files that make one version's desktop into its own set
and brings the other one's back; a switch cut short at any step is finished
by the next sign-in; the standard version reads /etc/xdg without Slate's
look; and the session starts Plasma whatever fails.
"""
import os
import pathlib
import subprocess

import pytest

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE.parent.parent / "session" / "standard"
TOOL = SRC / "slate-desktop-profile"
LAUNCHER = SRC / "slate-plasma-standard-session"
ENV_SCRIPT = SRC / "00-slate-desktop-profile.sh"
DEFAULTS = SRC / "slate-standard-defaults"
FILE_MANAGER = SRC / "slate-file-manager"

SLATE_FILES = {
    "kdeglobals": "[KDE]\nLookAndFeelPackage=org.slate.night.desktop\n",
    "plasma-org.kde.plasma.desktop-appletsrc": "[Containments][1]\nplugin=org.slate.panel\n",
    "kglobalshortcutsrc": "[slate]\nrun=Meta+R\n",
    "gtk-3.0/settings.ini": "[Settings]\ngtk-theme-name=Breeze\n",
    "kdedefaults/package": "org.slate.night.desktop\n",
}
SHARED = {"plasma-localerc": "[Formats]\nLANG=fr_CA.UTF-8\n", "gtk-3.0/bookmarks": "file:///home\n"}


def write(root, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def read(root, names):
    return {n: (root / n).read_text() for n in names if (root / n).exists()}


@pytest.fixture
def home(tmp_path):
    h = tmp_path / "home"
    (h / ".config").mkdir(parents=True)
    write(h / ".config", {**SLATE_FILES, **SHARED})
    updates = tmp_path / "updates"
    updates.mkdir()
    (updates / "slate_taskbar_menu.js").write_text("// slate\n")
    (updates / "kde_own.js").write_text("// kde\n")
    loginctl = tmp_path / "loginctl"
    loginctl.write_text("#!/bin/sh\ncat \"$SLATE_TEST_SESSIONS\" 2>/dev/null\n")
    loginctl.chmod(0o755)
    return h


def env_of(home, **extra):
    env = {
        "PATH": os.environ["PATH"],
        "HOME": str(home),
        "SLATE_LOGINCTL": str(home.parent / "loginctl"),
        "SLATE_SHELL_UPDATES": str(home.parent / "updates"),
        "XDG_SESSION_ID": "5",
        "SLATE_TEST_UID": "1000",
        "SLATE_KBUILDSYCOCA": "/nonexistent/kbuildsycoca6",
    }
    env.update(extra)
    return env


def use(home, version, **extra):
    return subprocess.run(["sh", str(TOOL), "use", version], env=env_of(home, **extra),
                          capture_output=True, text=True)


def store(home):
    return home / ".local/share/slate/desktops"


def test_first_switch_sets_slate_aside_and_starts_from_kde_defaults(home):
    assert use(home, "standard").returncode == 0
    cfg = home / ".config"
    assert read(store(home) / "slate", SLATE_FILES) == SLATE_FILES
    assert read(cfg, SLATE_FILES) == {}
    assert read(cfg, SHARED) == SHARED
    assert (store(home) / "current").read_text() == "standard\n"
    assert not (store(home) / "switching").exists()


def test_round_trip_gives_each_version_its_own_files_back(home):
    cfg = home / ".config"
    use(home, "standard")
    write(cfg, {"kdeglobals": "[General]\nColorScheme=BreezeLight\n"})
    assert use(home, "slate").returncode == 0
    assert read(cfg, SLATE_FILES) == SLATE_FILES
    assert "ColorScheme=BreezeLight" in (store(home) / "standard/kdeglobals").read_text()
    assert use(home, "standard").returncode == 0
    assert "ColorScheme=BreezeLight" in (cfg / "kdeglobals").read_text()
    assert read(store(home) / "slate", SLATE_FILES) == SLATE_FILES
    assert read(cfg, SHARED) == SHARED


def test_window_state_in_the_state_folder_is_kept_per_version_too(home):
    state = home / ".local/state"
    state.mkdir(parents=True)
    (state / "dolphinstaterc").write_text("[State]\nState=slate-files\n")
    use(home, "standard")
    assert not (state / "dolphinstaterc").exists()
    (state / "dolphinstaterc").write_text("[State]\nState=kde\n")
    use(home, "slate")
    assert (state / "dolphinstaterc").read_text() == "[State]\nState=slate-files\n"
    use(home, "standard")
    assert (state / "dolphinstaterc").read_text() == "[State]\nState=kde\n"


def test_same_version_twice_moves_nothing(home):
    use(home, "slate")
    assert read(home / ".config", SLATE_FILES) == SLATE_FILES
    assert not (store(home) / "slate").exists()


def test_standard_records_slates_plasma_updates_as_run_and_keeps_the_rest(home):
    cfg = home / ".config"
    use(home, "standard")
    rc = (cfg / "plasmashellrc").read_text()
    assert "slate_taskbar_menu.js" in rc and "kde_own.js" not in rc
    (cfg / "plasmashellrc").write_text("[Updates]\nperformed=/x/kde_own.js\n\n[PlasmaViews]\nfoo=1\n")
    use(home, "standard")
    rc = (cfg / "plasmashellrc").read_text()
    assert rc.count("slate_taskbar_menu.js") == 1
    assert "performed=/x/kde_own.js," in rc and "[PlasmaViews]\nfoo=1" in rc
    use(home, "standard")
    assert (cfg / "plasmashellrc").read_text() == rc


@pytest.mark.parametrize("phase", ["save", "commit", "restore"])
def test_a_switch_cut_short_is_finished_at_the_next_sign_in(home, phase):
    cfg, st = home / ".config", store(home)
    old_standard = {"kdeglobals": "[General]\nColorScheme=BreezeLight\n"}
    write(st / "standard", old_standard)
    (st / "current").write_text("slate\n")
    if phase in ("save", "commit"):
        # half of Slate's files had left when the power went
        (st / "slate.new").mkdir()
        (cfg / "kglobalshortcutsrc").rename(st / "slate.new/kglobalshortcutsrc")
    if phase == "commit":
        for name in SLATE_FILES:
            src = cfg / name
            if src.exists():
                dst = st / "slate.new" / name
                dst.parent.mkdir(parents=True, exist_ok=True)
                src.rename(dst)
        (st / "slate.old").mkdir()
    if phase == "restore":
        write(st / "slate", SLATE_FILES)
        for name in SLATE_FILES:
            (cfg / name).unlink()
    (st / "switching").write_text(f"slate standard {phase}\n")
    assert use(home, "standard").returncode == 0
    assert read(st / "slate", SLATE_FILES) == SLATE_FILES
    assert (cfg / "kdeglobals").read_text() == old_standard["kdeglobals"]
    assert not (st / "switching").exists() and not (st / "slate.new").exists() and not (st / "slate.old").exists()
    assert (st / "current").read_text() == "standard\n"


def test_never_while_another_session_of_the_account_is_open(home, tmp_path):
    sessions = tmp_path / "sessions"
    uid = 1000
    sessions.write_text(f"5 {uid} me seat0\n7 {uid} me seat0\n")
    loginctl = home.parent / "loginctl"
    loginctl.write_text("#!/bin/sh\nif [ \"$1\" = list-sessions ]; then cat \"$SLATE_TEST_SESSIONS\";"
                        " else printf 'Type=wayland\\nState=active\\n'; fi\n")
    r = use(home, "standard", SLATE_TEST_SESSIONS=str(sessions))
    assert r.returncode == 3
    assert read(home / ".config", SLATE_FILES) == SLATE_FILES
    # a session that is closing (the switch now of Settings) does not count
    loginctl.write_text("#!/bin/sh\nif [ \"$1\" = list-sessions ]; then cat \"$SLATE_TEST_SESSIONS\";"
                        " else printf 'Type=wayland\\nState=closing\\n'; fi\n")
    assert use(home, "standard", SLATE_TEST_SESSIONS=str(sessions)).returncode == 0


def test_an_unknown_journal_is_left_alone(home):
    st = store(home)
    st.mkdir(parents=True)
    (st / "switching").write_text("slate hyprland save\n")
    assert use(home, "standard").returncode == 1
    assert read(home / ".config", SLATE_FILES) == SLATE_FILES
    assert (st / "switching").exists()


def test_mirror_hides_slates_look_and_keeps_the_rest(tmp_path):
    xdg = tmp_path / "xdg"
    write(xdg, {
        "kdeglobals": "slate", "kded5rc": "slate", "powerdevilrc": "slate", "kwinrc": "slate",
        "autostart/slate-tray-defaults.desktop": "slate", "autostart/org.kde.kdeconnect.daemon.desktop": "base",
        "autostart/other.desktop": "other", "menus/plasma-applications.menu": "kde",
        "menus/slate-applications.menu": "slate", "plasma-workspace/env/slate-menu.sh": "slate",
        "plasma-workspace/env/00-slate-desktop-profile.sh": "slate", "user-dirs.defaults": "base",
        "xdg-desktop-portal/kde-portals.conf": "other",
    })
    look = tmp_path / "look"
    look.write_text("\n".join(["autostart", "kdeglobals", "kded5rc", "powerdevilrc", "kwinrc",
                               "autostart/slate-tray-defaults.desktop", "menus/slate-applications.menu",
                               "plasma-workspace/env/slate-menu.sh",
                               "plasma-workspace/env/00-slate-desktop-profile.sh"]) + "\n")
    out = tmp_path / "run/slate-standard-xdg"
    out.parent.mkdir()
    out.mkdir()
    (out / "stale").write_text("old")
    env = {"PATH": os.environ["PATH"], "SLATE_XDG_DIR": str(xdg), "SLATE_LOOK_FILES": str(look)}
    r = subprocess.run(["sh", str(TOOL), "mirror", str(out)], env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    seen = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file() or p.is_symlink())
    assert seen == ["autostart/org.kde.kdeconnect.daemon.desktop", "autostart/other.desktop", "kded5rc",
                    "menus/plasma-applications.menu", "menus/slate-applications.menu", "powerdevilrc",
                    "user-dirs.defaults", "xdg-desktop-portal"]
    assert (out / "menus/slate-applications.menu").read_text() == "kde"
    assert (out / "xdg-desktop-portal").is_symlink()
    assert not (tmp_path / "run/slate-standard-xdg.old").exists()


def run_launcher(tmp_path, use_code):
    tool = tmp_path / "tool"
    tool.write_text(f"#!/bin/sh\n[ \"$1\" = use ] && exit {use_code}\nmkdir -p \"$2\"\n")
    tool.chmod(0o755)
    start = tmp_path / "start"
    start.write_text("#!/bin/sh\necho \"profile=${SLATE_PROFILE:-} dirs=${XDG_CONFIG_DIRS:-}\"\n"
                     "echo \"data=${XDG_DATA_DIRS:-}\"\n"
                     "echo \"path=${PATH%%:*}\"\n")
    start.chmod(0o755)
    env = {"PATH": os.environ["PATH"], "SLATE_DESKTOP_PROFILE": str(tool), "SLATE_STARTPLASMA": str(start),
           "XDG_RUNTIME_DIR": str(tmp_path), "XDG_CONFIG_DIRS": "/opt/xdg:/etc/xdg",
           "XDG_DATA_DIRS": "/usr/share", "SLATE_KDE_DOLPHIN_BIN": str(tmp_path)}
    return subprocess.run(["sh", str(LAUNCHER)], env=env, capture_output=True, text=True)


def test_the_session_reads_the_view_instead_of_etc_xdg(tmp_path):
    r = run_launcher(tmp_path, 0)
    assert r.returncode == 0
    assert r.stdout.splitlines() == [f"profile=standard dirs=/opt/xdg:{tmp_path}/slate-standard-xdg",
                                     f"data={tmp_path}/slate-standard-data:/usr/share", f"path={tmp_path}"]


def test_plasma_starts_even_when_the_switch_fails(tmp_path):
    r = run_launcher(tmp_path, 1)
    assert r.returncode == 0
    assert r.stdout.splitlines()[:2] == ["profile= dirs=/opt/xdg:/etc/xdg", "data=/usr/share"]
    assert r.stdout.splitlines()[2] != f"path={tmp_path}"


@pytest.mark.parametrize("profile,called", [("", True), ("slate", True), ("standard", False)])
def test_slates_session_takes_its_files_back(tmp_path, profile, called):
    log = tmp_path / "log"
    tool = tmp_path / "tool"
    tool.write_text(f"#!/bin/sh\necho \"$*\" >> {log}\n")
    tool.chmod(0o755)
    env = {"PATH": os.environ["PATH"], "SLATE_DESKTOP_PROFILE": str(tool), "SLATE_PROFILE": profile}
    r = subprocess.run(["sh", "-c", f". {ENV_SCRIPT}; echo \"$SLATE_PROFILE\""], env=env,
                       capture_output=True, text=True)
    assert r.returncode == 0
    assert (log.exists() and log.read_text() == "use slate\n") == called
    assert r.stdout.strip() == ("standard" if profile == "standard" else "slate")


def test_a_switch_builds_the_app_menu_again_and_only_then(home):
    log = home.parent / "sycoca.log"
    fake = home.parent / "kbuildsycoca6"
    fake.write_text(f"#!/bin/sh\necho \"$XDG_MENU_PREFIX $*\" >> {log}\n")
    fake.chmod(0o755)
    use(home, "standard", SLATE_KBUILDSYCOCA=str(fake))
    assert log.read_text() == "slate- --noincremental\n"
    use(home, "standard", SLATE_KBUILDSYCOCA=str(fake))
    assert log.read_text() == "slate- --noincremental\n"
    use(home, "slate", SLATE_KBUILDSYCOCA=str(fake))
    assert log.read_text().count("--noincremental") == 2


def run_defaults(tmp_path, profile="standard", answers=0):
    log = tmp_path / "qdbus.log"
    qdbus = tmp_path / "qdbus"
    qdbus.write_text(f"#!/bin/sh\nprintf '%s\\n' \"$3\" >> {log}\n"
                     f"[ $(grep -c evaluateScript {log}) -gt {answers} ]\n")
    qdbus.chmod(0o755)
    colours = tmp_path / "colours"
    colours.write_text(f"#!/bin/sh\nprintf 'colours %s\\n' \"$1\" >> {log}\n")
    colours.chmod(0o755)
    env = {"PATH": os.environ["PATH"], "HOME": str(tmp_path), "SLATE_PROFILE": profile,
           "SLATE_QDBUS": str(qdbus), "SLATE_APPLY_COLOURS": str(colours), "SLATE_TRIES": "3", "SLATE_WAIT": "0"}
    r = subprocess.run(["sh", str(DEFAULTS)], env=env, capture_output=True, text=True)
    return r, (log.read_text() if log.exists() else "")


def test_standard_gets_slates_logo_wallpaper_and_working_pins_once(tmp_path):
    (tmp_path / ".config").mkdir()
    r, log = run_defaults(tmp_path, answers=1)
    assert r.returncode == 0
    assert log.count("evaluateScript") == 2
    # Slate's black and violet, once Plasma has answered
    assert log.endswith("colours SlateNight\n")
    assert (tmp_path / ".config/slate-standard-defaults").exists()
    r, log = run_defaults(tmp_path)
    assert log.count("evaluateScript") == 2
    script = DEFAULTS.read_text()
    for what in ("/usr/share/slate/slate-logo.png", "/usr/share/wallpapers/Slate/",
                 "kdesystemsettings.desktop", "org.slate.store.desktop"):
        assert what in script


def test_slates_own_plasma_is_never_touched(tmp_path):
    (tmp_path / ".config").mkdir()
    r, log = run_defaults(tmp_path, profile="slate")
    assert r.returncode == 0 and log == ""
    assert not (tmp_path / ".config/slate-standard-defaults").exists()


def test_a_plasma_that_never_answers_leaves_no_mark(tmp_path):
    (tmp_path / ".config").mkdir()
    r, log = run_defaults(tmp_path, answers=99)
    assert r.returncode == 1
    assert "colours" not in log
    assert not (tmp_path / ".config/slate-standard-defaults").exists()


@pytest.mark.parametrize("program", [TOOL, LAUNCHER, DEFAULTS, FILE_MANAGER])
def test_the_programs_ship_executable(program):
    # the session runs them directly: one shipped without its x bit sent
    # every standard sign-in back to Slate's Plasma without a word
    assert os.access(program, os.X_OK), program.name


@pytest.mark.parametrize("profile,opened", [("standard", "kde"), ("slate", "files"), ("", "files")])
def test_show_in_folder_opens_kdes_dolphin_only_in_standard(tmp_path, profile, opened):
    for name in ("kde", "files"):
        prog = tmp_path / name
        prog.write_text(f"#!/bin/sh\necho {name} \"$@\"\n")
        prog.chmod(0o755)
    env = {"PATH": os.environ["PATH"], "SLATE_PROFILE": profile,
           "SLATE_KDE_DOLPHIN": str(tmp_path / "kde"), "SLATE_FILES": str(tmp_path / "files")}
    r = subprocess.run(["sh", str(FILE_MANAGER), "--daemon"], env=env, capture_output=True, text=True)
    assert r.stdout.strip() == f"{opened} --daemon"


def test_show_in_folder_falls_back_to_slate_files_without_kdes_dolphin(tmp_path):
    files = tmp_path / "files"
    files.write_text("#!/bin/sh\necho files\n")
    files.chmod(0o755)
    env = {"PATH": os.environ["PATH"], "SLATE_PROFILE": "standard",
           "SLATE_KDE_DOLPHIN": str(tmp_path / "missing"), "SLATE_FILES": str(files)}
    r = subprocess.run(["sh", str(FILE_MANAGER)], env=env, capture_output=True, text=True)
    assert r.stdout.strip() == "files"


def test_the_standard_data_view_shows_kdes_own(tmp_path):
    apps, pkg, osd = tmp_path / "apps", tmp_path / "shells/org.kde.plasma.desktop", tmp_path / "osd"
    write(apps, {
        "org.slate.settings.desktop": "[Desktop Entry]\nName=Settings\n",
        "org.slate.taskmanager.desktop": "[Desktop Entry]\nName=Task Manager\n",
        "org.slate.store.desktop": "[Desktop Entry]\nName=Store\n",
        "org.slate.store.install.desktop": "[Desktop Entry]\nNoDisplay=true\n",
        "org.slate.files.openwith.desktop": "[Desktop Entry]\nName=Choose an app\nNoDisplay=true\n",
        "slate-community.desktop": "[Desktop Entry]\nName=Slate Community\n",
        "slate-first-run.desktop": "[Desktop Entry]\nName=Welcome\n",
        "org.kde.plasmashell.desktop": "[Desktop Entry]\nName=Slate\nName[fr]=Slate\nIcon=slate-eye\nExec=plasmashell\n",
    })
    write(pkg, {"metadata.json": "{}", "contents/layout.js": "slate",
                "contents/lockscreen/LockScreen.qml": "slate", "contents/lockscreen/LockScreen.qml.plasma": "kde",
                "contents/lockscreen/config.xml": "slate", "contents/lockscreen/config.xml.plasma": "kde"})
    write(osd, {"Osd.qml": "slate", "Osd.qml.plasma": "kde", "qmldir": "slate", "qmldir.plasma": "kde", "Other.qml": "same"})
    runners = tmp_path / "runners"
    write(runners, {"org.slate.settings.runner.desktop": "[Desktop Entry]\nName=Settings\nX-KDE-PluginInfo-EnabledByDefault=true\n",
                    "org.slate.store.runner.desktop": "[Desktop Entry]\nName=Store\n"})
    kde_settings = tmp_path / "kde-systemsettings.desktop"
    kde_settings.write_text("[Desktop Entry]\nName=System Settings\n")
    out = tmp_path / "run/slate-standard-data"
    env = {"PATH": os.environ["PATH"], "SLATE_APPS_DIR": str(apps), "SLATE_SHELL_PACKAGE": str(pkg),
           "SLATE_OSD_DIR": str(osd), "SLATE_KDE_SETTINGS_ENTRY": str(kde_settings),
           "SLATE_KDE_DOLPHIN_ENTRY": str(tmp_path / "missing"), "SLATE_RUNNERS_DIR": str(runners)}
    r = subprocess.run(["sh", str(TOOL), "data", str(out)], env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    hidden = sorted(f.name for f in (out / "applications").iterdir() if "NoDisplay=true" in f.read_text()
                    and "Hidden" not in f.read_text())
    assert hidden == ["org.slate.settings.desktop", "org.slate.taskmanager.desktop", "slate-first-run.desktop"]
    # whole entries: one with no Exec would be skipped, and Slate's shown instead
    assert "Name=Settings" in (out / "applications/org.slate.settings.desktop").read_text()
    runner = (out / "krunner/dbusplugins/org.slate.settings.runner.desktop").read_text()
    assert "X-KDE-PluginInfo-EnabledByDefault=false" in runner and "=true" not in runner
    assert not (out / "krunner/dbusplugins/org.slate.store.runner.desktop").exists()
    shell = (out / "applications/org.kde.plasmashell.desktop").read_text()
    assert "Name=Plasma\n" in shell and "Name[fr]" not in shell and "Icon=plasma\n" in shell
    assert (out / "applications/systemsettings.desktop").read_text() == "[Desktop Entry]\nName=System Settings\n"
    assert not (out / "applications/org.kde.dolphin.desktop").exists()
    lock = out / "plasma/shells/org.kde.plasma.desktop"
    assert (lock / "contents/lockscreen/LockScreen.qml").read_text() == "kde"
    assert (lock / "contents/lockscreen/config.xml").read_text() == "kde"
    assert (lock / "contents/layout.js").read_text() == "slate"
    assert (lock / "metadata.json").exists()
    assert not (lock / "contents/lockscreen/LockScreen.qml.plasma").exists()
    # KPackage refuses links that lead out of the package: real files only
    assert not [f for f in out.rglob("*") if f.is_symlink() and "applications" not in str(f)]
    q = out / "qml/org/kde/plasma/workspace/osd"
    assert [(q / n).read_text() for n in ("Osd.qml", "qmldir", "Other.qml")] == ["kde", "kde", "same"]
