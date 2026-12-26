# Bash reads this login profile in the absence of ~/.bash_profile and ~/.bash_login.
# Initialize the environment even for non-interactive logins.
if [ -f "$HOME/.shell_env" ]; then
    . "$HOME/.shell_env"
fi

if [ -n "${BASH_VERSION-}" ] && [ -f "$HOME/.bashrc" ]; then
    _dotfiles_from_profile=1
    . "$HOME/.bashrc"
    unset _dotfiles_from_profile
fi
