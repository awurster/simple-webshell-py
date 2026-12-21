# ShellLab — defensive shell simulation

A browser-local, read-only investigation playground, revisiting Andrew Wurster's 2021 Python web-shell research as a safe educational interface. Prototype v0.1.0; Apache-2.0.

## Start in 60 seconds

Open the static demo from a clean checkout:
```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory public
```
Then open http://127.0.0.1:8000. Only the public/ directory is intended for serving. No build, accounts, API, backend or package installation.

Case 01 starts with fictional telemetry from a web service, a child process and a documentation-address connection. Use the virtual terminal or suggested observation buttons to inspect the case, compare the telemetry, and contain the virtual session. Expand an evidence row to inspect its fields. Filter by category or notices; export the visible evidence and reset.

## Safety and scope

- **Simulation only:** the terminal is a finite map of exact, read-only input strings to fixed responses. No interpreter, shell, subprocess, filesystem access, sockets, real host controls or arbitrary execution. Rejects unknown and composite input; a rejected event does not retain its raw input. User-entered text is shown locally in the terminal only. Do not enter real credentials or host details.
- All telemetry is generated locally, with fictional identities and reserved documentation IP ranges. Containment only changes local simulation state. No assertion of actual compromise or actual containment. Do not use this as a detector, endpoint management system or incident evidence generator.
- No network after local asset loading; strict content policy disables outbound connections. No analytics, external assets or automatic downloads. Input max 120 characters, transcript max 150 lines and telemetry max 200 retained events. Reset clears case memory; only the explicit theme choice is persisted. Downloaded evidence is not removed by reset.
- The legacy listener.py and shell.py remain unchanged as historical research, outside public/. They involve real network/command execution and are **not part of ShellLab**. Do not serve or run them as part of this demo. History preserves the original references and attribution.
- The demo provides inert evidence downloads, not executable packages.

## Evidence and agent interoperability

JSON: schemaVersion 1, projectType loglab, metadata.synthetic true and payload.events array. Fields include UTC time, source, actor, event, outcome, IP, target, category, severity and event ID. CSV has the same columns and formula prefix protection. In LogLab v0.2.1, ShellLab is mapped to Other and the shelllab.* event prefix remains searchable; category/severity/ID are not retained by LogLab's generic adapter. JSON/CSV contain only generated fictional records, never raw typed input. Print/PDF prints the filtered evidence list; expand details before printing if desired.

No host-specific AI API required. Standalone first; Claude/ChatGPT embedding has not been tested. Agents should read AGENTS.md and DECISIONS.md before modifying.

## Test and deployment

`node --test tests.mjs`

Cloudflare Pages project: `awurster-shelllab-stage`; production branch: `main`; preview deployments from feature branches. Build command: `node --test tests.mjs`; output directory: `public`. Never serve the repository root. Every frontend PR must have a successful branch preview, browser QA and owner approval before merge. Deploy only public/ as static files. Preserve the license and source attribution. Keep all asset query strings, module imports and footer version aligned to avoid mixed cache versions; no production deployment yet. See QA.md for actual test results and outstanding checks.
