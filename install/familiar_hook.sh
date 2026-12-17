#!/bin/bash
# Familiar hook wrapper - portable across all platforms
FAMILIAR_HOOK="${HOME}/.local/bin/familiar-hook"
if command -v familiar 2>/dev/null >/dev/null; then
  FAMILIAR_HOOK="$($HOME)/.local/bin/familiar-hook"
elif [ -x "$FAMILIAR_HOOK" ]; then
  : # use existing
else
  echo "ERR: familiar daemon not found at $FAMILIAR_HOOK; install: npm install -g familiar" >&2
  exit 1
fi

case "${1:-}" in
  --gist|--seen) shift ;;
  *) FAMILIAR_HOOK reqcheq "$@" ;;
esac
exit $?
