# Bug bounty practice lab — rules for Claude

This folder is a **training lab**. Only the targets in `scope.txt` are authorized:

- `127.0.0.1:3000` Juice Shop, `127.0.0.1:8082` DVWA, `127.0.0.1:8081` WebGoat, `127.0.0.1:9090` WebWolf
- PortSwigger Web Security Academy lab hosts (`*.web-security-academy.net`) that the user launched

Rules:
1. Never send requests (via Burp MCP, curl, scanners or anything else) to a host not in `scope.txt`.
   If the user asks to test another host, ask them to confirm it is a program they are authorized for
   and to add it to `scope.txt` with a link to the program's policy first.
2. No denial-of-service, brute-force floods or high-rate scanning, even on the local labs.
3. Prefer explaining *why* a vulnerability works; the user is learning.
4. Write findings to `notes/` using `notes/TEMPLATE.md`.
5. Burp asks for approval before the MCP sends requests or reads history; do not suggest turning
   auto-approve on for out-of-scope hosts.
