#!/usr/bin/env bash
# Set up and start VoiceStudio with Docker.
# Usage: ./scripts/setup.sh [cpu|gpu|rocm]   (auto-detects if omitted)
set -euo pipefail
cd "$(dirname "$0")/.."

command -v docker >/dev/null || { echo "Docker is required: https://docs.docker.com/get-docker/"; exit 1; }
docker compose version >/dev/null 2>&1 || { echo "Docker Compose v2 is required."; exit 1; }
docker info >/dev/null 2>&1 || { echo "Docker daemon is not running (or you lack permission)."; exit 1; }

[ -f .env ] || cp .env.example .env

set_env() {  # set_env KEY VALUE
  if grep -q "^$1=" .env; then sed -i.bak "s|^$1=.*|$1=$2|" .env && rm -f .env.bak
  else echo "$1=$2" >> .env; fi
}

key="$(grep -E '^OMNIVOICE_API_KEY=' .env | cut -d= -f2- || true)"
if [ -z "$key" ]; then
  key="$(openssl rand -hex 32 2>/dev/null || python3 -c 'import secrets;print(secrets.token_hex(32))')"
  set_env OMNIVOICE_API_KEY "$key"
  echo "Generated a new API key and saved it to .env"
fi

profile="${1:-}"
if [ -z "$profile" ]; then
  if command -v nvidia-smi >/dev/null && nvidia-smi >/dev/null 2>&1; then profile=gpu
  elif [ -e /dev/kfd ]; then profile=rocm
  else profile="$(grep -E '^VOICESTUDIO_PROFILE=' .env | cut -d= -f2- || true)"; profile="${profile:-cpu}"
  fi
fi
case "$profile" in cpu|gpu|rocm) ;; *) echo "Unknown profile: $profile (use cpu, gpu or rocm)"; exit 1;; esac
set_env VOICESTUDIO_PROFILE "$profile"

echo "Starting VoiceStudio ($profile)…"
docker compose --profile "$profile" pull
docker compose --profile "$profile" up -d

port="$(grep -E '^VOICESTUDIO_PORT=' .env | cut -d= -f2-)"; port="${port:-3900}"
echo
echo "VoiceStudio is starting at http://localhost:${port}"
echo "API key (paste into the web UI): ${key}"
echo "First run downloads model weights (several GB). Follow progress with:"
echo "  docker compose --profile $profile logs -f"
