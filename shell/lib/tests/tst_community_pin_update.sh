#!/bin/sh
# slate-taskbar-community-pin.sh: inserts slate-community.desktop right after
# org.slate.settings.desktop for existing users with a custom [Taskbar] Pinned,
# appends when Settings is absent, leaves accounts without a Pinned override
# alone so they inherit /etc/xdg/slateshellrc, and never duplicates it.
#   tst_community_pin_update.sh <path to slate-taskbar-community-pin.sh>
set -eu
script=$1
command -v kreadconfig6 >/dev/null && command -v kwriteconfig6 >/dev/null || exit 77
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
export XDG_CONFIG_HOME="$dir"
file="$dir/slateshellrc"
fail() { echo "FAIL: $1"; [ -f "$file" ] && cat "$file"; exit 1; }
read_pinned() { kreadconfig6 --file "$file" --group Taskbar --key Pinned --default __unset__; }

# 0. Slate Community not installed: pins nothing
export SLATE_COMMUNITY_DESKTOP="$dir/slate-community.desktop"
printf '[Taskbar]\nPinned=org.kde.dolphin.desktop,org.slate.settings.desktop\n' > "$file"
sh "$script"
[ "$(read_pinned)" = "org.kde.dolphin.desktop,org.slate.settings.desktop" ] || fail "pinned Slate Community while it is not installed"
rm -f "$file"
: > "$SLATE_COMMUNITY_DESKTOP"

# 1. No user slateshellrc: do not create one (inherits /etc/xdg/slateshellrc)
sh "$script"
[ ! -e "$file" ] || fail "created slateshellrc when none existed"

# 2. User slateshellrc without [Taskbar] Pinned: leave untouched
printf '[Appearance]\nLook=windows10\n' > "$file"
sh "$script"
[ "$(read_pinned)" = "__unset__" ] || fail "added Pinned when user had no override"

# 3. Existing default pins: Slate Community goes right after Settings
printf '[Taskbar]\nPinned=org.kde.dolphin.desktop,firefox.desktop,org.slate.store.desktop,org.slate.settings.desktop\n' > "$file"
sh "$script"
want="org.kde.dolphin.desktop,firefox.desktop,org.slate.store.desktop,org.slate.settings.desktop,slate-community.desktop"
[ "$(read_pinned)" = "$want" ] || fail "expected $want, got $(read_pinned)"

# 4. Customized pins with extra apps after Settings: insert right after Settings
printf '[Taskbar]\nPinned=org.kde.dolphin.desktop,org.slate.settings.desktop,steam.desktop\n' > "$file"
sh "$script"
want="org.kde.dolphin.desktop,org.slate.settings.desktop,slate-community.desktop,steam.desktop"
[ "$(read_pinned)" = "$want" ] || fail "expected $want, got $(read_pinned)"

# 5. Idempotent: running again does not duplicate or move Slate Community
sh "$script"
[ "$(read_pinned)" = "$want" ] || fail "second run changed pins to $(read_pinned)"

# 6. User already pinned Slate Community elsewhere: keep their position
printf '[Taskbar]\nPinned=slate-community.desktop,org.kde.dolphin.desktop,org.slate.settings.desktop\n' > "$file"
sh "$script"
want="slate-community.desktop,org.kde.dolphin.desktop,org.slate.settings.desktop"
[ "$(read_pinned)" = "$want" ] || fail "moved existing slate-community pin to $(read_pinned)"

# 7. Settings not pinned: append Slate Community at the end
printf '[Taskbar]\nPinned=org.kde.dolphin.desktop,firefox.desktop\n' > "$file"
sh "$script"
want="org.kde.dolphin.desktop,firefox.desktop,slate-community.desktop"
[ "$(read_pinned)" = "$want" ] || fail "expected $want, got $(read_pinned)"

# 8. Explicitly empty Pinned=: add Slate Community once
printf '[Taskbar]\nPinned=\n' > "$file"
sh "$script"
[ "$(read_pinned)" = "slate-community.desktop" ] || fail "expected slate-community.desktop, got $(read_pinned)"

echo PASS
