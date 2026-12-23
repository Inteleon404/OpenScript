# Ipify

Shows your VPN IP in the XFCE panel on Kali Linux. Click it to copy.

- **VPN on:** VPN icon + IP address
- **VPN off:** hidden, or an icon with `--show`
- **Icons:** the original Ipify shield, your theme's icon, Kali's icon, any icon on your system, or your own file

## Install / update

This takes `install.sh` out of this file, checks it, then runs it:

```bash
cd ~/tools/ipify
awk '/^<!-- install.sh:start -->$/{f=1;next} f&&/^```bash$/{p=1;next} p&&/^```$/{exit} p' README.md > install.sh.new
[ -s install.sh.new ] && bash -n install.sh.new && mv install.sh.new install.sh && chmod +x install.sh && ./install.sh
```

Run it as your normal user, not with sudo, from a terminal inside XFCE. It is safe to run again: old files are replaced and your settings are kept.

To get the original Ipify look (green dot = on, red dot = off):

```bash
./install.sh --icon classic --show
```

## All options

| Option | What it does |
|---|---|
| `--icon theme` | VPN icon of the current icon theme (default) |
| `--icon classic` | Original Ipify shield: green dot = on, red dot = off |
| `--icon kali` | VPN icon of Kali's default theme |
| `--icon NUMBER` | An icon from the last `--icons` list |
| `--icon FILE` | Your own `.svg` or `.png` file |
| `--icons` | List all VPN icons with numbers and open a gallery |
| `--icons WORD` | The same for another word, such as `lock` |
| `--hide` | Show nothing when the VPN is off (default) |
| `--show` | Show an icon when the VPN is off |
| `--font-size N` | Text size, 1-99 (default: 12) |
| `--interface NAME` | Use one interface, such as `tun1` |
| `--interface auto` | Detect the interface (default) |
| `--uninstall` | Remove Ipify |
| `-h`, `--help` | Show help |

Options can be combined:

```bash
./install.sh --icon classic --show --font-size 11
./install.sh --icon kali --hide --interface tun1
```

## Choose an icon

1. Open the gallery:

   ```bash
   ./install.sh --icons
   ```

2. Use the number you like:

   ```bash
   ./install.sh --icon 12
   ```

Search for other kinds of icons:

```bash
./install.sh --icons lock
./install.sh --icons shield
./install.sh --icons network
```

Use your own file:

```bash
./install.sh --icon ~/Pictures/my-icon.svg
```

- Numbers belong to the last list you opened.
- An icon chosen by number or file is copied, so it stays the same if you change or remove its theme.
- With `--icon theme`, run `./install.sh` again after changing your theme.

## Use

Connect to your VPN and keep that terminal open:

```bash
sudo openvpn ~/Desktop/lab.ovpn
```

The IP appears in the panel. Click it to copy.

| Command | What it does |
|---|---|
| `ipify --ip` | Print the VPN IP |
| `ipify --copy` | Copy the VPN IP |
| `ipify --ip tun1` | Print the IP of one interface |
| `ipify --copy tun1` | Copy the IP of one interface |
| `ipify --help` | Show usage |
| `LHOST=$(ipify --ip)` | Use the IP in a variable |

If the shell says `command not found`, use `~/.local/bin/ipify`.

Optional alias: `alias lhost='ipify --ip'`

## Settings

File: `~/.config/ipify/config`

| Setting | Values | How to change it |
|---|---|---|
| `HIDE_WHEN_OFF` | `true` or `false` | Edit the file; applies within 1 second |
| `INTERFACE` | Interface name, or empty for auto | Edit the file; applies within 1 second |
| `ICON`, `ICON_OFF`, `ICON_MODE` | Set by the installer | `./install.sh --icon ...` |
| `FONT_SIZE` | Set by the installer | `./install.sh --font-size N` |

Auto mode uses the first `tun*`, `tap*`, `wg*` or `ppp*` interface that has an IPv4 address.

**Move the widget:** Panel > Panel Preferences > Items > Generic Monitor > arrows.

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
| `xdg-utils` | Opening the icon gallery |
| `adwaita-icon-theme` | Fallback icon, or the VPN-off icon |
| `kali-themes` | Only for `--icon kali`, if its icon is missing |

If the panel has no VPN widget, the installer adds one.

## Uninstall

```bash
./install.sh --uninstall
```

This restores Kali's original VPN widget. If the installer added the widget itself, it is removed instead. Installed packages are kept.

## Troubleshooting

- **Nothing shows:** by default nothing is shown while the VPN is off. Check with `~/.local/bin/ipify --ip`. If it prints an IP, run `./install.sh` again.
- **Wrong icon:** run `./install.sh --icons` and pick another one, or go back with `./install.sh --icon classic`.
- **`unknown option: --icon`:** `install.sh` is an old version. Follow "Install / update" again.
- **Gallery does not open:** open `~/.config/ipify/icons.html` in your browser.
- **Shows `(genmon)`:** right-click > Properties > untick Label.
- **The panel disappeared:** run `setsid xfce4-panel >/dev/null 2>&1 &`
- **OpenVPN `No tls-client or tls-server` error:** the `.ovpn` file may be empty. Check with `ls -l`, then download it again. Do not use `--allow-deprecated-insecure-static-crypto`.

---

## Source: install.sh

<!-- install.sh:start -->
```bash
#!/usr/bin/env bash
# Ipify - VPN IP in the Kali XFCE panel
# Run ./install.sh --help for all options
set -euo pipefail

BIN="$HOME/.local/bin/ipify"
CONF_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/ipify"
CONF="$CONF_DIR/config"
STATE="$CONF_DIR/state"
ICON_LIST="$CONF_DIR/icons.list"
GALLERY="$CONF_DIR/icons.html"
USER_ICONS="$HOME/.local/share/icons/hicolor"
ICON_DIR="$USER_ICONS/scalable/apps"
KALI_ICON="/usr/share/icons/Flat-Remix-Blue-Dark/panel/network-vpn-symbolic.svg"
KALI_WIDGET="/usr/share/kali-themes/xfce4-panel-genmon-vpnip.sh"
MAX_ICONS=300

ACTION=install; HIDE=""; ICON_CHOICE=""; ICON_WORD=vpn
IFACE=""; IFACE_SET=false; FONT_SIZE=""; PANEL_STOPPED=false
ICON_NAME=""; ICON_MODE=""; ICON_OFF="network-vpn-disconnected-symbolic"

die() { echo "error: $*" >&2; exit 1; }
ok()  { echo "  [ok] $*"; }

usage() {
    cat <<'EOF'
Ipify - VPN IP in the XFCE panel

Usage: ./install.sh [options]

Icons:
  --icons [WORD]     list icons with numbers and open a gallery
                     (default word: vpn; try: lock, shield, network)
  --icon theme       VPN icon of the current icon theme (default)
  --icon classic     original Ipify shield (green = on, red = off)
  --icon kali        VPN icon of Kali's default theme
  --icon NUMBER      an icon from the last --icons list
  --icon FILE        your own .svg or .png file

Panel:
  --hide             show nothing when the VPN is off (default)
  --show             show an icon when the VPN is off
  --font-size N      text size (default: 12)
  --interface NAME   use one interface, such as tun1
  --interface auto   detect the interface (default)

Other:
  --uninstall        remove Ipify
  -h, --help         show this help

Examples:
  ./install.sh --icons
  ./install.sh --icon 12
  ./install.sh --icon classic --show
EOF
}

# -- Options --------------------------------------------------
while (( $# )); do
    case "$1" in
        --hide)      HIDE=true ;;
        --show)      HIDE=false ;;
        --icons)     ACTION=icons
                     if [[ -n "${2:-}" && "$2" != -* ]]; then
                         [[ "$2" =~ ^[A-Za-z0-9_-]+$ ]] || die "--icons needs a simple word, such as lock"
                         ICON_WORD="$2"; shift
                     fi ;;
        --icon)      [[ -n "${2:-}" && "$2" != -* ]] || die "--icon needs: theme, classic, kali, a number or a file"
                     ICON_CHOICE="$2"; shift ;;
        --font-size) [[ "${2:-}" =~ ^[1-9][0-9]?$ ]] || die "--font-size needs a number (1-99)"
                     FONT_SIZE="$2"; shift ;;
        --interface) [[ "${2:-}" =~ ^[A-Za-z0-9_.-]+$ ]] || die "--interface needs a name, or auto"
                     IFACE="$2"; IFACE_SET=true; shift ;;
        --uninstall) ACTION=uninstall ;;
        -h|--help)   usage; exit 0 ;;
        *)           die "unknown option: $1 (see --help)" ;;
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

# -- Icons ----------------------------------------------------
classic_on() {
    cat <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">
  <path d="M12 2.75 5 5.5v5.25c0 4.4 2.95 8.3 7 9.95 4.05-1.65 7-5.55 7-9.95V5.5z"
        fill="none" stroke="#f0f0f0" stroke-width="1.75" stroke-linejoin="round"/>
  <path d="M10.5 11V9.75a1.5 1.5 0 0 1 3 0V11"
        fill="none" stroke="#f0f0f0" stroke-width="1.5" stroke-linecap="round"/>
  <rect x="9.25" y="11" width="5.5" height="4.25" rx="0.9" fill="#f0f0f0"/>
  <circle cx="18.75" cy="18.75" r="3.4" fill="#22c55e" stroke="#1a1b26" stroke-width="1.5"/>
</svg>
SVG
}

classic_off() {
    cat <<'SVG'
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

current_theme() {
    xfconf-query -c xsettings -p /Net/IconThemeName 2>/dev/null || echo Adwaita
}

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

# Removes the icons Ipify has copied or created
clear_icons() {
    rm -f "$ICON_DIR"/ipify-on.svg "$ICON_DIR"/ipify-off.svg "$ICON_DIR"/ipify-lock-symbolic.svg \
          "$ICON_DIR"/ipify-custom.* "$ICON_DIR"/ipify-custom-symbolic.*
}

# Copies one icon file so it no longer depends on its theme
use_icon_file() {   # file
    local ext="${1##*.}" name=ipify-custom tmp
    ext="${ext,,}"
    # GTK recolours "-symbolic" SVGs to match the panel text
    if [[ "$1" == *-symbolic.svg ]]; then name=ipify-custom-symbolic; fi
    tmp="$(mktemp)"
    cp -L "$1" "$tmp"
    mkdir -p "$ICON_DIR"
    clear_icons
    mv "$tmp" "$ICON_DIR/$name.$ext"
    chmod 644 "$ICON_DIR/$name.$ext"
    ICON_NAME="$name"
}

use_theme_icon() {
    local theme
    theme="$(current_theme)"
    if theme_has "$theme" network-vpn-symbolic; then
        ICON_NAME=network-vpn-symbolic
    elif theme_has "$theme" network-vpn; then
        ICON_NAME=network-vpn
    else
        need adwaita-icon-theme
        ICON_NAME=network-vpn-symbolic
    fi
    clear_icons
    ICON_MODE=theme
}

pick_icon() {
    local choice="$ICON_CHOICE" file=""

    # No --icon given: keep the current choice
    if [[ -z "$choice" ]]; then
        choice="$(conf_get ICON_MODE)"
        if [[ -z "$choice" && "$(conf_get ICON)" == ipify-lock-symbolic ]]; then choice=kali; fi
        if [[ "$choice" == file ]]; then
            ICON_NAME="$(conf_get ICON)"
            if [[ -f "$ICON_DIR/$ICON_NAME.svg" || -f "$ICON_DIR/$ICON_NAME.png" ]]; then
                ICON_MODE=file
                return 0
            fi
            echo "  warning: the chosen icon is gone, using the theme icon" >&2
            choice=theme
        fi
        choice="${choice:-theme}"
    fi

    case "$choice" in
        theme)
            use_theme_icon
            ;;
        kali)
            [[ -f "$KALI_ICON" ]] || need kali-themes
            [[ -f "$KALI_ICON" ]] || die "Kali icon not found: $KALI_ICON"
            use_icon_file "$KALI_ICON"
            ICON_MODE=kali
            ;;
        classic)
            mkdir -p "$ICON_DIR"
            clear_icons
            classic_on  > "$ICON_DIR/ipify-on.svg"
            classic_off > "$ICON_DIR/ipify-off.svg"
            ICON_NAME=ipify-on
            ICON_OFF=ipify-off
            ICON_MODE=classic
            ;;
        *)
            if [[ "$choice" =~ ^[1-9][0-9]*$ ]]; then
                [[ -f "$ICON_LIST" ]] || die "run ./install.sh --icons first"
                file="$(sed -n "${choice}p" "$ICON_LIST")"
                [[ -n "$file" ]] || die "no icon number $choice in the last list"
            else
                file="$choice"
            fi
            [[ -f "$file" ]] || die "icon file not found: $file"
            [[ "${file,,}" =~ \.(svg|png)$ ]] || die "the icon must be a .svg or .png file"
            use_icon_file "$file"
            ICON_MODE=file
            ;;
    esac
    touch "$USER_ICONS" 2>/dev/null || true
}

# Lists matching icons, skipping identical files
find_icons() {   # word
    local roots=() dir
    for dir in /usr/share/icons /usr/share/pixmaps "$HOME/.local/share/icons" "$HOME/.icons"; do
        if [[ -d "$dir" ]]; then roots+=("$dir"); fi
    done
    (( ${#roots[@]} )) || return 0
    find -L "${roots[@]}" -type f -iname "*$1*" \( -iname '*.svg' -o -iname '*.png' \) \
         ! -name 'ipify-*' -print0 2>/dev/null \
        | sort -z | xargs -0 -r md5sum 2>/dev/null | awk '!seen[$1]++ {print substr($0, 35)}'
}

do_icons() {
    local files=() total i url
    need xdg-utils
    mkdir -p "$CONF_DIR"
    echo "  Searching for \"$ICON_WORD\" icons..."
    mapfile -t files < <(find_icons "$ICON_WORD")
    total=${#files[@]}
    (( total )) || die "no icons found for: $ICON_WORD"
    files=("${files[@]:0:MAX_ICONS}")
    printf '%s\n' "${files[@]}" > "$ICON_LIST"

    {
        cat <<'EOF'
<!doctype html><meta charset="utf-8"><title>Ipify icons</title>
<style>
body{background:#23252e;color:#eee;font:15px sans-serif;margin:24px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px}
.card{background:#2f323d;border-radius:8px;padding:12px;overflow-wrap:anywhere}
.pic{background:#777;border-radius:6px;padding:12px;text-align:center}
.pic img,.pic svg{width:48px;height:48px;object-fit:contain}
code{display:block;margin:10px 0 6px;color:#7dd3fc;user-select:all}
small{color:#aab}
</style>
<h1>Ipify icons</h1>
<p>Run the blue command in the folder that has install.sh.</p>
<div class="grid">
EOF
        echo '<div class="card"><div class="pic">'
        classic_on
        classic_off
        echo '</div><code>./install.sh --icon classic</code><small>Original Ipify icon: on and off</small></div>'
        for i in "${!files[@]}"; do
            url="${files[i]}"
            url="${url//\%/%25}"; url="${url//\#/%23}"; url="${url//\?/%3F}"; url="${url// /%20}"
            printf '<div class="card"><div class="pic"><img loading="lazy" alt="" src="file://%s"></div><code>./install.sh --icon %d</code><small>%s</small></div>\n' \
                "$url" "$((i + 1))" "${files[i]}"
        done
        echo '</div>'
    } > "$GALLERY"

    for i in "${!files[@]}"; do
        printf '%4d  %s\n' "$((i + 1))" "${files[i]}"
    done
    if (( total > MAX_ICONS )); then
        echo "  Showing the first $MAX_ICONS of $total. Use a longer word to narrow it down."
    fi
    echo
    echo "  Gallery: $GALLERY"
    echo "  Use one: ./install.sh --icon NUMBER"
    (xdg-open "$GALLERY" >/dev/null 2>&1 &)
}

# -- Files ----------------------------------------------------
conf_get() {
    if [[ -f "$CONF" ]]; then
        sed -n "s/^$1=\([^ ]*\).*/\1/p" "$CONF" | tail -n 1
    fi
}

# Keeps existing settings unless an option overrides them
write_config() {
    local hide iface size
    hide="$(conf_get HIDE_WHEN_OFF)"
    iface="$(conf_get INTERFACE)"
    size="$(conf_get FONT_SIZE)"
    if [[ -n "$HIDE" ]]; then hide="$HIDE"; fi
    if [[ "$IFACE_SET" == true ]]; then iface="$IFACE"; fi
    FONT_SIZE="${FONT_SIZE:-${size:-12}}"
    cat > "$CONF" <<EOF
# Ipify config
# These two apply within 1 second:
# HIDE_WHEN_OFF: true = show nothing when the VPN is off
# INTERFACE: empty = auto (tun*, tap*, wg*, ppp*)
HIDE_WHEN_OFF=${hide:-true}
INTERFACE=$iface
# Change these with install.sh:
ICON=$ICON_NAME
ICON_OFF=$ICON_OFF
ICON_MODE=$ICON_MODE
FONT_SIZE=$FONT_SIZE
EOF
}

write_script() {
    cat > "$BIN" <<'SCRIPT'
#!/usr/bin/env bash
# ipify - VPN IP for the XFCE panel
# Usage: ipify [--ip | --copy] [IFACE]
# To change the icon: ./install.sh --icons
set -uo pipefail

SELF="$(readlink -f "$0")"
HIDE_WHEN_OFF=true
INTERFACE=""
ICON="network-vpn-symbolic"
ICON_OFF="network-vpn-disconnected-symbolic"
CONF="${XDG_CONFIG_HOME:-$HOME/.config}/ipify/config"
[[ -r "$CONF" ]] && source "$CONF"

mode=panel
case "${1:-}" in
    --ip)      mode=ip;   shift ;;
    --copy)    mode=copy; shift ;;
    -h|--help) sed -n '3,4p' "$SELF"; exit 0 ;;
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
            echo "<icon>$ICON_OFF</icon>"
            echo "<txt></txt>"
            echo "<tool>VPN disconnected</tool>"
        fi
        ;;
esac
SCRIPT
    chmod +x "$BIN"
}

# Removes the installed program and files from older versions
remove_files() {
    rm -f "$BIN" "$HOME/.local/bin/vpn-status" \
          "$ICON_DIR"/vpn-indicator-*.svg "$ICON_DIR"/vpn-shield-*.svg
    rm -rf "${XDG_CONFIG_HOME:-$HOME/.config}/vpn-indicator"
}

# -- Install --------------------------------------------------
do_install() {
    need xfce4-genmon-plugin xclip libnotify-bin iproute2 procps
    ok "required packages ready"

    mkdir -p "$(dirname "$BIN")" "$CONF_DIR"
    pick_icon
    write_config
    if [[ "$(conf_get HIDE_WHEN_OFF)" == false && "$ICON_MODE" != classic ]]; then
        need adwaita-icon-theme
    fi
    remove_files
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
    ok "icon: $ICON_MODE ($ICON_NAME)"
    ok "hidden when VPN is off: $(conf_get HIDE_WHEN_OFF)"
    echo "  VPN IP: $("$BIN" --ip || echo 'not connected')"
    echo "  Other icons: ./install.sh --icons"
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
    clear_icons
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

case "$ACTION" in
    install)   do_install ;;
    icons)     do_icons ;;
    uninstall) do_uninstall ;;
esac
```
