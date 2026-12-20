#!/bin/sh
# Once per account after the update: pin Slate Community right after Slate
# Settings on the taskbar when the user has a custom [Taskbar] Pinned list
# in ~/.config/slateshellrc. Accounts without a user override inherit the
# updated /etc/xdg/slateshellrc default automatically. If Slate Community is
# already pinned, nothing is changed.
set -eu
set -f

# SlateOS: Slate Community is still being built. Pin it only once its app is
# installed (the default pin list leaves it out until then).
[ -e "${SLATE_COMMUNITY_DESKTOP:-/usr/share/applications/slate-community.desktop}" ] || exit 0

config_dir="${XDG_CONFIG_HOME:-$HOME/.config}"
file="$config_dir/slateshellrc"
[ -f "$file" ] || exit 0

current=$(kreadconfig6 --file "$file" --group Taskbar --key Pinned --default __unset__)
[ "$current" = "__unset__" ] && exit 0

community="slate-community.desktop"
settings="org.slate.settings.desktop"

out=""
found_community=0
inserted=0
old_ifs=$IFS
IFS=,
for raw in $current; do
    item=$(printf '%s' "$raw" | sed 's/^[[:space:]]*//;s/[[:space:]]*$//')
    [ -n "$item" ] || continue
    if [ "$item" = "$community" ]; then
        found_community=1
    fi
    out="${out:+$out,}$item"
    if [ "$item" = "$settings" ] && [ "$inserted" -eq 0 ]; then
        out="$out,$community"
        inserted=1
    fi
done
IFS=$old_ifs

[ "$found_community" -eq 1 ] && exit 0

if [ "$inserted" -eq 0 ]; then
    out="${out:+$out,}$community"
fi

kwriteconfig6 --file slateshellrc --group Taskbar --key Pinned --notify "$out"
