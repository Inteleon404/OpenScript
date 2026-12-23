# Ipify

Shows your VPN IP in the XFCE panel on Kali Linux. Click it to copy.

- **VPN on:** VPN icon + IP address
- **VPN off:** hidden (or an icon, with `--show`)

The icon comes from your current icon theme.

## Requirements

- Kali, Debian or Ubuntu with the XFCE desktop
- A user account with sudo

The installer adds any missing packages:

| Package | Used for |
|---|---|
| `xfce4-genmon-plugin` | Panel widget |
| `xclip` | Copying the IP |
| `libnotify-bin` | "VPN IP copied" message |
| `iproute2`, `procps` | Reading the IP, restarting the panel |
| `adwaita-icon-theme` | Fallback icon, or the VPN-off icon |
| `kali-themes` | Only for `--icon kali`, if its icon is missing |

## Install / update

This takes `install.sh` out of this file, checks it, then runs it:

```bash
cd ~/tools/ipify
awk '/^<!-- install.sh:start -->$/{f=1;next} f&&/^```bash$/{p=1;next} p&&/^```$/{exit} p' README.md > install.sh.new
[ -s install.sh.new ] && bash -n install.sh.new && mv install.sh.new install.sh && chmod +x install.sh && ./install.sh
```

Run it as your normal user, not with sudo, from a terminal inside XFCE.

It is safe to run again. Old Ipify files are replaced and your settings are kept, except the font size, which returns to 12 unless you pass `--font-size`.

If the panel has no VPN widget, the installer adds one.

## Options

| Option | What it does |
|---|---|
| `--hide` | Show nothing when the VPN is off (default) |
| `--show` | Show an icon when the VPN is off |
| `--icon theme` | Use the current theme's VPN icon (default) |
| `--icon kali` | Use the VPN icon from Kali's default theme |
| `--font-size N` | Text size (default: 12) |
| `--interface NAME` | Use one interface, such as `tun1` |
| `--interface auto` | Detect the interface (default) |
| `--uninstall` | Remove Ipify |
| `--help` | Show usage |

Options can be combined:

```bash
./install.sh --show --icon kali --font-size 11
```

## Use

Connect to your VPN and keep that terminal open:

```bash
sudo openvpn bountrix-ctf.ovpn
```

The IP appears in the panel. Click it to copy.

From the terminal:

```bash
ipify --ip           # print the VPN IP
ipify --copy         # copy the VPN IP
ipify --ip tun1      # print the IP of one interface
LHOST=$(ipify --ip)  # use it in a variable
```

If the shell says `command not found`, use `~/.local/bin/ipify`, or add the folder to your PATH:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

## Settings

File: `~/.config/ipify/config`. Changes apply within 1 second.

| Setting | Values |
|---|---|
| `HIDE_WHEN_OFF` | `true` or `false` |
| `INTERFACE` | Interface name, or empty for auto |
| `ICON` | Icon name, set by the installer |

Auto mode uses the first `tun*`, `tap*`, `wg*` or `ppp*` interface that has an IPv4 address.

**Changed your icon theme?** Run `./install.sh` again so it picks the right icon.

**Move the widget:** Panel > Panel Preferences > Items > Generic Monitor > arrows.

## Uninstall

```bash
./install.sh --uninstall
```

This restores Kali's original VPN widget. If the installer added the widget itself, it is removed instead. Installed packages are kept.

## Troubleshooting

**Nothing shows in the panel**

Nothing is shown while the VPN is off, so check the connection first:

```bash
~/.local/bin/ipify --ip
```

If this prints an IP but the panel is empty, run `./install.sh` again.

**Wrong or broken icon**

Run `./install.sh --icon theme`, or try `./install.sh --icon kali`.

**The panel shows `(genmon)`**

Right-click it > Properties > untick Label.

**The panel disappeared**

```bash
setsid xfce4-panel >/dev/null 2>&1 &
```

**OpenVPN says `No tls-client or tls-server`**

The `.ovpn` file may be empty. Check its size with `ls -l` and download it again. Do not use `--allow-deprecated-insecure-static-crypto`.

**Kali's own widget shows the wrong IP or none**

This can happen with OpenVPN's DCO mode. Ipify reads the address directly, so it is not affected. For Kali's widget, connect with `sudo openvpn --disable-dco file.ovpn`.

## Files

| Path | Purpose |
|---|---|
| `~/.local/bin/ipify` | The program |
| `~/.config/ipify/config` | Settings |
| `~/.config/ipify/state` | Widget details for uninstall |
| `~/.local/share/icons/hicolor/scalable/apps/ipify-lock-symbolic.svg` | Icon, only with `--icon kali` |

---

## Source: install.sh

<!-- install.sh:start -->
```bash
#!/usr/bin/env bash
# Ipify - VPN IP in the Kali XFCE panel
# Usage: ./install.sh [--hide|--show] [--icon theme|kali] [--font-size N]
#                     [--interface IFACE|auto] [--uninstall]
set -euo pipefail

BIN="$HOME/.local/bin/ipify"
CONF_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/ipify"
CONF="$CONF_DIR/config"
STATE="$CONF_DIR/state"
USER_ICONS="$HOME/.local/share/icons/hicolor"
ICON_DIR="$USER_ICONS/scalable/apps"
LOCK_ICON="ipify-lock-symbolic"
KALI_ICON="/usr/share/icons/Flat-Remix-Blue-Dark/panel/network-vpn-symbolic.svg"
KALI_WIDGET="/usr/share/kali-themes/xfce4-panel-genmon-vpnip.sh"

HIDE=""; ICON_CHOICE=""; IFACE=""; IFACE_SET=false
FONT_SIZE=12; UNINSTALL=false; PANEL_STOPPED=false; ICON_NAME=""

die() { echo "error: $*" >&2; exit 1; }
ok()  { echo "  [ok] $*"; }

# -- Options --------------------------------------------------
while (( $# )); do
    case "$1" in
        --hide)      HIDE=true ;;
        --show)      HIDE=false ;;
        --icon)      [[ "${2:-}" =~ ^(theme|kali)$ ]] || die "--icon needs: theme or kali"
                     ICON_CHOICE="$2"; shift ;;
        --font-size) [[ "${2:-}" =~ ^[1-9][0-9]?$ ]] || die "--font-size needs a number (1-99)"
                     FONT_SIZE="$2"; shift ;;
        --interface) [[ "${2:-}" =~ ^[A-Za-z0-9_.-]+$ ]] || die "--interface needs a name, or auto"
                     IFACE="$2"; IFACE_SET=true; shift ;;
        --uninstall) UNINSTALL=true ;;
        -h|--help)   sed -n '2,4p' "$0"; exit 0 ;;
        *)           die "unknown option: $1" ;;
    esac
    shift
done
if [[ "$IFACE" == auto ]]; then IFACE=""; fi

# -- Packages -------------------------------------------------
installed() {
    [[ "$(dpkg-query -W -f='${Status}' "$1" 2>/dev/null || true)" == "install ok installed" ]]
}

# Installs only the packages that are missing
need() {
    local missing=() pkg
    for pkg in "$@"; do
        installed "$pkg" || missing+=("$pkg")
    done
    if (( ${#missing[@]} == 0 )); then return 0; fi
    echo "  Installing: ${missing[*]}"
    sudo apt-get update || echo "  warning: apt update failed, trying to install anyway" >&2
    sudo apt-get install -y "${missing[@]}" || die "could not install: ${missing[*]}"
}

# -- Panel ----------------------------------------------------
xq()            { xfconf-query -c xfce4-panel "$@"; }
xset()          { xq -p "$1" -n -t "$2" -s "$3"; }   # path type value
panel_running() { pgrep -u "$UID" -x xfce4-panel >/dev/null; }

# The panel saves its settings on exit, so stop it before changing them.
panel_stop() {
    panel_running || return 0
    PANEL_STOPPED=true
    xfce4-panel -q >/dev/null 2>&1 || true
    for _ in {1..50}; do
        panel_running || return 0
        sleep 0.2
    done
    die "the panel did not stop"
}

panel_start() {
    if [[ "$PANEL_STOPPED" == true ]] && ! panel_running; then
        (setsid xfce4-panel >/dev/null 2>&1 &)
    fi
}
trap panel_start EXIT

# Prints the numbers in an xfconf array, one per line
read_ids() { xq -p "$1" 2>/dev/null | grep -E '^[0-9]+$' || true; }

write_ids() {   # path id...
    local path="$1" args=() i
    shift
    for i in "$@"; do args+=(-t int -s "$i"); done
    xq -p "$path" -n -a "${args[@]}"
}

# Prints the id of the genmon widget whose command contains $1
find_widget() {
    local id
    for id in $(xq -l -v | awk '$1 ~ /^\/plugins\/plugin-[0-9]+$/ && $2 == "genmon" {sub(/.*-/, "", $1); print $1}'); do
        if [[ "$(xq -p "/plugins/plugin-$id/command" 2>/dev/null || true)" == *"$1"* ]]; then
            echo "$id"
            return 0
        fi
    done
}

# Adds a new genmon widget, before the system tray if there is one
add_widget() {
    local panels=() ids=() new=() target="" n i id placed=false
    mapfile -t panels < <(read_ids /panels)
    (( ${#panels[@]} )) || die "no XFCE panel found"

    for n in "${panels[@]}"; do
        for i in $(read_ids "/panels/panel-$n/plugin-ids"); do
            if [[ "$(xq -p "/plugins/plugin-$i" 2>/dev/null || true)" == systray ]]; then
                target="$n"
                break 2
            fi
        done
    done
    target="${target:-${panels[0]}}"

    id="$(xq -l | sed -nE 's#^/plugins/plugin-([0-9]+).*#\1#p' | sort -n | tail -n 1)"
    id=$(( ${id:-0} + 1 ))

    mapfile -t ids < <(read_ids "/panels/panel-$target/plugin-ids")
    for i in "${ids[@]}"; do
        if [[ "$placed" == false && "$(xq -p "/plugins/plugin-$i" 2>/dev/null || true)" == systray ]]; then
            new+=("$id")
            placed=true
        fi
        new+=("$i")
    done
    if [[ "$placed" == false ]]; then new+=("$id"); fi

    xset "/plugins/plugin-$id" string genmon
    write_ids "/panels/panel-$target/plugin-ids" "${new[@]}"
    echo "$id"
}

remove_widget() {   # id
    local n i ids keep
    for n in $(read_ids /panels); do
        mapfile -t ids < <(read_ids "/panels/panel-$n/plugin-ids")
        keep=()
        for i in "${ids[@]}"; do
            if [[ "$i" != "$1" ]]; then keep+=("$i"); fi
        done
        if (( ${#keep[@]} > 0 && ${#keep[@]} < ${#ids[@]} )); then
            write_ids "/panels/panel-$n/plugin-ids" "${keep[@]}"
        fi
    done
    xq -p "/plugins/plugin-$1" -r -R
}

# "Cantarell Medium 11" -> "Cantarell"
system_font() {
    local f
    f="$(xfconf-query -c xsettings -p /Gtk/FontName 2>/dev/null || echo Sans)"
    sed -E 's/ [0-9.]+$//; s/( (Regular|Medium|Bold|Light|Thin|Book|Italic))+$//I' <<<"$f"
}

# -- Icon -----------------------------------------------------
theme_has() {   # theme icon-name
    local dir
    for dir in "$HOME/.local/share/icons/$1" "$HOME/.icons/$1" "/usr/share/icons/$1"; do
        [[ -d "$dir" ]] || continue
        if [[ -n "$(find -L "$dir" \( -name "$2.svg" -o -name "$2.png" \) -print -quit 2>/dev/null)" ]]; then
            return 0
        fi
    done
    return 1
}

# theme: the VPN icon of the current icon theme
# kali : the VPN icon of Kali's default theme
pick_icon() {
    local choice="$ICON_CHOICE" theme
    if [[ -z "$choice" ]]; then
        choice=theme
        if [[ "$(conf_get ICON)" == "$LOCK_ICON" ]]; then choice=kali; fi
    fi

    if [[ "$choice" == kali ]]; then
        [[ -f "$KALI_ICON" ]] || need kali-themes
        [[ -f "$KALI_ICON" ]] || die "Kali icon not found: $KALI_ICON"
        mkdir -p "$ICON_DIR"
        cp -L "$KALI_ICON" "$ICON_DIR/$LOCK_ICON.svg"
        touch "$USER_ICONS"
        ICON_NAME="$LOCK_ICON"
        return 0
    fi

    theme="$(xfconf-query -c xsettings -p /Net/IconThemeName 2>/dev/null || echo Adwaita)"
    if theme_has "$theme" network-vpn-symbolic; then
        ICON_NAME=network-vpn-symbolic
    elif theme_has "$theme" network-vpn; then
        ICON_NAME=network-vpn
    else
        need adwaita-icon-theme
        ICON_NAME=network-vpn-symbolic
    fi
}

# -- Files ----------------------------------------------------
conf_get() {
    if [[ -f "$CONF" ]]; then
        sed -n "s/^$1=\([^ ]*\).*/\1/p" "$CONF" | tail -n 1
    fi
}

# Keeps existing settings unless an option overrides them
write_config() {
    local hide iface
    hide="$(conf_get HIDE_WHEN_OFF)"
    iface="$(conf_get INTERFACE)"
    if [[ -n "$HIDE" ]]; then hide="$HIDE"; fi
    if [[ "$IFACE_SET" == true ]]; then iface="$IFACE"; fi
    cat > "$CONF" <<EOF
# Ipify config - changes apply within 1 second
# HIDE_WHEN_OFF: true = show nothing when the VPN is off
# INTERFACE: empty = auto (tun*, tap*, wg*, ppp*)
HIDE_WHEN_OFF=${hide:-true}
INTERFACE=$iface
ICON=$ICON_NAME
EOF
}

write_script() {
    cat > "$BIN" <<'SCRIPT'
#!/usr/bin/env bash
# ipify - VPN IP for the XFCE panel
# Usage: ipify [--ip | --copy] [IFACE]
set -uo pipefail

SELF="$(readlink -f "$0")"
HIDE_WHEN_OFF=true
INTERFACE=""
ICON="network-vpn-symbolic"
CONF="${XDG_CONFIG_HOME:-$HOME/.config}/ipify/config"
[[ -r "$CONF" ]] && source "$CONF"

mode=panel
case "${1:-}" in
    --ip)      mode=ip;   shift ;;
    --copy)    mode=copy; shift ;;
    -h|--help) sed -n '3p' "$SELF"; exit 0 ;;
esac
[[ -n "${1:-}" ]] && INTERFACE="$1"

# First VPN interface with an IPv4 address (works with OpenVPN DCO)
iface=""; cidr=""
while read -r _ name _ address _; do
    if [[ -n "$INTERFACE" ]]; then
        [[ "$name" == "$INTERFACE" ]] || continue
    else
        [[ "$name" =~ ^(tun|tap|wg|ppp) ]] || continue
    fi
    iface="$name"; cidr="$address"
    break
done < <(ip -4 -o addr show 2>/dev/null)
addr="${cidr%/*}"

case "$mode" in
    ip)
        [[ -n "$addr" ]] || exit 1
        echo "$addr"
        ;;
    copy)
        [[ -n "$addr" ]] || exit 1
        printf '%s' "$addr" | xclip -selection clipboard >/dev/null 2>&1 || exit 1
        notify-send -a Ipify -i "$ICON" -t 2000 "VPN IP copied" "$addr ($iface)" >/dev/null 2>&1 || true
        ;;
    panel)
        if [[ -n "$addr" ]]; then
            echo "<icon>$ICON</icon>"
            echo "<txt> $addr</txt>"
            printf '<tool>VPN connected\nInterface: %s\nAddress: %s\n\nClick to copy</tool>\n' "$iface" "$cidr"
            echo "<txtclick>$SELF --copy $iface</txtclick>"
            echo "<iconclick>$SELF --copy $iface</iconclick>"
        elif [[ "$HIDE_WHEN_OFF" == true ]]; then
            echo "<txt></txt>"
        else
            echo "<icon>network-vpn-disconnected-symbolic</icon>"
            echo "<txt></txt>"
            echo "<tool>VPN disconnected</tool>"
        fi
        ;;
esac
SCRIPT
    chmod +x "$BIN"
}

# Removes the installed program and icons, including older versions
remove_files() {
    rm -f "$BIN" "$HOME/.local/bin/vpn-status" \
          "$ICON_DIR/ipify-on.svg" "$ICON_DIR/ipify-off.svg" "$ICON_DIR/$LOCK_ICON.svg" \
          "$ICON_DIR"/vpn-indicator-*.svg "$ICON_DIR"/vpn-shield-*.svg
    rm -rf "${XDG_CONFIG_HOME:-$HOME/.config}/vpn-indicator"
}

# -- Install --------------------------------------------------
do_install() {
    need xfce4-genmon-plugin xclip libnotify-bin iproute2 procps
    ok "required packages ready"

    remove_files
    mkdir -p "$(dirname "$BIN")" "$CONF_DIR"
    pick_icon
    write_config
    if [[ "$(conf_get HIDE_WHEN_OFF)" == false ]]; then need adwaita-icon-theme; fi
    write_script
    ok "old files removed, new files installed"

    local font id path
    font="$(system_font) Bold $FONT_SIZE"
    panel_stop

    id="$(find_widget "$BIN")"
    if [[ -z "$id" ]]; then id="$(find_widget vpn-status)"; fi
    if [[ -n "$id" ]]; then
        [[ -f "$STATE" ]] || echo "PLUGIN_ID=$id" > "$STATE"
    else
        id="$(find_widget xfce4-panel-genmon-vpnip)"
        if [[ -n "$id" ]]; then
            printf 'PLUGIN_ID=%s\nORIGINAL_FONT=%q\n' "$id" \
                "$(xq -p "/plugins/plugin-$id/font" 2>/dev/null || true)" > "$STATE"
        else
            id="$(add_widget)"
            printf 'PLUGIN_ID=%s\nCREATED=true\n' "$id" > "$STATE"
        fi
    fi

    path="/plugins/plugin-$id"
    xset "$path/command"       string "$BIN"
    xset "$path/use-label"     bool   false
    xset "$path/update-period" int    1000
    xset "$path/font"          string "$font"
    rm -f "${XDG_CONFIG_HOME:-$HOME/.config}/xfce4/panel/genmon-$id.rc"

    panel_start
    ok "widget: plugin-$id ($font)"
    ok "icon: $ICON_NAME"
    ok "hidden when VPN is off: $(conf_get HIDE_WHEN_OFF)"
    echo "  VPN IP: $("$BIN" --ip || echo 'not connected')"
}

# -- Uninstall ------------------------------------------------
do_uninstall() {
    local PLUGIN_ID="" ORIGINAL_FONT="" CREATED=false id
    if [[ -f "$STATE" ]]; then source "$STATE"; fi
    panel_stop

    id="$(find_widget "$BIN")"
    if [[ -n "$id" && "$CREATED" == true ]]; then
        remove_widget "$id"
        ok "widget removed (plugin-$id)"
    elif [[ -n "$id" ]]; then
        xset "/plugins/plugin-$id/command" string "$KALI_WIDGET"
        if [[ -n "$ORIGINAL_FONT" ]]; then
            xset "/plugins/plugin-$id/font" string "$ORIGINAL_FONT"
        fi
        ok "Kali widget restored (plugin-$id)"
    fi

    remove_files
    rm -rf "$CONF_DIR"
    panel_start
    ok "ipify removed"
}

# -- Main -----------------------------------------------------
[[ $EUID -ne 0 ]]                     || die "run as your normal user, not sudo"
command -v apt-get >/dev/null         || die "this needs Kali, Debian or Ubuntu"
command -v xfce4-panel >/dev/null     || die "XFCE panel not found"
command -v xfconf-query >/dev/null    || die "xfconf-query not found"
xq -l >/dev/null 2>&1                 || die "run this in a terminal inside your XFCE desktop"

if [[ "$UNINSTALL" == true ]]; then do_uninstall; else do_install; fi
```
