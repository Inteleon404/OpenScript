# vpn-indicator

Show your VPN IP in the Kali Linux / XFCE top panel, right next to the network icon. One click copies it.

| State | Panel |
|---|---|
| Connected | Shield icon with a green dot, followed by the IP in bold, e.g. **10.200.134.8** |
| Disconnected | Hidden by default, or a grey shield with a red dot and **VPN off** when using `--show-off` |

---

## Table of contents

1. [Features](#features)
2. [Requirements](#requirements)
3. [Quick start](#quick-start)
4. [Usage](#usage)
5. [Installer options](#installer-options)
6. [Configuration](#configuration)
7. [Appearance](#appearance)
8. [How it works](#how-it-works)
9. [Uninstall](#uninstall)
10. [Troubleshooting](#troubleshooting)
11. [File layout](#file-layout)
12. [Source: install.sh](#source-installsh)
13. [License](#license)

---

## Features

- Live VPN IP in the panel, refreshed every second
- Click the IP or the icon to copy it; a notification confirms it
- Outline shield and lock icon with a green or red status dot
- IP shown in the system default font, bold, 12 pt
- Two disconnected modes: hide the widget, or show a "VPN off" state
- Detects OpenVPN (including 2.7 DCO), WireGuard, TAP and PPP
- Replaces Kali's built-in "VPN: XXX" widget in the same place, with no duplicates
- Scriptable: `LHOST=$(vpn-status --ip)`
- Clean uninstall that restores the original widget, command and font

---

## Requirements

| | |
|---|---|
| OS | Kali Linux, or any Debian-based distro |
| Desktop | XFCE |
| Packages | `xfce4-genmon-plugin`, `xclip`, `libnotify-bin` (installed automatically) |

Tested on Kali Linux (December 2026) with `xfce4-genmon-plugin` 4.3.0 and OpenVPN 2.7.8 (DCO).

---

## Quick start

This README contains the full installer. Save this file as `README.md`, then extract and run the installer:

```bash
mkdir -p ~/tools/vpn-indicator && cd ~/tools/vpn-indicator
# save this file here as README.md, then:

awk '/<!-- install.sh:start -->/{f=1;next} f&&/^```bash$/{p=1;next} p&&/^```$/{exit} p' README.md > install.sh
chmod +x install.sh

./install.sh              # hide the widget when disconnected
./install.sh --show-off   # or show a grey "VPN off" state
```

Run it as your normal user, not with `sudo`. The script asks for `sudo` itself, and only to install missing packages.

The installer:

1. Checks for an XFCE session and installs missing packages
2. Installs the icons, the `vpn-status` script and a config file
3. Stops the panel, then reuses your existing widget, replaces Kali's VPN widget, or adds a new one
4. Applies the system default font in bold at 12 pt
5. Restarts the panel and prints the current output

You can run it again at any time. It updates the existing widget instead of adding a second one.

---

## Usage

1. Connect your VPN and keep that terminal open:
   ```bash
   sudo openvpn ~/Desktop/lab.ovpn
   ```
2. Within a second the shield icon and your VPN IP appear in the panel.
3. Click the IP or the icon to copy it.
4. Hover to see the interface name and the subnet.
5. Stop the VPN with `Ctrl+C`. The widget hides, or shows "VPN off".

### Command line

| Command | Description |
|---|---|
| `vpn-status` | Print panel markup (used by the widget) |
| `vpn-status --ip` | Print the bare VPN IP, or exit with code 1 if disconnected |
| `vpn-status --copy` | Copy the VPN IP to the clipboard |
| `vpn-status tun1` | Watch a specific interface |
| `vpn-status --help` | Show help |

Useful for exploits and reverse shells:

```bash
LHOST=$(vpn-status --ip)
nc -lvnp 4444          # then use $LHOST in your payload
```

Optional zsh alias in `~/.zshrc`:

```bash
alias lhost='vpn-status --ip'
```

---

## Installer options

| Option | Description |
|---|---|
| `--show-off` | Show a grey "VPN off" state when disconnected |
| `--hide-off` | Hide the widget when disconnected (default) |
| `--font-size N` | Font size in points (default `12`) |
| `--interface IFACE` | Watch one interface, e.g. `tun0`; `auto` restores auto-detection |
| `--panel ID` | Panel for a new widget if none exists (default `panel-1`) |
| `--uninstall` | Remove everything and restore the original widget |
| `-h`, `--help` | Show help |

---

## Configuration

`~/.config/vpn-indicator/config`:

```bash
SHOW_WHEN_OFF=false      # true = show "VPN off", false = hide when disconnected
INTERFACE=               # empty = auto-detect tun*, tap*, wg*, ppp*
OFF_LABEL="VPN off"      # text for the disconnected state
```

Changes apply within one second, with no restart:

```bash
# show "VPN off" when disconnected
sed -i 's/^SHOW_WHEN_OFF=.*/SHOW_WHEN_OFF=true/' ~/.config/vpn-indicator/config

# hide when disconnected
sed -i 's/^SHOW_WHEN_OFF=.*/SHOW_WHEN_OFF=false/' ~/.config/vpn-indicator/config
```

---

## Appearance

The installer uses the system default UI font, the one set in **Settings > Appearance > Fonts**, in bold at 12 pt. For example, if your system font is `Cantarell 11`, the widget uses `Cantarell Bold 12`.

Change the size:

```bash
./install.sh --font-size 11
```

If you change the system font later, run `./install.sh` again to pick it up.

To move the widget, right-click the panel, open **Panel > Panel Preferences > Items**, select **Generic Monitor**, and use the arrows.

---

## How it works

- Generic Monitor (genmon) runs `vpn-status` every 1000 ms and renders its output tags (`<icon>`, `<txt>`, `<tool>`, `<txtclick>`).
- Detection is address-based (`ip -4 -o addr show`), not based on the device type. That is why it works with OpenVPN 2.7 DCO devices, which Kali's built-in widget does not recognise.
- genmon 4.3 and later store their settings in xfconf, not in `genmon-N.rc` files. A running panel writes its settings back when it exits, so the installer stops the panel first, writes the settings, then starts it again. A legacy `.rc` file is also written for older genmon versions.
- The installer records the widget ID, original command and original font in `~/.config/vpn-indicator/state` so `--uninstall` can restore them.

---

## Uninstall

```bash
./install.sh --uninstall
```

This removes the script, icons and config. If the installer replaced Kali's widget, that widget is restored with its original command and font. If it added a new widget, the widget is removed.

---

## Troubleshooting

**Nothing appears while connected**

```bash
vpn-status                     # should print the IP
xfconf-query -c xfce4-panel -l -v | grep command
```

The widget's `command` must be `~/.local/bin/vpn-status`. If it is not, run `./install.sh` again.

**Widget shows `(genmon)`**

Right-click it, open **Properties**, and untick **Label**.

**Kali's widget shows `VPN: XXX` while connected**

OpenVPN 2.7 creates `tun0` as a DCO device, which Kali's script does not detect. Installing vpn-indicator fixes this. The other option is to run OpenVPN with `--disable-dco`.

**OpenVPN: `No tls-client or tls-server option in configuration`**

The `.ovpn` file is empty or incomplete. Check it with `ls -l file.ovpn`, then download it again from your lab platform. Do not use `--allow-deprecated-insecure-static-crypto` to get around this. It starts an unencrypted tunnel that connects to nothing.

**Wrong interface shown (several VPNs active)**

```bash
./install.sh --interface tun1
```

**Settings reverted after a panel restart**

Run `./install.sh` again. It always stops the panel before saving.

---

## File layout

```
~/.local/bin/vpn-status                                    indicator script
~/.local/share/icons/hicolor/scalable/apps/
    vpn-indicator-on.svg                                   connected icon
    vpn-indicator-off.svg                                  disconnected icon
~/.config/vpn-indicator/config                             user settings
~/.config/vpn-indicator/state                              install state (for uninstall)
```

---

## Source: install.sh

<!-- install.sh:start -->
```bash
#!/usr/bin/env bash
# ============================================================
#  vpn-indicator - VPN IP indicator for the Kali / XFCE panel
#  Version 1.1.0 - MIT License
#
#  Shows the active VPN IP next to the network icon.
#  Click to copy. Optional "VPN off" state.
#
#  Usage: ./install.sh [options]      (see --help)
# ============================================================
set -euo pipefail

readonly VERSION="1.1.0"
readonly APP="vpn-indicator"
readonly CFG_HOME="${XDG_CONFIG_HOME:-$HOME/.config}"
readonly BIN="$HOME/.local/bin/vpn-status"
readonly ICON_DIR="$HOME/.local/share/icons/hicolor/scalable/apps"
readonly CONF_DIR="$CFG_HOME/$APP"
readonly CONF="$CONF_DIR/config"
readonly STATE="$CONF_DIR/state"
readonly RC_DIR="$CFG_HOME/xfce4/panel"
readonly KALI_WIDGET="/usr/share/kali-themes/xfce4-panel-genmon-vpnip.sh"
readonly DEPS=(xfce4-genmon-plugin xclip libnotify-bin)

OPT_SHOW_OFF=""
OPT_IFACE=""
OPT_IFACE_SET=false
OPT_PANEL="panel-1"
OPT_FONT_SIZE=12
OPT_UNINSTALL=false
PANEL_STOPPED=false
FONT=""

# -- Output ---------------------------------------------------
if [[ -t 1 ]]; then
    B=$'\e[1m'; C=$'\e[1;36m'; G=$'\e[1;32m'; Y=$'\e[1;33m'; R=$'\e[1;31m'; N=$'\e[0m'
else
    B=""; C=""; G=""; Y=""; R=""; N=""
fi
step() { printf '\n%s==>%s %s%s%s\n' "$C" "$N" "$B" "$*" "$N"; }
ok()   { printf '    %s[ok]%s   %s\n' "$G" "$N" "$*"; }
warn() { printf '    %s[warn]%s %s\n' "$Y" "$N" "$*" >&2; }
die()  { printf '\n%s[error]%s %s\n' "$R" "$N" "$*" >&2; exit 1; }

usage() {
    cat <<EOF
$APP $VERSION - VPN IP indicator for the Kali / XFCE panel

Usage: ./install.sh [options]

Options:
  --show-off          Show a "VPN off" state when disconnected
  --hide-off          Hide the widget when disconnected (default)
  --font-size N       Font size in points (default: 12)
  --interface IFACE   Watch a specific interface, or "auto"
  --panel ID          Panel for a new widget if none exists (default: panel-1)
  --uninstall         Remove $APP and restore the original widget
  -h, --help          Show this help
EOF
}

# -- Arguments ------------------------------------------------
while (( $# )); do
    case "$1" in
        --show-off)  OPT_SHOW_OFF=true ;;
        --hide-off)  OPT_SHOW_OFF=false ;;
        --font-size) [[ "${2:-}" =~ ^[0-9]+$ ]] || die "--font-size needs a number"
                     OPT_FONT_SIZE="$2"; shift ;;
        --interface) [[ $# -ge 2 ]] || die "--interface needs a value"
                     OPT_IFACE="$2"; OPT_IFACE_SET=true; shift ;;
        --panel)     [[ $# -ge 2 ]] || die "--panel needs a value"
                     OPT_PANEL="$2"; shift ;;
        --uninstall) OPT_UNINSTALL=true ;;
        -h|--help)   usage; exit 0 ;;
        *)           die "Unknown option: $1 (see --help)" ;;
    esac
    shift
done
[[ "$OPT_IFACE" == "auto" ]] && OPT_IFACE=""

# -- xfconf helpers -------------------------------------------
xq()   { xfconf-query -c xfce4-panel "$@"; }
xget() { xq -p "$1" 2>/dev/null; }
xset() {   # path type value
    if xq -p "$1" >/dev/null 2>&1; then
        xq -p "$1" -s "$3"
    else
        xq -p "$1" -n -t "$2" -s "$3"
    fi
}

# -- System font ----------------------------------------------
# Reads the desktop UI font (e.g. "Cantarell 11") and returns the
# family name only, without size or style words.
system_font_family() {
    local f
    f="$(xfconf-query -c xsettings -p /Gtk/FontName 2>/dev/null || true)"
    [[ -n "$f" ]] || f="$(gsettings get org.gnome.desktop.interface font-name 2>/dev/null | tr -d "'" || true)"
    [[ -n "$f" ]] || f="Sans 10"
    f="$(sed -E 's/[[:space:]]+[0-9.]+$//' <<<"$f")"
    f="$(sed -E 's/([[:space:]]+(Regular|Medium|Bold|Semi-?Bold|Demi-?Bold|Light|Extra-?Light|Thin|Black|Heavy|Book|Italic|Oblique|Condensed))+$//I' <<<"$f")"
    printf '%s' "${f:-Sans}"
}

# -- Panel lifecycle ------------------------------------------
# A running panel writes its settings back on exit, so it must be
# stopped before any setting is changed.
stop_panel() {
    PANEL_STOPPED=true
    if pgrep -x xfce4-panel >/dev/null; then
        xfce4-panel -q >/dev/null 2>&1 || true
        local i
        for i in {1..20}; do
            pgrep -x xfce4-panel >/dev/null || break
            sleep 0.25
        done
    fi
}

start_panel() {
    pgrep -x xfce4-panel >/dev/null && return 0
    (setsid xfce4-panel >/dev/null 2>&1 &)
    sleep 2
}

on_exit() { [[ "$PANEL_STOPPED" == true ]] && start_panel; return 0; }
trap on_exit EXIT

# -- Plugin discovery and management --------------------------
genmon_ids() {
    xq -l -v 2>/dev/null \
        | awk '$1 ~ /^\/plugins\/plugin-[0-9]+$/ && $2 == "genmon" { sub(/.*-/, "", $1); print $1 }'
}

plugin_cmd() {
    local id="$1" v=""
    v="$(xget "/plugins/plugin-$id/command" || true)"
    if [[ -z "$v" && -f "$RC_DIR/genmon-$id.rc" ]]; then
        v="$(sed -n 's/^Command=//p' "$RC_DIR/genmon-$id.rc")"
    fi
    printf '%s' "$v"
}

find_plugin() {   # pattern -> first genmon plugin whose command matches
    local pattern="$1" id
    for id in $(genmon_ids); do
        if [[ "$(plugin_cmd "$id")" == *"$pattern"* ]]; then
            echo "$id"
            return 0
        fi
    done
}

create_plugin() {
    local panel="$1" last id i
    local -a ids args=()
    xget "/panels/$panel/plugin-ids" >/dev/null \
        || die "Panel '$panel' not found. List panels with: xfconf-query -c xfce4-panel -p /panels"
    last="$(xq -l | grep -oP '^/plugins/plugin-\K[0-9]+' | sort -n | tail -n1 || true)"
    id=$(( ${last:-0} + 1 ))
    xq -p "/plugins/plugin-$id" -n -t string -s genmon
    mapfile -t ids < <(xget "/panels/$panel/plugin-ids" | grep -E '^[0-9]+$')
    for i in "${ids[@]}" "$id"; do args+=(-t int -s "$i"); done
    xq -p "/panels/$panel/plugin-ids" "${args[@]}"
    echo "$id"
}

remove_plugin() {
    local id="$1" path i
    local -a ids keep
    for path in $(xq -l | grep -E '^/panels/panel-[0-9]+/plugin-ids$'); do
        mapfile -t ids < <(xget "$path" | grep -E '^[0-9]+$')
        keep=()
        for i in "${ids[@]}"; do
            [[ "$i" == "$id" ]] || keep+=(-t int -s "$i")
        done
        (( ${#keep[@]} )) && xq -p "$path" "${keep[@]}"
    done
    xq -p "/plugins/plugin-$id" -r -R 2>/dev/null || true
    rm -f "$RC_DIR/genmon-$id.rc"
}

configure_plugin() {
    local id="$1" p="/plugins/plugin-$1"
    # genmon >= 4.3 (xfconf)
    xset "$p/command"           string "$BIN"
    xset "$p/use-label"         bool   false
    xset "$p/update-period"     int    1000
    xset "$p/enable-single-row" bool   true
    xset "$p/font"              string "$FONT"
    # Legacy genmon (rc file), ignored by xfconf-based versions
    mkdir -p "$RC_DIR"
    if [[ -f "$RC_DIR/genmon-$id.rc" && ! -f "$CONF_DIR/genmon-$id.rc.bak" ]]; then
        cp "$RC_DIR/genmon-$id.rc" "$CONF_DIR/genmon-$id.rc.bak"
    fi
    printf 'Command=%s\nUseLabel=0\nText=\nUpdatePeriod=1000\nEnableSingleRow=1\nFont=%s\n' \
        "$BIN" "$FONT" > "$RC_DIR/genmon-$id.rc"
}

save_state() {   # id created original_command original_font
    {
        echo "# $APP install state, used by --uninstall"
        printf 'PLUGIN_ID=%q\n'        "$1"
        printf 'CREATED=%q\n'          "$2"
        printf 'ORIGINAL_COMMAND=%q\n' "$3"
        printf 'ORIGINAL_FONT=%q\n'    "$4"
    } > "$STATE"
}

# -- Checks ---------------------------------------------------
preflight() {
    [[ $EUID -ne 0 ]] \
        || die "Run as your normal user, not with sudo (sudo is only used for packages)."
    command -v xfconf-query >/dev/null 2>&1 \
        || die "xfconf-query not found. This tool requires the XFCE desktop."
    [[ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]] \
        || die "No graphical session found. Run this from a terminal inside XFCE."
}

install_deps() {
    local -a missing=()
    local p
    for p in "${DEPS[@]}"; do
        dpkg -s "$p" >/dev/null 2>&1 || missing+=("$p")
    done
    if (( ${#missing[@]} )); then
        sudo apt-get install -y "${missing[@]}"
        ok "Installed ${missing[*]}"
    else
        ok "All dependencies present"
    fi
}

# -- Files ----------------------------------------------------
write_icons() {
    rm -f "$ICON_DIR"/vpn-shield-connected.svg "$ICON_DIR"/vpn-shield-disconnected.svg

    cat > "$ICON_DIR/vpn-indicator-on.svg" <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">
  <path d="M12 2.75 5 5.5v5.25c0 4.4 2.95 8.3 7 9.95 4.05-1.65 7-5.55 7-9.95V5.5z"
        fill="none" stroke="#f0f0f0" stroke-width="1.75" stroke-linejoin="round"/>
  <path d="M10.5 11V9.75a1.5 1.5 0 0 1 3 0V11"
        fill="none" stroke="#f0f0f0" stroke-width="1.5" stroke-linecap="round"/>
  <rect x="9.25" y="11" width="5.5" height="4.25" rx="0.9" fill="#f0f0f0"/>
  <circle cx="18.75" cy="18.75" r="3.4" fill="#22c55e" stroke="#1a1b26" stroke-width="1.5"/>
</svg>
SVG

    cat > "$ICON_DIR/vpn-indicator-off.svg" <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">
  <path d="M12 2.75 5 5.5v5.25c0 4.4 2.95 8.3 7 9.95 4.05-1.65 7-5.55 7-9.95V5.5z"
        fill="none" stroke="#9ca3af" stroke-width="1.75" stroke-linejoin="round"/>
  <path d="M10.5 11V9.75a1.5 1.5 0 0 1 2.9-.55"
        fill="none" stroke="#9ca3af" stroke-width="1.5" stroke-linecap="round"/>
  <rect x="9.25" y="11" width="5.5" height="4.25" rx="0.9" fill="#9ca3af"/>
  <circle cx="18.75" cy="18.75" r="3.4" fill="#ef4444" stroke="#1a1b26" stroke-width="1.5"/>
</svg>
SVG
}

write_script() {
    cat > "$BIN" <<'SCRIPT'
#!/usr/bin/env bash
# ------------------------------------------------------------
#  vpn-status - part of vpn-indicator
#  Prints XFCE Generic Monitor markup for the active VPN.
# ------------------------------------------------------------
set -uo pipefail

readonly SELF="$(readlink -f "$0")"
readonly ICON_ON="vpn-indicator-on"
readonly ICON_OFF="vpn-indicator-off"
readonly IFACE_PATTERN='^(tun|tap|wg|ppp)'

# Defaults (overridden by the config file)
SHOW_WHEN_OFF=false
INTERFACE=""
OFF_LABEL="VPN off"

CONF="${XDG_CONFIG_HOME:-$HOME/.config}/vpn-indicator/config"
# shellcheck source=/dev/null
[[ -r "$CONF" ]] && source "$CONF"

usage() {
    cat <<'EOF'
Usage: vpn-status [option] [IFACE]

  (no option)   Print panel markup (used by the XFCE widget)
  --ip          Print the bare VPN IP, e.g. LHOST=$(vpn-status --ip)
  --copy        Copy the VPN IP to the clipboard
  -h, --help    Show this help

IFACE overrides auto-detection (tun*, tap*, wg*, ppp*).
Config: ~/.config/vpn-indicator/config
EOF
}

# Prints "<iface> <ipv4/prefix>" for the first VPN interface.
# Address-based detection, so OpenVPN DCO devices work too.
find_vpn() {
    local want="${1:-}"
    ip -4 -o addr show 2>/dev/null | while read -r _ iface _ cidr _; do
        if [[ -n "$want" ]]; then
            [[ "$iface" == "$want" ]] || continue
        else
            [[ "$iface" =~ $IFACE_PATTERN ]] || continue
        fi
        printf '%s %s\n' "$iface" "$cidr"
        break
    done
}

copy_to_clipboard() {
    if command -v xclip >/dev/null 2>&1; then
        printf '%s' "$1" | xclip -selection clipboard
    elif command -v xsel >/dev/null 2>&1; then
        printf '%s' "$1" | xsel --clipboard --input
    else
        return 1
    fi
}

notify() {
    command -v notify-send >/dev/null 2>&1 || return 0
    notify-send --app-name="VPN" --icon="$ICON_ON" --expire-time=2000 "$1" "$2"
}

mode="panel"
case "${1:-}" in
    --ip)      mode="ip";   shift ;;
    --copy)    mode="copy"; shift ;;
    -h|--help) usage; exit 0 ;;
esac
[[ -n "${1:-}" ]] && INTERFACE="$1"

read -r iface cidr < <(find_vpn "$INTERFACE")
iface="${iface:-}"; cidr="${cidr:-}"; addr="${cidr%/*}"

case "$mode" in
    ip)
        [[ -n "$addr" ]] || exit 1
        printf '%s\n' "$addr"
        ;;
    copy)
        [[ -n "$addr" ]] || exit 1
        copy_to_clipboard "$addr" && notify "VPN IP copied" "$addr  ($iface)"
        ;;
    panel)
        if [[ -n "$addr" ]]; then
            printf '<icon>%s</icon>\n' "$ICON_ON"
            printf '<txt><span font_weight="bold"> %s</span></txt>\n' "$addr"
            printf '<tool>VPN connected\nInterface: %s\nAddress: %s\n\nClick to copy</tool>\n' "$iface" "$cidr"
            printf '<txtclick>%s --copy %s</txtclick>\n' "$SELF" "$iface"
            printf '<iconclick>%s --copy %s</iconclick>\n' "$SELF" "$iface"
        elif [[ "$SHOW_WHEN_OFF" == true ]]; then
            printf '<icon>%s</icon>\n' "$ICON_OFF"
            printf '<txt><span font_weight="bold" foreground="#9ca3af"> %s</span></txt>\n' "$OFF_LABEL"
            printf '<tool>No VPN connected</tool>\n'
        else
            printf '<txt></txt>\n'
        fi
        ;;
esac
SCRIPT
    chmod +x "$BIN"
}

set_conf() { sed -i "s|^$1=.*|$1=$2|" "$CONF"; }

write_config() {
    if [[ ! -f "$CONF" ]]; then
        cat > "$CONF" <<'EOF'
# ------------------------------------------------------------
#  vpn-indicator configuration
#  Changes apply automatically within one second.
# ------------------------------------------------------------

# Show a "VPN off" state when no VPN is connected.
#   true  = grey shield, red dot and label
#   false = hide the widget completely
SHOW_WHEN_OFF=false

# Interface to watch. Empty = auto-detect tun*, tap*, wg*, ppp*.
INTERFACE=

# Label shown when disconnected (only if SHOW_WHEN_OFF=true).
OFF_LABEL="VPN off"
EOF
    fi
    [[ -n "$OPT_SHOW_OFF" ]]       && set_conf SHOW_WHEN_OFF "$OPT_SHOW_OFF"
    [[ "$OPT_IFACE_SET" == true ]] && set_conf INTERFACE "$OPT_IFACE"
    return 0
}

# -- Install --------------------------------------------------
summary() {
    local show iface
    show="$(sed -n 's/^SHOW_WHEN_OFF=//p' "$CONF")"
    iface="$(sed -n 's/^INTERFACE=//p' "$CONF")"
    printf '\n%s%s %s installed%s\n\n' "$G" "$APP" "$VERSION" "$N"
    printf '  %-15s %s\n' \
        "Widget"        "plugin-$1" \
        "Script"        "$BIN" \
        "Config"        "$CONF" \
        "Font"          "$FONT" \
        "Show when off" "$show" \
        "Interface"     "${iface:-auto}"
    printf '\n  Current output:\n'
    "$BIN" | sed 's/^/    /'
    echo
}

do_install() {
    step "Checking system"
    preflight
    ok "XFCE session detected"
    install_deps

    step "Installing files"
    mkdir -p "$(dirname "$BIN")" "$ICON_DIR" "$CONF_DIR"
    write_icons;  ok "Icons   -> $ICON_DIR"
    write_script; ok "Script  -> $BIN"
    write_config; ok "Config  -> $CONF"
    FONT="$(system_font_family) Bold $OPT_FONT_SIZE"
    ok "Font    -> $FONT"

    step "Configuring panel"
    stop_panel
    local id created=false original="" original_font=""
    id="$(find_plugin vpn-status)"
    if [[ -n "$id" ]]; then
        ok "Updating existing widget (plugin-$id)"
        if [[ ! -f "$STATE" ]]; then
            [[ -f "$KALI_WIDGET" ]] && original="$KALI_WIDGET"
            save_state "$id" false "$original" ""
        fi
    else
        id="$(find_plugin xfce4-panel-genmon-vpnip)"
        if [[ -n "$id" ]]; then
            original="$(plugin_cmd "$id")"
            original_font="$(xget "/plugins/plugin-$id/font" || true)"
            ok "Replacing Kali's built-in VPN widget (plugin-$id)"
        else
            id="$(create_plugin "$OPT_PANEL")"
            created=true
            ok "Added a new widget to $OPT_PANEL (plugin-$id)"
        fi
        save_state "$id" "$created" "$original" "$original_font"
    fi
    configure_plugin "$id"
    start_panel
    PANEL_STOPPED=false
    ok "Panel restarted"

    summary "$id"
}

# -- Uninstall ------------------------------------------------
do_uninstall() {
    step "Uninstalling $APP"
    command -v xfconf-query >/dev/null 2>&1 || die "xfconf-query not found."
    stop_panel

    if [[ -f "$STATE" ]]; then
        local PLUGIN_ID="" CREATED="" ORIGINAL_COMMAND="" ORIGINAL_FONT=""
        # shellcheck source=/dev/null
        source "$STATE"
        if [[ "$CREATED" == true ]]; then
            remove_plugin "$PLUGIN_ID"
            ok "Removed widget (plugin-$PLUGIN_ID)"
        else
            if [[ -n "$ORIGINAL_COMMAND" ]]; then
                xset "/plugins/plugin-$PLUGIN_ID/command" string "$ORIGINAL_COMMAND"
            fi
            if [[ -n "$ORIGINAL_FONT" ]]; then
                xset "/plugins/plugin-$PLUGIN_ID/font" string "$ORIGINAL_FONT"
            fi
            if [[ -f "$CONF_DIR/genmon-$PLUGIN_ID.rc.bak" ]]; then
                cp "$CONF_DIR/genmon-$PLUGIN_ID.rc.bak" "$RC_DIR/genmon-$PLUGIN_ID.rc"
            else
                rm -f "$RC_DIR/genmon-$PLUGIN_ID.rc"
            fi
            ok "Restored original widget (plugin-$PLUGIN_ID)"
        fi
    else
        warn "No install state found, panel widget left unchanged"
    fi

    rm -f "$BIN" "$ICON_DIR/vpn-indicator-on.svg" "$ICON_DIR/vpn-indicator-off.svg"
    rm -rf "$CONF_DIR"
    ok "Removed files"

    start_panel
    PANEL_STOPPED=false
    printf '\n%s%s removed%s\n\n' "$G" "$APP" "$N"
}

# -- Main -----------------------------------------------------
if [[ "$OPT_UNINSTALL" == true ]]; then
    do_uninstall
else
    do_install
fi
```
<!-- install.sh:end -->

