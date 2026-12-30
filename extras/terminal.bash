[[ $- == *i* && -t 0 && -t 1 && $TERM != dumb && -z ${SSH_CONNECTION-} && -n ${DISPLAY-} ]] || return 0
[[ -z ${UBUNTU_DEV_SHELL-} ]] || return 0
UBUNTU_DEV_SHELL=1
PS1='\[\e[1;36m\]\u\[\e[0m\]  \[\e[1;34m\]\w\[\e[0m\]  \[\e[1;32m\]❯\[\e[0m\] '
__ubuntu_dev_pick_history() {
    local selected HISTTIMEFORMAT=''
    selected=$(builtin history 1500 | /usr/bin/python3 "$HOME/.local/share/ubuntu-dev-setup/history.py") || return 0
    if [[ -n $selected && $selected != *[[:cntrl:]]* ]]; then
        READLINE_LINE=$selected
        READLINE_POINT=${#selected}
    fi
    return 0
}
bind -x '"\e[19~":__ubuntu_dev_pick_history'
