#!/bin/sh
# Run from the checkout root. Make supplies the operation and optional PREFIX.
set -u

message() {
    level=$1
    text=$2
    # The optional path is indivisible. Align it with the message if it wraps.
    width=$((8 + ${#level}))
    if [ "$#" -ge 3 ]; then
        if [ $((width + ${#text} + 1 + ${#3})) -gt 60 ]; then
            text=$(printf '%s\n%*s%s' "$text" "$width" '' "$3")
        else
            text="$text $3"
        fi
    fi
    if [ "$#" -ge 4 ]; then
        text=$(printf '%s\n%*s%s' "$text" "$width" '' "$4")
    fi
    if [ -t 1 ] && [ -z "${NO_COLOR+x}" ] &&
        colors=$(tput colors 2>/dev/null) && [ "$colors" -ge 8 ] 2>/dev/null; then
        case $level in
            info) color=34 ;;
            warn) color=33 ;;
            error) color=31 ;;
        esac
        printf '\033[%sm[ai4X|%s]\033[0m %s\n' "$color" "$level" "$text"
    else
        printf '[ai4X|%s] %s\n' "$level" "$text"
    fi
}

fail() {
    message error "$@" >&2
    exit 1
}

prefix=${PREFIX-/usr/local}
case $prefix in
    *[[:cntrl:]]*) fail 'PREFIX contains a control character.' ;;
    /*) ;;
    *) fail 'Use an absolute directory for PREFIX.' ;;
esac
bindir=${prefix%/}/bin
target=$bindir/ai4x

case ${1:-} in
    install)
        command -v cabal >/dev/null 2>&1 || fail 'Cabal is required. See INSTALL.md.'
        message info 'Building ai4x.'
        sh utl/cabal.sh build exe:ai4x >/dev/null 2>&1 ||
            fail 'Build failed. sh utl/cabal.sh build exe:ai4x'
        binary=$(sh utl/cabal.sh list-bin -v0 exe:ai4x 2>/dev/null) &&
            [ -f "$binary" ] && [ -x "$binary" ] || fail 'Cannot locate the built ai4x executable.'

        mkdir -p "$bindir" 2>/dev/null || fail 'Cannot create' "$bindir." 'Choose a writable PREFIX.'
        stage=$(mktemp -d "$bindir/.ai4x.XXXXXX" 2>/dev/null) ||
            fail 'Cannot write to' "$bindir." 'Choose a writable PREFIX.'
        trap 'rm -rf "$stage"' EXIT
        trap 'exit 1' HUP INT TERM
        install -m 755 "$binary" "$stage/ai4x" 2>/dev/null &&
            mv -f "$stage/ai4x" "$bindir/" 2>/dev/null || fail 'Cannot install' "$target."
        message info 'Installed' "$target."
        ;;
    uninstall)
        present=false
        if [ -e "$target" ] || [ -L "$target" ]; then
            present=true
        fi
        rm -f "$target" 2>/dev/null || fail 'Cannot remove' "$target."
        if [ "$present" = true ]; then
            message info 'Removed' "$target."
        else
            message warn 'No ai4x installed at' "$target." >&2
        fi
        ;;
    *) fail 'Expected install or uninstall.' ;;
esac
