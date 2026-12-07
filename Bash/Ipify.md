# Ipify

VPN IP in the XFCE panel next to the network icon. Click to copy.

- VPN on: green shield + IP
- VPN off: grey shield only (or hidden with `--hide`)

## Install / update

```bash
cd ~/tools/ipify
awk '/<!-- install.sh:start -->/{f=1;next} f&&/^```bash$/{p=1;next} p&&/^```$/{exit} p' README.md > install.sh
chmod +x install.sh

./install.sh                    # default: show icon when VPN is off
./install.sh --hide             # hide completely when VPN is off
./install.sh --show             # back to default
./install.sh --font-size 11
./install.sh --interface tun1   # or: auto
```

Run as normal user, not sudo. Safe to re-run.

## Use

```bash
sudo openvpn ~/Desktop/lab.ovpn   # keep this terminal open
ipify --ip                        # print VPN IP
ipify --copy                      # copy VPN IP
LHOST=$(ipify --ip)
```

Alias: `alias lhost='ipify --ip'`

## Settings

`~/.config/ipify/config` (applies within 1 second):

```bash
sed -i 's/^HIDE_WHEN_OFF=[^ ]*/HIDE_WHEN_OFF=true/'  ~/.config/ipify/config   # hide when off
sed -i 's/^HIDE_WHEN_OFF=[^ ]*/HIDE_WHEN_OFF=false/' ~/.config/ipify/config   # show icon when off
```

Move widget: Panel > Panel Preferences > Items > Generic Monitor > arrows.

## Uninstall

```bash
./install.sh --uninstall
```

Restores Kali's original VPN widget.

## Fixes

- **Nothing shows:** run `ipify`. If it prints markup, run `./install.sh` again.
- **Shows `(genmon)`:** right-click > Properties > untick Label.
- **OpenVPN `No tls-client or tls-server` error:** the `.ovpn` is empty. Check with `ls -l`, then re-download it. Never use `--allow-deprecated-insecure-static-crypto`.
- **Kali's widget shows `VPN: XXX`:** OpenVPN 2.7 DCO. Ipify fixes it, or use `openvpn --disable-dco`.

## Notes

- genmon 4.3 keeps settings in xfconf (`/plugins/plugin-15/...`). Stop the panel before changing them or they get overwritten.
- Check the widget: `xfconf-query -c xfce4-panel -l -v | grep plugin-15`

---

## Source: install.sh

<!-- install.sh:start -->
```bash
#!/usr/bin/env bash
# Ipify - VPN IP in the Kali XFCE panel
# Usage: ./install.sh [--hide|--show] [--font-size N] [--interface IFACE|auto] [--uninstall]
set -euo pipefail

BIN="$HOME/.local/bin/ipify"
ICONS="$HOME/.local/share/icons/hicolor/scalable/apps"
CONF_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/ipify"
CONF="$CONF_DIR/config"
STATE="$CONF_DIR/state"
KALI_WIDGET="/usr/share/kali-themes/xfce4-panel-genmon-vpnip.sh"

HIDE=""; IFACE=""; IFACE_SET=false; FONT_SIZE=12; UNINSTALL=false

die() { echo "error: $*" >&2; exit 1; }
ok()  { echo "  [ok] $*"; }

while (( $# )); do
    case "$1" in
        --hide)      HIDE=true ;;
        --show)      HIDE=false ;;
        --font-size) [[ "${2:-}" =~ ^[0-9]+$ ]] || die "--font-size needs a number"
                     FONT_SIZE="$2"; shift ;;
        --interface) [[ -n "${2:-}" ]] || die "--interface needs a value"
                     IFACE="$2"; IFACE_SET=true; shift ;;
        --uninstall) UNINSTALL=true ;;
        -h|--help)   sed -n '2,3p' "$0"; exit 0 ;;
        *)           die "unknown option: $1" ;;
    esac
    shift
done
[[ "$IFACE" == auto ]] && IFACE=""

# -- xfconf ---------------------------------------------------
xq() { xfconf-query -c xfce4-panel "$@"; }
xset() {   # path type value
    if xq -p "$1" >/dev/null 2>&1; then
        xq -p "$1" -s "$3"
    else
        xq -p "$1" -n -t "$2" -s "$3"
    fi
}

# The panel saves its settings on exit, so stop it before changing them.
panel_stop() {
    xfce4-panel -q 2>/dev/null || true
    for _ in {1..25}; do pgrep -x xfce4-panel >/dev/null || break; sleep 0.2; done
}
panel_start() { pgrep -x xfce4-panel >/dev/null || (setsid xfce4-panel >/dev/null 2>&1 &); }
trap panel_start EXIT

# Prints the id of the genmon widget whose command contains $1
find_widget() {
    local id
    for id in $(xq -l -v | awk '$1 ~ /^\/plugins\/plugin-[0-9]+$/ && $2 == "genmon" {sub(/.*-/, "", $1); print $1}'); do
        if [[ "$(xq -p "/plugins/plugin-$id/command" 2>/dev/null)" == *"$1"* ]]; then
            echo "$id"
            return 0
        fi
    done
    return 0
}

# "Cantarell Medium 11" -> "Cantarell"
system_font() {
    local f
    f="$(xfconf-query -c xsettings -p /Gtk/FontName 2>/dev/null || echo Sans)"
    sed -E 's/ [0-9.]+$//; s/( (Regular|Medium|Bold|Light|Thin|Book|Italic))+$//I' <<<"$f"
}

# -- Files ----------------------------------------------------
write_icons() {
    cat > "$ICONS/ipify-on.svg" <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">
  <path d="M12 2.75 5 5.5v5.25c0 4.4 2.95 8.3 7 9.95 4.05-1.65 7-5.55 7-9.95V5.5z"
        fill="none" stroke="#f0f0f0" stroke-width="1.75" stroke-linejoin="round"/>
  <path d="M10.5 11V9.75a1.5 1.5 0 0 1 3 0V11"
        fill="none" stroke="#f0f0f0" stroke-width="1.5" stroke-linecap="round"/>
  <rect x="9.25" y="11" width="5.5" height="4.25" rx="0.9" fill="#f0f0f0"/>
  <circle cx="18.75" cy="18.75" r="3.4" fill="#22c55e" stroke="#1a1b26" stroke-width="1.5"/>
</svg>
SVG
    cat > "$ICONS/ipify-off.svg" <<'SVG'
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
# ipify - VPN IP for the XFCE panel
#   VPN on : icon + IP (click to copy)
#   VPN off: icon only, or hidden if HIDE_WHEN_OFF=true
# Usage: ipify [--ip | --copy] [IFACE]
set -uo pipefail

SELF="$(readlink -f "$0")"
HIDE_WHEN_OFF=false
INTERFACE=""
CONF="${XDG_CONFIG_HOME:-$HOME/.config}/ipify/config"
[[ -r "$CONF" ]] && source "$CONF"

mode=panel
case "${1:-}" in
    --ip)      mode=ip;   shift ;;
    --copy)    mode=copy; shift ;;
    -h|--help) sed -n '5p' "$SELF"; exit 0 ;;
esac
[[ -n "${1:-}" ]] && INTERFACE="$1"

# First VPN interface with an IPv4 address (works with OpenVPN DCO)
read -r iface cidr < <(
    ip -4 -o addr show 2>/dev/null | while read -r _ i _ c _; do
        if [[ -n "$INTERFACE" ]]; then [[ "$i" == "$INTERFACE" ]] || continue
        else [[ "$i" =~ ^(tun|tap|wg|ppp) ]] || continue; fi
        echo "$i $c"; break
    done
)
iface="${iface:-}"; cidr="${cidr:-}"; addr="${cidr%/*}"

case "$mode" in
    ip)
        [[ -n "$addr" ]] || exit 1
        echo "$addr"
        ;;
    copy)
        [[ -n "$addr" ]] || exit 1
        printf '%s' "$addr" | xclip -selection clipboard
        notify-send -a Ipify -i ipify-on -t 2000 "VPN IP copied" "$addr ($iface)" 2>/dev/null || true
        ;;
    panel)
        if [[ -n "$addr" ]]; then
            echo "<icon>ipify-on</icon>"
            echo "<txt><span font_weight=\"bold\"> $addr</span></txt>"
            printf '<tool>VPN connected\nInterface: %s\nAddress: %s\n\nClick to copy</tool>\n' "$iface" "$cidr"
            echo "<txtclick>$SELF --copy $iface</txtclick>"
            echo "<iconclick>$SELF --copy $iface</iconclick>"
        elif [[ "$HIDE_WHEN_OFF" == true ]]; then
            echo "<txt></txt>"
        else
            echo "<icon>ipify-off</icon>"
            echo "<txt></txt>"
            echo "<tool>VPN disconnected</tool>"
        fi
        ;;
esac
SCRIPT
    chmod +x "$BIN"
}

# Rewrites the config, keeping existing values unless a flag overrides them
write_config() {
    local hide=false iface=""
    if [[ -f "$CONF" ]]; then
        hide="$(sed -n 's/^HIDE_WHEN_OFF=\([^ ]*\).*/\1/p' "$CONF")"
        iface="$(sed -n 's/^INTERFACE=\([^ ]*\).*/\1/p' "$CONF")"
    fi
    [[ -n "$HIDE" ]]           && hide="$HIDE"
    [[ "$IFACE_SET" == true ]] && iface="$IFACE"
    cat > "$CONF" <<EOF
# Ipify config - changes apply within 1 second
HIDE_WHEN_OFF=${hide:-false}   # true = hide completely when VPN is off
INTERFACE=$iface               # empty = auto (tun*, tap*, wg*, ppp*)
EOF
}

# -- Install --------------------------------------------------
do_install() {
    [[ $EUID -ne 0 ]] || die "run as your normal user, not sudo"
    command -v xfconf-query >/dev/null || die "XFCE not found"

    local missing=() p
    for p in xfce4-genmon-plugin xclip libnotify-bin; do
        dpkg -s "$p" >/dev/null 2>&1 || missing+=("$p")
    done
    (( ${#missing[@]} )) && sudo apt-get install -y "${missing[@]}"

    mkdir -p "$(dirname "$BIN")" "$ICONS" "$CONF_DIR"
    write_icons; write_script; write_config
    ok "files installed"

    local font id
    font="$(system_font) Bold $FONT_SIZE"
    panel_stop

    id="$(find_widget "$BIN")"
    [[ -n "$id" ]] || id="$(find_widget vpn-status)"   # old version
    if [[ -z "$id" ]]; then
        id="$(find_widget xfce4-panel-genmon-vpnip)"
        [[ -n "$id" ]] || die "no VPN widget found. Add a Generic Monitor with command $BIN, then re-run."
        printf 'PLUGIN_ID=%s\nORIGINAL_FONT=%q\n' "$id" \
            "$(xq -p "/plugins/plugin-$id/font" 2>/dev/null || true)" > "$STATE"
    fi
    [[ -f "$STATE" ]] || echo "PLUGIN_ID=$id" > "$STATE"

    local p="/plugins/plugin-$id"
    xset "$p/command"       string "$BIN"
    xset "$p/use-label"     bool   false
    xset "$p/update-period" int    1000
    xset "$p/font"          string "$font"

    # leftovers from older versions
    rm -f "$HOME/.local/bin/vpn-status" "$ICONS"/vpn-indicator-*.svg "$ICONS"/vpn-shield-*.svg \
          "${XDG_CONFIG_HOME:-$HOME/.config}/xfce4/panel/genmon-$id.rc"
    rm -rf "${XDG_CONFIG_HOME:-$HOME/.config}/vpn-indicator"

    panel_start
    ok "widget plugin-$id -> $BIN ($font)"
    ok "when VPN is off: $(grep -q '^HIDE_WHEN_OFF=true' "$CONF" && echo hidden || echo icon only)"
    echo "  VPN IP: $("$BIN" --ip || echo 'not connected')"
}

# -- Uninstall ------------------------------------------------
do_uninstall() {
    local PLUGIN_ID="" ORIGINAL_FONT=""
    [[ -f "$STATE" ]] && source "$STATE"
    panel_stop
    if [[ -n "$PLUGIN_ID" ]]; then
        xset "/plugins/plugin-$PLUGIN_ID/command" string "$KALI_WIDGET"
        [[ -n "$ORIGINAL_FONT" ]] && xset "/plugins/plugin-$PLUGIN_ID/font" string "$ORIGINAL_FONT"
        ok "restored Kali widget (plugin-$PLUGIN_ID)"
    fi
    rm -f "$BIN" "$ICONS/ipify-on.svg" "$ICONS/ipify-off.svg"
    rm -rf "$CONF_DIR"
    panel_start
    ok "ipify removed"
}

if [[ "$UNINSTALL" == true ]]; then do_uninstall; else do_install; fi
```
<!-- install.sh:end -->
