# ShellLab — defensive shell simulation

A browser-local, read-only investigation playground, revisiting Andrew Wurster's 2021 Python web-shell research as a safe educational interface. Prototype v0.2.0; Apache-2.0.

## Start in 60 seconds

Open the static demo from a clean checkout:
```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory public
```
Then open http://127.0.0.1:8000. Only the public/ directory is intended for serving. No build, accounts, API, backend or package installation.

Case 01 starts with fictional telemetry from a web service, a child process and a documentation-address connection. Use the virtual terminal or suggested observation buttons to inspect the case, compare the telemetry, and contain the virtual session. Expand an evidence row to inspect its fields. Filter by category or notices; export the visible evidence and reset.

## Genuine local client / server lab

A separate Python standard-library exercise demonstrates real loopback client/server communication with a read-only browser dashboard. Download the source-only archive in downloads/shelllab-local-lab.zip (or use the local_lab/ source directory), then follow local_lab/README.md.

- Terminal 1: python3 -m local_lab.server; consent explicitly to start the fixed 127.0.0.1:8765 listener.
- Browser: open http://127.0.0.1:8765/ and enter the read-only dashboard token printed by the server.
- Terminal 2: python3 -m local_lab.client; consent explicitly to connect and enter the separate client token.
- Select an allowed fictional training scenario; the real client receives a fixed acknowledgment. Q stops the client session; Ctrl+C shuts down the server. The server also expires after ten minutes.

The local lab collects no host data, executes no commands, receives no arbitrary instructions and cannot connect outside loopback. The server itself constructs the synthetic evidence. Its source-only ZIP contains only the benign local_lab package, instructions and license, not the historical shell code. The local dashboard offers JSON/CSV export. This is separate from the public, static, network-disconnected browser demo; Cloudflare Pages does not run or expose the local server.

## Offline companion: import a training scenario

Download the single-file companion from the ShellLab interface or open public/companion.html locally. Choose one of three fictional detection scenarios (unexpected service activity, unexpected file access, unexpected connection alert), then click Generate fixture JSON.

Back in ShellLab, choose the generated JSON file and press Import scenario. Its fixed observations and an import audit event join the timeline. Each scenario is accepted once per active session. Containment stops further imports; reset clears the session and imported fixture history. Standard JSON or CSV evidence exports include the generated observations.

The source is inspectable and requires no installation. It deliberately does not connect to a server, accept remote instructions, inspect the host or execute commands. Transfer is an explicit user-selected file, not live networking. The exercise only accepts known synthetic fixture packets up to 16 KiB, not real telemetry or arbitrary content. This exact-match check is a content constraint, not origin authentication.

The generated companion derives from public/fixtures.mjs: regenerate with node scripts/generate-companion.mjs after modifying the fixed scenarios. The test gate checks the generated HTML, CSP hashes and version.

## Safety and scope

- **Simulation only:** the terminal is a finite map of exact, read-only input strings to fixed responses. No interpreter, shell, subprocess, host filesystem discovery, sockets, real host controls or arbitrary execution. The only imported file contents are an explicitly selected synthetic fixture; arbitrary user data is not retained. Rejects unknown and composite input; a rejected event does not retain its raw input. User-entered text is shown locally in the terminal only. Do not enter real credentials or host details.
- All telemetry is generated locally, with fictional identities and reserved documentation IP ranges. Containment only changes local simulation state. No assertion of actual compromise or actual containment. Do not use this as a detector, endpoint management system or incident evidence generator.
- No network after local asset loading; strict content policy disables outbound connections. No analytics, external assets or automatic downloads. Input max 120 characters, transcript max 150 lines and telemetry max 200 retained events. Reset clears case memory; only the explicit theme choice is persisted. Downloaded evidence is not removed by reset.
- The legacy listener.py and shell.py remain unchanged as historical research, outside public/. They involve real network/command execution and are **not part of ShellLab**. Do not serve or run them as part of this demo. History preserves the original references and attribution.
- The hosted demo provides inert evidence downloads and a standalone HTML fixture generator; the genuine loopback lab is a separate manually started source-only Python package outside public/. No server, listener or remote command channel is deployed on Cloudflare Pages.

## Evidence and agent interoperability

JSON: schemaVersion 1, projectType loglab, metadata.synthetic true and payload.events array. Fields include UTC time, source, actor, event, outcome, IP, target, category, severity and event ID. CSV has the same columns and formula prefix protection. In LogLab v0.2.1, ShellLab is mapped to Other and the shelllab.* event prefix remains searchable; category/severity/ID are not retained by LogLab's generic adapter. JSON/CSV contain only generated fictional records, never raw typed input. Print/PDF prints the filtered evidence list; expand details before printing if desired.

No host-specific AI API required. Standalone first; Claude/ChatGPT embedding has not been tested. Agents should read AGENTS.md and DECISIONS.md before modifying.

## Test and deployment

`node --test tests.mjs`

Cloudflare Pages project: `awurster-shelllab-stage`; production branch: `main`; preview deployments from feature branches. Build command: `node --test tests.mjs`; output directory: `public`. Never serve the repository root. Every frontend PR must have a successful branch preview, browser QA and owner approval before merge. Deploy only public/ as static files. Preserve the license and source attribution. Keep all asset query strings, module imports and footer version aligned to avoid mixed cache versions; no production deployment of v0.2.0 yet. See QA.md for actual test results and outstanding checks.

The benign static lab requests no search indexing (noindex meta and Cloudflare X-Robots-Tag) because it is unlisted portfolio research. This is not an access-control mechanism or a way to avoid security scanning. Do not link it from the professional portfolio or sitemap without owner approval.

Optional browser smoke test: python scripts/qa-browser.py (requires Playwright and a working local Chromium). See QA.md for actual results.

Local lab integration test gate: python3 -m unittest -v local_lab.test_lab. Rebuild the isolated source archive with python3 scripts/package-local-lab.py.
