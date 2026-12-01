# Beginner bug bounty lab: Kali + Burp Suite + Claude Code (MCP)

A practice setup where Claude Code can drive Burp Suite through PortSwigger's official
MCP extension, pointed **only** at intentionally vulnerable, authorized targets.

```
Claude Code ──MCP (http://127.0.0.1:9876/mcp)──> Burp Suite ──> Local labs (127.0.0.1)
                                                            └─> PortSwigger Academy labs
```

## What's authorized here

| Target | URL | Notes |
|---|---|---|
| OWASP Juice Shop | http://127.0.0.1:3000 | Modern app, scoreboard of ~100 challenges |
| DVWA | http://127.0.0.1:8082 | Login `admin` / `password`, then click **Create / Reset Database** |
| OWASP WebGoat | http://127.0.0.1:8081/WebGoat | Register any local account; guided lessons |
| WebWolf | http://127.0.0.1:9090/WebWolf | WebGoat's helper "attacker" server |
| PortSwigger Web Security Academy | https://portswigger.net/web-security | Free, legal hosted labs (`*.web-security-academy.net`) |

The Docker labs bind to `127.0.0.1` only. They are insecure by design, so don't expose them.
`scope.txt` lists these targets and `CLAUDE.md` tells Claude to stay inside them.

## 1. Run the setup script (on Kali)

```bash
git clone <this repo> && cd Royalvertex/bugbounty-lab
./setup-kali.sh
```

It installs Burp Suite Community, Java, Docker, ffuf/gobuster/sqlmap/nmap/SecLists and Node,
starts the labs, builds the Burp MCP extension into `~/tools/burp-mcp-server/build/libs/burp-mcp-all.jar`,
installs Claude Code if it's missing, and registers the MCP server.
If it adds you to the `docker` group, log out and in, then run it again.

## 2. Load the MCP extension in Burp

1. `burpsuite` → start a temporary project with defaults.
2. **Extensions → Installed → Add**, Extension type **Java**, select `burp-mcp-all.jar`, **Next**.
3. Open the new **MCP** tab and make sure **Enabled** is ticked. It listens on `127.0.0.1:9876`.
4. Leave **"Enable tools that can edit your config"** off while you're learning.
5. Keep the approval prompts on. Burp asks before the MCP sends a request or reads proxy history,
   which is your last check that every request is in scope.

## 3. Connect Claude Code

Running `claude` inside `bugbounty-lab/` picks up `.mcp.json` (approve it the first time).
The script also registered it for your user. To do it by hand:

```bash
claude mcp add --transport http -s user burp http://127.0.0.1:9876/mcp
```

Inside Claude Code, run `/mcp` and check that `burp` shows as connected.
Burp must be running with the extension loaded *before* you start `claude`.

## 4. Capture traffic

Use **Proxy → Intercept → Open browser** (Burp's built-in Chromium). It's already set up for
Burp's proxy and certificate, and it proxies `127.0.0.1` (Firefox skips localhost by default).
Browse a lab, and the requests show up in **Proxy → HTTP history**, where Claude can read them.

## 5. Example prompts to try

- "Read my Burp proxy history for 127.0.0.1:3000 and list the API endpoints Juice Shop uses."
- "Explain the login request to DVWA and what a SQL injection test on it would look like. Send one test request through Burp."
- "I'm on the Academy lab 'Reflected XSS into HTML context with nothing encoded'. Walk me through it step by step but let me send the payloads."
- "Write up the finding I just confirmed using notes/TEMPLATE.md."

Asking Claude to **explain and let you drive** teaches more than letting it solve labs.

## Suggested learning path

1. PortSwigger Academy: SQL injection, XSS, Access control, Authentication (Apprentice labs).
2. DVWA on **Low**, then **Medium** security, for each vulnerability module.
3. Juice Shop: open `/#/score-board` and work through 1–2 star challenges.
4. WebGoat lessons for injection, broken auth and JWT.
5. Write each finding in `notes/` as if it were a real report. Report-writing is half of bug bounty.

## Moving to real programs later

Only test a real site when it's in a public program (e.g. HackerOne, Bugcrowd, Intigriti) and the
exact asset is in scope. Read the policy first, respect rate limits and forbidden test types,
then add the asset and the policy link to `scope.txt`. Never point these tools at anything else.

## Everyday commands

```bash
docker compose up -d        # start labs   (or docker-compose on older Kali)
docker compose down         # stop labs
docker compose pull && docker compose up -d   # update lab images
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `/mcp` shows burp failed | Start Burp, load the extension, tick **Enabled**, then restart `claude` |
| Port 9876 in use | Change it in the MCP tab's advanced options and in `.mcp.json` |
| Port clash on 8080 | Labs avoid 8080 so Burp's proxy can use it; check `ss -ltnp` for other users |
| `permission denied` on Docker | Log out and back in after the script adds you to the `docker` group |
| Lab not loading | `docker compose ps` and `docker compose logs <service>` |
