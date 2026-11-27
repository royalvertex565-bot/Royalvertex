#!/usr/bin/env bash
# Day-to-day helper: ./scripts/vs.sh {start|stop|restart|logs|status|update|key}
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f .env ] || { echo "No .env yet — run ./scripts/setup.sh first."; exit 1; }
profile="$(grep -E '^VOICESTUDIO_PROFILE=' .env | cut -d= -f2-)"; profile="${profile:-cpu}"
dc() { docker compose --profile "$profile" "$@"; }
case "${1:-status}" in
  start)   dc up -d ;;
  stop)    dc down ;;
  restart) dc restart ;;
  logs)    dc logs -f ;;
  status)  dc ps ;;
  update)  dc pull && dc up -d ;;
  key)     grep -E '^OMNIVOICE_API_KEY=' .env | cut -d= -f2- ;;
  *) echo "Usage: $0 {start|stop|restart|logs|status|update|key}"; exit 1 ;;
esac
