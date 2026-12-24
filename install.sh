#!/bin/sh
set -eu
root=$(CDPATH= cd -P "$(dirname "$0")" && pwd)
case "${1:-both}" in
  claude) set -- .claude ;;
  codex) set -- .codex .agents ;;
  both) set -- .claude .codex .agents ;;
  *) echo "Usage: sh install.sh [claude|codex|both]" >&2; exit 2 ;;
esac
for app do
  dest="$HOME/$app/skills/reader-doc"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    if [ ! -L "$dest" ] || [ "$(readlink "$dest")" != "$root" ]; then
      echo "Existing installation left untouched: $dest" >&2
      exit 1
    fi
  fi
done
for app do
  dest="$HOME/$app/skills/reader-doc"
  mkdir -p "$(dirname "$dest")"
  if [ ! -L "$dest" ]; then ln -s "$root" "$dest"; fi
  echo "Ready: $dest"
done
