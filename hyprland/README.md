# Slate on Hyprland

The `slate-hyprland` package: the Slate desktop on the Hyprland compositor,
chosen at sign-in next to the Plasma one ("Slate (Hyprland)").

| Path | What it is |
|---|---|
| `session/slate-hyprland.desktop` | the sign-in screen's entry (`/usr/share/wayland-sessions`) |
| `session/slate-hyprland-session` | the session command: writes `~/.config/slate-hyprland/` and starts Hyprland |
| `session/slate-hyprland-start` | run once Hyprland is up: the shell, hypridle, the root prompt, autostart |
| `config/hyprland.conf` | Slate's Hyprland settings: keys, window rules, motion, blur |
| `config/hyprlock.conf`, `config/hypridle.conf` | the lock screen and when it comes up |
| `config/dms.conf` | the keys of an account that uses DankMaterialShell instead of the Slate shell (`slate-hyprland-config shell dms`) |
| `shell/` | `slate-hypr-shell`, the host of the Slate taskbar, Start, quick settings and toasts |
| `tools/slate-hypr-screenshot` | Win+Shift+S |

## How the shell works

Plasma's shell cannot run on Hyprland, but the Slate views can: the
taskbar row, Start, quick settings and the toast card know nothing of
Plasma (the applets wrap them). `slate-hypr-shell` loads those files from
the installed applets (`plasma/plasmoids/org.slate.*/contents/ui`, see
`shell/src/views.h`), puts them in layer-shell windows (LayerShellQt) and
feeds them from Hyprland:

- `shell/src/hyprland.*` talks to Hyprland's request and event sockets;
- `shell/qml/TaskController.qml` turns the window list into the model and
  controller the taskbar row expects;
- `shell/qml/hyprlogic.js` holds the decisions (rows, requests, Win+arrows);
- the keys in `hyprland.conf` reach the shell over D-Bus
  (`slate-hypr-shell --toggle start`, `--snap left`...).

So a change to the taskbar or Start shows on both desktops, and
`slate-hyprland` depends on the very same build of `slate-shell`.

## User settings

`~/.config/slate-hyprland/hyprland.conf` sources Slate's file, the keyboard
of the machine, then `user.conf`: a user's own lines go in `user.conf` and
win.

## Tests

`ctest` runs `tst_hyprlogic.qml`, the socket link against a stand-in
(`tst_hyprland.cpp`) and `test_session.py`, which parses the settings with
the Hyprland of the build (`Hyprland --verify-config`).

Hyprland needs a GPU, so pictures are taken another way:
`tests/preview.sh` runs the shell on sway's headless backend with
`tests/fake-hyprland.py` standing in for Hyprland's sockets.
