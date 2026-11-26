# `cwd` — Current Working Directory

A fast, zero-dependency Bash utility that renders your current working directory as a clean breadcrumb trail with a highlighted active folder badge and contextual metadata tags.

---

## Features

- **Active Folder Highlighting:** Displays the current directory in a high-contrast pill badge by default (`--pill`), with `--underline`, `--bold`, and `--no-color` (`[folder]`) fallback modes.
- **Smart Path Compression:** Shortens `$HOME` to `~` and dims parent directory segments so your current location stands out immediately.
- **Context-Aware Location Tags:** Automatically recognizes `home`, `bughunt`, `workspace`, `downloads`, `desktop`, `documents`, `user config`, `local data`, `system config`, `logs`, `web root`, `opt`, and `temp`.
- **Project & Stack Detection:** Detects `go`, `rust`, `node`, `python`, `c/make`, `php`, `jvm`, `docker`, `terraform`, and `deb-pkg` environments from directory contents.
- **Git & VCS Status:** Shows active branch, uncommitted changes (`*`), upstream ahead/behind counts (`↑N` / `↓N`), plus `svn` and `hg` repositories.
- **Filesystem Signals:** Displays file and directory counts (`<n>f <n>d`), hidden dot-entries (`(<n>.)`), read-only status (`ro`), and sticky-bit flags (`sticky`).

---

## Installation

```bash
mkdir -p ~/.local/bin

cat > ~/.local/bin/cwd <<'EOF'
#!/usr/bin/env bash
set -euo pipefail

USE_COLOR=1
SHOW_GIT=1
SHOW_META=1
COMPACT=0
HIGHLIGHT_STYLE="pill" # pill | underline | bold

print_help() {
    cat <<'HELP'
Usage: cwd [options]

Options:
  --pill         Highlight active folder with a subtle background badge (default)
  --underline    Highlight active folder with bold underlined text
  --bold         Highlight active folder with bold white text only
  --no-meta      Hide context tags and show only the path breadcrumb
  --no-git       Skip Git repository inspection
  --no-color     Disable ANSI colors
  --compact      Single-line output without surrounding blank lines
  -h, --help     Show this help message
HELP
}

parse_args() {
    while (( $# > 0 )); do
        case "$1" in
            --pill)      HIGHLIGHT_STYLE="pill" ;;
            --underline) HIGHLIGHT_STYLE="underline" ;;
            --bold)      HIGHLIGHT_STYLE="bold" ;;
            --no-meta)   SHOW_META=0 ;;
            --no-git)    SHOW_GIT=0 ;;
            --no-color)  USE_COLOR=0 ;;
            --compact)   COMPACT=1 ;;
            -h|--help)   print_help; exit 0 ;;
            *)
                printf 'cwd: unknown option: %s\n' "$1" >&2
                print_help >&2
                exit 1
                ;;
        esac
        shift
    done
}

setup_colors() {
    if (( USE_COLOR == 1 )) && [[ -t 1 ]]; then
        RED=$'\033[1;31m'
        DIM=$'\033[2;37m'
        GRAY=$'\033[90m'
        BOLD=$'\033[1;37m'
        UNDERLINE=$'\033[1;4;37m'
        PILL=$'\033[1;97;48;5;238m'
        CYAN=$'\033[0;36m'
        YELLOW=$'\033[0;33m'
        GREEN=$'\033[0;32m'
        MAGENTA=$'\033[0;35m'
        RESET=$'\033[0m'
    else
        RED=''
        DIM=''
        GRAY=''
        BOLD=''
        UNDERLINE=''
        PILL=''
        CYAN=''
        YELLOW=''
        GREEN=''
        MAGENTA=''
        RESET=''
    fi
}

is_under_path() {
    local target="$1"
    local base="$2"
    [[ -n "$base" && ( "$target" == "$base" || "$target" == "${base%/}/"* ) ]]
}

has_any_file() {
    local f
    for f in "$@"; do
        [[ -f "$f" ]] && return 0
    done
    return 1
}

has_any_dir() {
    local d
    for d in "$@"; do
        [[ -d "$d" ]] && return 0
    done
    return 1
}

format_active_segment() {
    local name="$1"
    if (( USE_COLOR == 0 )) || [[ ! -t 1 ]]; then
        printf '[%s]' "$name"
        return
    fi

    case "$HIGHLIGHT_STYLE" in
        pill)
            printf '%s %s %s' "$PILL" "$name" "$RESET"
            ;;
        underline)
            printf '%s%s%s' "$UNDERLINE" "$name" "$RESET"
            ;;
        *)
            printf '%s%s%s' "$BOLD" "$name" "$RESET"
            ;;
    esac
}

print_path() {
    local dir="$1"
    local home="$2"

    if [[ -n "$home" && "$dir" == "$home" ]]; then
        printf '  %s~%s' "$RED" "$RESET"
        return
    fi

    local rel
    if [[ -n "$home" && "$dir" == "${home%/}/"* ]]; then
        printf '  %s~%s' "$RED" "$RESET"
        rel="${dir#"$home"/}"
    else
        printf '  %s/%s' "$RED" "$RESET"
        rel="${dir#/}"
    fi

    IFS='/' read -r -a parts <<< "$rel"
    local clean_parts=()
    local part
    for part in "${parts[@]}"; do
        [[ -n "$part" ]] && clean_parts+=("$part")
    done

    local last=$(( ${#clean_parts[@]} - 1 ))
    local i
    for i in "${!clean_parts[@]}"; do
        part="${clean_parts[$i]}"
        printf ' %s›%s ' "$GRAY" "$RESET"
        if (( i == last )); then
            format_active_segment "$part"
        else
            printf '%s%s%s' "$DIM" "$part" "$RESET"
        fi
    done
}

collect_location_tags() {
    local dir="$1"
    local home="$2"
    local -n out_tags=$3

    if [[ -n "$home" && "$dir" == "$home" ]]; then
        out_tags+=("home")
    elif is_under_path "$dir" "$home/BackStation/BugHunt"; then
        out_tags+=("bughunt")
    elif is_under_path "$dir" "$home/BackStation"; then
        out_tags+=("workspace")
    elif is_under_path "$dir" "$home/Downloads"; then
        out_tags+=("downloads")
    elif is_under_path "$dir" "$home/Desktop"; then
        out_tags+=("desktop")
    elif is_under_path "$dir" "$home/Documents"; then
        out_tags+=("documents")
    elif is_under_path "$dir" "$home/.config"; then
        out_tags+=("user config")
    elif is_under_path "$dir" "$home/.local"; then
        out_tags+=("local data")
    elif is_under_path "$dir" "/etc"; then
        out_tags+=("system config")
    elif is_under_path "$dir" "/var/log"; then
        out_tags+=("logs")
    elif is_under_path "$dir" "/var/www"; then
        out_tags+=("web root")
    elif is_under_path "$dir" "/opt"; then
        out_tags+=("opt")
    elif is_under_path "$dir" "/tmp" || is_under_path "$dir" "/var/tmp"; then
        out_tags+=("temp")
    fi
}

collect_stack_tags() {
    local -n out_tags=$1

    has_any_file "go.mod"                                           && out_tags+=("go") || true
    has_any_file "Cargo.toml"                                     && out_tags+=("rust") || true
    has_any_file "package.json"                                   && out_tags+=("node") || true
    has_any_file "pyproject.toml" "requirements.txt" "setup.py"   && out_tags+=("python") || true
    has_any_file "Makefile" "CMakeLists.txt"                      && out_tags+=("c/make") || true
    has_any_file "composer.json"                                  && out_tags+=("php") || true
    has_any_file "pom.xml" "build.gradle" "build.gradle.kts"      && out_tags+=("jvm") || true
    has_any_file "Dockerfile" "docker-compose.yml" "compose.yaml" && out_tags+=("docker") || true
    if has_any_dir ".terraform" || has_any_file "main.tf"; then
        out_tags+=("terraform")
    fi
    has_any_dir "debian"                                          && out_tags+=("deb-pkg") || true
}

collect_git_tags() {
    local -n out_tags=$1
    (( SHOW_GIT == 0 )) && return 0

    if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
        local branch dirty ahead_behind status_porcelain
        branch="$(git symbolic-ref --short HEAD 2>/dev/null || git rev-parse --short HEAD 2>/dev/null || printf 'HEAD')"
        status_porcelain="$(git status --porcelain 2>/dev/null || true)"
        dirty=""
        [[ -n "$status_porcelain" ]] && dirty="*"

        local git_label="${CYAN}git:${branch}${dirty}${GRAY}"

        if git rev-parse --abbrev-ref '@{upstream}' >/dev/null 2>&1; then
            ahead_behind="$(git rev-list --left-right --count '@{upstream}...HEAD' 2>/dev/null || true)"
            if [[ -n "$ahead_behind" ]]; then
                local behind ahead
                read -r behind ahead <<< "$ahead_behind"
                (( ahead > 0 ))  && git_label+=" ${GREEN}↑${ahead}${GRAY}"
                (( behind > 0 )) && git_label+=" ${MAGENTA}↓${behind}${GRAY}"
            fi
        fi

        out_tags+=("$git_label")
    elif [[ -d ".svn" ]]; then
        out_tags+=("svn")
    elif [[ -d ".hg" ]]; then
        out_tags+=("hg")
    fi
}

collect_fs_tags() {
    local dir="$1"
    local -n out_tags=$2

    local files=0 dirs=0 hidden=0 entry base
    shopt -s nullglob dotglob
    for entry in ./*; do
        base="${entry#./}"
        [[ "$base" == "." || "$base" == ".." ]] && continue
        [[ "$base" == .* ]] && hidden=$((hidden + 1))
        if [[ -d "$entry" && ! -L "$entry" ]]; then
            dirs=$((dirs + 1))
        elif [[ -e "$entry" || -L "$entry" ]]; then
            files=$((files + 1))
        fi
    done
    shopt -u nullglob dotglob

    local counts="${files}f ${dirs}d"
    (( hidden > 0 )) && counts+=" (${hidden}.)"
    out_tags+=("$counts")

    [[ ! -w "$dir" ]] && out_tags+=("${YELLOW}ro${GRAY}")
    [[ -k "$dir" ]] && out_tags+=("${YELLOW}sticky${GRAY}")
}

main() {
    parse_args "$@"
    setup_colors

    local dir="${PWD:-$(pwd)}"
    local home="${HOME:-}"
    local tags=()

    (( COMPACT == 0 )) && printf '\n'
    print_path "$dir" "$home"

    if (( SHOW_META == 1 )); then
        collect_location_tags "$dir" "$home" tags
        collect_stack_tags tags
        collect_git_tags tags
        collect_fs_tags "$dir" tags

        if (( ${#tags[@]} > 0 )); then
            local joined="${tags[0]}"
            local i
            for (( i=1; i<${#tags[@]}; i++ )); do
                joined+=" · ${tags[$i]}"
            done
            printf '  %s│%s  %s%s%s' "$GRAY" "$RESET" "$GRAY" "$joined" "$RESET"
        fi
    fi

    if (( COMPACT == 1 )); then
        printf '\n'
    else
        printf '\n\n'
    fi
}

main "$@"
EOF

chmod +x ~/.local/bin/cwd

```

Make sure `~/.local/bin` is in your `$PATH` (`export PATH="$HOME/.local/bin:$PATH"`).

---

## Usage

```bash
cwd [options]

```

| Option | Description |
| --- | --- |
| `--pill` | Highlight the active folder with a subtle background badge *(default)* |
| `--underline` | Highlight the active folder with bold underlined text |
| `--bold` | Highlight the active folder with bold white text only |
| `--no-meta` | Hide context tags and display only the path breadcrumb |
| `--no-git` | Skip Git repository inspection for instant output on huge repos |
| `--no-color` | Disable ANSI escape codes and wrap the active folder in `[brackets]` |
| `--compact` | Print a single line without leading or trailing blank lines |
| `-h`, `--help` | Show usage and option reference |

---

## Example Output

```text
  ~ › BackStation › BugHunt › Intigriti › [ BBP ]  │  bughunt · 0f 2d
  ~ › tools › [ corsight ]  │  python · git:main* ↑1 · 9f 3d (2.)
  / › etc › [ nginx ]  │  system config · 6f 3d · ro

```

---

## Visual & Tag Legend

| Element | Meaning |
| --- | --- |
| **Root Prefix (`~` / `/`)** | Bold red `~` when inside `$HOME`, or `/` for system paths |
| **Parent Segments** | Dimmed directory names separated by `›` |
| **Active Folder** | Highlighted in a dark pill badge (`--pill`), underlined (`--underline`), or bold (`--bold`) so your current working directory stands out immediately |
| **Location Tags** | `home`, `bughunt`, `workspace`, `downloads`, `desktop`, `documents`, `user config`, `local data`, `system config`, `logs`, `web root`, `opt`, `temp` |
| **Stack Tags** | `go`, `rust`, `node`, `python`, `c/make`, `php`, `jvm`, `docker`, `terraform`, `deb-pkg` |
| **VCS Status** | `git:<branch>` (`*` = dirty working tree, `↑N` = commits ahead, `↓N` = commits behind), `svn`, `hg` |
| **Filesystem Info** | `<n>f` = files/symlinks, `<n>d` = directories, `(<n>.)` = hidden entries, `ro` = read-only, `sticky` = sticky bit set |

