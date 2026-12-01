#!/usr/bin/env bash
# Beginner bug bounty lab setup for Kali Linux.
# Installs tools, starts local vulnerable labs, builds the Burp MCP extension,
# and registers it with Claude Code. Safe to re-run.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
TOOLS_DIR="${TOOLS_DIR:-$HOME/tools}"
BURP_MCP_URL="${BURP_MCP_URL:-http://127.0.0.1:9876/mcp}"

say()  { printf '\n\033[1;34m==> %s\033[0m\n' "$*"; }
warn() { printf '\033[1;33m[!] %s\033[0m\n' "$*"; }

if [ "$(id -u)" -eq 0 ]; then
  warn "Run this as your normal user (it uses sudo where needed)."; exit 1
fi

say "1/5 Installing packages (sudo)"
sudo apt-get update
sudo apt-get install -y \
  burpsuite default-jdk git curl jq \
  docker.io docker-compose \
  ffuf gobuster sqlmap nmap seclists \
  nodejs npm
sudo systemctl enable --now docker
if ! id -nG "$USER" | grep -qw docker; then
  sudo usermod -aG docker "$USER"
  warn "Added you to the 'docker' group. Log out and back in (or run 'newgrp docker'), then re-run this script."
fi

DC="docker compose"
docker compose version >/dev/null 2>&1 || DC="docker-compose"

say "2/5 Starting local practice labs (127.0.0.1 only)"
if docker info >/dev/null 2>&1; then
  (cd "$HERE" && $DC up -d)
else
  warn "Docker not usable by this user yet; skipping. Re-run after re-login."
fi

say "3/5 Building the PortSwigger Burp MCP extension"
mkdir -p "$TOOLS_DIR"
if [ -d "$TOOLS_DIR/burp-mcp-server/.git" ]; then
  git -C "$TOOLS_DIR/burp-mcp-server" pull --ff-only
else
  git clone https://github.com/PortSwigger/mcp-server.git "$TOOLS_DIR/burp-mcp-server"
fi
(cd "$TOOLS_DIR/burp-mcp-server" && ./gradlew embedProxyJar)
JAR="$TOOLS_DIR/burp-mcp-server/build/libs/burp-mcp-all.jar"
[ -f "$JAR" ] && echo "Extension JAR: $JAR"

say "4/5 Installing Claude Code (if missing)"
if ! command -v claude >/dev/null 2>&1; then
  curl -fsSL https://claude.ai/install.sh | bash
  export PATH="$HOME/.local/bin:$PATH"
fi

say "5/5 Registering Burp MCP with Claude Code"
# The project file .mcp.json already points Claude Code at Burp when you run
# 'claude' inside this folder. This also adds it for your user, everywhere:
if command -v claude >/dev/null 2>&1; then
  claude mcp remove burp -s user >/dev/null 2>&1 || true
  claude mcp add --transport http -s user burp "$BURP_MCP_URL" || warn "Could not add MCP server; see README."
fi

cat <<MSG

Done. Next steps (see README.md for detail):
  1. Start Burp:  burpsuite
  2. Extensions > Add > Java > select:
       $JAR
  3. In Burp's new "MCP" tab, make sure "Enabled" is ticked (server on 127.0.0.1:9876).
  4. cd "$HERE" && claude      then type /mcp to confirm 'burp' is connected.
Labs:  Juice Shop http://127.0.0.1:3000 | DVWA http://127.0.0.1:8082
       WebGoat http://127.0.0.1:8081/WebGoat | WebWolf http://127.0.0.1:9090/WebWolf
MSG
