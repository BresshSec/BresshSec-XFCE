# QTerminal reads this file only inside the temporary Bressh profile.
unset ZDOTDIR
if [[ -n "$BT_SAVED_XDG" ]]; then
    export XDG_CONFIG_HOME="$BT_SAVED_XDG"
else
    unset XDG_CONFIG_HOME
fi
unset BT_SAVED_XDG
[[ -r "$HOME/.zshrc" ]] && source "$HOME/.zshrc"
unset BRESSH_TERM_SESSION
autoload -Uz add-zsh-hook
zmodload zsh/datetime
typeset -gF _bs_term_started=0
function _bs_term_preexec {
    _bs_term_started=$EPOCHREALTIME
}
function _bs_term_precmd {
    local rc=$?
    emulate -L zsh
    local branch='' envname='' palette='' clock='' extra='' accent=208 sub=215
    local -F 1 elapsed=0
    local config="$HOME/.local/share/bresshsec-xfce/full/appearance.json"
    [[ -r "$config" ]] && palette=$(<"$config")
    if [[ "$palette" == *'"name": "tokyo"'* ]]; then
        accent='#7aa2f7'
        sub='#bb9af7'
    fi
    if (( _bs_term_started > 0 )); then
        elapsed=$(( EPOCHREALTIME - _bs_term_started ))
    fi
    _bs_term_started=0
    if (( $+commands[git] )); then
        branch=$(command git symbolic-ref --quiet --short HEAD 2>/dev/null) ||
            branch=$(command git rev-parse --short HEAD 2>/dev/null) || branch=''
    fi
    if [[ -n "$VIRTUAL_ENV" ]]; then
        envname=${VIRTUAL_ENV:t}
    elif [[ -n "$CONDA_DEFAULT_ENV" ]]; then
        envname=${CONDA_DEFAULT_ENV:t}
    fi
    # Prompt array values are displayed as data, never evaluated as shell input.
    psvar[8]=${branch[1,28]}
    psvar[9]=${envname[1,22]}
    [[ -n "$SSH_CONNECTION" ]] && extra='%F{yellow}ssh %n@%m%f  '
    if [[ -n "$branch" ]]; then
        extra+="%F{$sub}git %8v%f  "
    fi
    [[ -n "$envname" ]] && extra+='%F{114}py %9v%f'
    (( elapsed >= 2 )) && clock="%F{245}${elapsed}s%f  "
    (( rc != 0 )) && clock="%F{203}exit ${rc}%f  $clock"
    (( COLUMNS >= 76 )) && clock+='%F{245}%D{%H:%M}%f'
    local arrow=$accent
    (( rc != 0 )) && arrow=203
    PROMPT="%F{$accent}╭─%f %B%F{$accent}%3~%f%b  ${extra}"$'\n'"%F{$arrow}╰─❯%f "
    RPROMPT=$clock
    if [[ -n "$BT_LOCAL_BANNER" ]]; then
        local dirseg='%K{#7aa2f7}%F{#15161e}%B %3~ %b'
        local gitseg='%k%F{#7aa2f7}▶%f'
        if [[ -n "$branch" ]]; then
            gitseg='%K{#9ece6a}%F{#7aa2f7}▶%F{#15161e} git %8v %k%F{#9ece6a}▶%f'
        fi
        local contextseg=''
        [[ -n "$SSH_CONNECTION" ]] && contextseg=' %F{yellow}ssh %n@%m%f'
        [[ -n "$envname" ]] && contextseg+=' %F{114}py %9v%f'
        PROMPT="${dirseg}${gitseg}${contextseg}"$'\n'"%F{$arrow}❯%f "
        RPROMPT="%F{$arrow}✓%f  $clock"
        (( rc != 0 )) && RPROMPT=$clock
    fi
    return 0
}
add-zsh-hook preexec _bs_term_preexec
add-zsh-hook precmd _bs_term_precmd
if [[ -t 1 && -n "$BT_LOCAL_BANNER" ]]; then
    command python3 "$BT_LOCAL_BANNER"
elif [[ -t 1 ]]; then
    print -P '%F{245}  B R E S S H   /   Z S H%f'
fi
