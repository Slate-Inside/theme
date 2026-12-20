# SlateOS theme

> **SlateOS is a fork of [Raye Linux](https://github.com/Raye-Linux) 2.0.** This repository comes from [Raye-Linux/theme](https://github.com/Raye-Linux/theme), renamed and restyled for SlateOS (grey accent, SlateOS logo). Raye Linux's copyright notices and licences are kept as they were; SlateOS's own changes are under the same licences.

How SlateOS looks: the night colours with a slate grey accent, the Inter
font, the wallpaper, the SlateOS logo as the Start button, the taskbar, the
sign-in and lock screens, the boot screen and the sounds.

- `art/` draws the eye and renders every picture (`python3 art/render.py`,
  needs Pillow and Inter); the results are committed under `assets/`
- `lookandfeel/`, `desktoptheme/`, `colors/`, `icons/` the Plasma look
- `shell/` the taskbar, Start menu and quick settings
- `sddm/`, `signin/`, `lockscreen/` sign-in and lock screens
- `plymouth/`, `grub/` the boot screens
- `style/` the window style

## Build and test

    dpkg-buildpackage -b -us -uc     # builds every part and runs all the tests
    python3 -m pytest tests/ art/    # only the Python tests, nothing to build

## License

GPL-3.0-or-later (`LICENSE`). Some files carry GPL-2.0-or-later or MIT,
as `debian/copyright` lists.

## Links

- Website: https://slateinside.com
- Discord: https://www.slateinside.com/discord (questions, bug reports, news)
