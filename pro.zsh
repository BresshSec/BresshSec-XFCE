unset ZDOTDIR
if [[ -n "$BT_SAVED_XDG" ]]; then
    export XDG_CONFIG_HOME="$BT_SAVED_XDG"
else
    unset XDG_CONFIG_HOME
fi
unset BT_SAVED_XDG BT_LOCAL_BANNER
[[ -r "$HOME/.zshrc" ]] && source "$HOME/.zshrc"
typeset -g _bt_pro_file="$BT_PRO_FILE"
unset BRESSH_TERM_SESSION BT_PRO_FILE
autoload -Uz add-zsh-hook
zmodload zsh/datetime
typeset -gF _bt_pro_start=0
function _bt_pro_before {
    _bt_pro_start=$EPOCHREALTIME
}
function _bt_pro_after {
    local rc=$?
    local -F 3 elapsed=0
    if (( _bt_pro_start > 0 )); then
        elapsed=$(( EPOCHREALTIME - _bt_pro_start ))
    fi
    _bt_pro_start=0
    RPROMPT=''
    PROMPT='%F{#7dcfff}❯%f '
    if (( rc )); then
        PROMPT='%F{#f7768e}❯%f '
    fi
    if ! /usr/bin/python3 "$_bt_pro_file" bar "$rc" "$elapsed"; then
        PROMPT='%F{#7aa2f7}%3~ ❯%f '
    fi
    return 0
}
add-zsh-hook preexec _bt_pro_before
add-zsh-hook precmd _bt_pro_after

function btinfo {
    /usr/bin/python3 "$_bt_pro_file" header
}
if [[ -t 1 ]]; then
    btinfo
fi
