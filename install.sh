#!/bin/sh
set -eu

usage() {
  echo "Usage: sh install.sh [claude|codex|both] [--project EXISTING_DIRECTORY]" >&2
  exit 2
}

root=$(CDPATH= cd -P "$(dirname "$0")" && pwd)
target=both
case "${1-}" in
  claude|codex|both) target=$1; shift ;;
esac

project=false
case $# in
  0) base=${HOME:?Set HOME or specify --project DIRECTORY} ;;
  2)
    [ "$1" = --project ] && [ -n "$2" ] || usage
    directory=$2
    case "$directory" in
      /*) ;;
      *) directory=./$directory ;;
    esac
    if ! base=$(CDPATH= cd -P "$directory" && pwd); then
      echo "Choose an existing project directory." >&2
      exit 2
    fi
    project=true
    ;;
  *) usage ;;
esac

case "$target" in
  claude) set -- .claude ;;
  codex) set -- .codex .agents ;;
  both) set -- .claude .codex .agents ;;
esac

# Validate all destinations before creating the first link.
for app do
  for parent in "$base/$app" "$base/$app/skills"; do
    if [ "$project" = true ] && [ -L "$parent" ]; then
      echo "Project path is a symbolic link: $parent" >&2
      exit 1
    fi
    if [ -e "$parent" ] && [ ! -d "$parent" ]; then
      echo "Expected a directory: $parent" >&2
      exit 1
    fi
  done
  dest="$base/$app/skills/reader-doc"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    if [ ! -L "$dest" ] || [ "$(readlink "$dest")" != "$root" ]; then
      echo "Existing installation left untouched: $dest" >&2
      exit 1
    fi
  fi
done
for app do
  dest="$base/$app/skills/reader-doc"
  mkdir -p "$(dirname "$dest")"
  if [ ! -L "$dest" ]; then ln -s "$root" "$dest"; fi
  echo "Ready: $dest"
done
