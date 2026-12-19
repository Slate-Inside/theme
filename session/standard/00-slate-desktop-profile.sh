# Slate's Plasma after KDE Plasma (standard): this account's Slate taskbar,
# colours and shortcuts come back before Plasma reads a file. Sourced by
# every Plasma session from /etc/xdg; the standard one never sees it (its
# /etc/xdg leaves Slate's look out) and has switched the files itself.
if [ "${SLATE_PROFILE:-}" != standard ]; then
    "${SLATE_DESKTOP_PROFILE:-/usr/libexec/slate-desktop-profile}" use slate > /dev/null 2>&1
    # a value left in the user manager by a standard session goes too
    export SLATE_PROFILE=slate
fi
