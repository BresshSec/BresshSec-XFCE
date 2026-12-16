# Zsh • source ./switch.zsh --install
if [[ -z "$ZSH_VERSION" ]]; then
    echo "Apri Zsh prima di caricare switch.zsh." >&2
    return 1
fi
typeset -g BRESSHSEC_THEME_PATH="${${(%):-%x}:A:h}/theme.py"
if [[ "$1" == --install ]]; then
    command python3 "$BRESSHSEC_THEME_PATH" --enable || return 1
fi

function _bresshsec_switch {
    emulate -L zsh
    local selected
    selected=$(command python3 "$BRESSHSEC_THEME_PATH" --quick "$1") || return 1
    case "$selected" in
        tokyo)
            PROMPT='%B%F{#bb9af7}Tokyo Night%f%b %F{250}%n@%m%f %F{#c0caf5}%~%f
%(?.%F{#7aa2f7}.%F{red})❯%f '
            print -r -- 'Tokyo Night'
            ;;
        bressh)
            PROMPT='%B%F{208}BresshSec%f%b %F{250}%n@%m%f %F{white}%~%f
%(?.%F{208}.%F{red})❯%f '
            print -r -- 'BresshSec'
            ;;
        *) print -u2 -r -- "Risposta inattesa: $selected"; return 1 ;;
    esac
}

if ! whence tema >/dev/null; then
    function tema { _bresshsec_switch toggle; }
fi
if ! whence tokyo >/dev/null; then
    function tokyo { _bresshsec_switch tokyo; }
fi
if ! whence bressh >/dev/null; then
    function bressh { _bresshsec_switch bressh; }
fi
if ! whence Bressh >/dev/null; then
    function Bressh { _bresshsec_switch bressh; }
fi
if ! whence neon >/dev/null; then
    function neon { _bresshsec_switch neon; }
fi
if ! whence sobrio >/dev/null; then
    function sobrio { _bresshsec_switch classic; }
fi
if [[ "$1" == --install ]]; then
    for _bs_name in tema tokyo bressh Bressh; do
        whence -v "$_bs_name"
    done
    unset _bs_name
fi

if ! whence bt >/dev/null; then
    function bt {
        command python3 "${BRESSHSEC_THEME_PATH:h}/terminal.py" &!
    }
fi

if ! whence btpro >/dev/null; then
    function btpro {
        command /usr/bin/python3 "${BRESSHSEC_THEME_PATH:h}/studio.py" &!
    }
fi
