# ~/.bashrc: keep Bash minimal, then hand off to Fish for interactive use.

case $- in
    *i*) ;;
      *) return ;;
esac

# The managed login profile has already initialized NVM and local settings.
if [ -z "${_dotfiles_from_profile-}" ] && [ -f "$HOME/.shell_env" ]; then
    . "$HOME/.shell_env"
fi

if command -v fish >/dev/null 2>&1; then
    exec fish
fi
