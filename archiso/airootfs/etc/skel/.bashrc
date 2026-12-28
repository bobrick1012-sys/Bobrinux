# ~/.bashrc — Bobrinux Timber Edition

[[ $- != *i* ]] && return

export EDITOR=nvim
export VISUAL=nvim
export MANGOHUD_CONFIGFILE="$HOME/.config/MangoHud/MangoHud.conf"

# Beaver aliases
alias ll='ls -lah --color=auto'
alias gs='git status -sb'
alias upd='gnaw update'
alias logs='journalctl -p 3 -xb'
alias dam='dam-check'
alias beaver='fastfetch'

# Starship prompt if installed
if command -v starship >/dev/null 2>&1; then
    eval "$(starship init bash)"
else
    PS1='\[\e[38;2;217;138;60m\][bobrinux \[\e[38;2;243;236;226m\]\W\[\e[38;2;217;138;60m\]]\[\e[38;2;58;143;143m\]❯\[\e[0m\] '
fi
