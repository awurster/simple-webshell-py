# Decisions — v0.1.0

- **Purpose:** make the defensive investigation visible, rather than build a remotely controllable shell. The 2021 legacy source remains untouched, outside the static app's deploy directory.
- **Interaction:** exact-match virtual read-only commands, suggested observations, generated evidence, category/notice filtering, checkpoint progress, simulated containment and reset. The exercise starts immediately but does not execute anything.
- **Design:** responsive split workspace, light/dark icon switch, muted theme-aware project footer, accessible native controls, expandable evidence. Dark terminal canvas stays visually distinct in either overall theme. Warnings have text, not color alone.
- **Data:** deterministic example.invalid identity, TEST-NET IPs, stable UTC timestamps, bounded in-memory state. JSON/CSV export selected evidence in LogLab-compatible schema. No user command text retained in evidence or persisted. No integrations.
- **Maturity:** prototype, not a production security product. Native agent renderer adapters, full mobile and real-browser QA, accessibility assessment and print/export UI testing are pending. No public portfolio deployment authorized in this workstream.

# Decisions — v0.2.0

- **Offline companion:** a downloadable, self-contained HTML generator produces three static fictional scenarios on an explicit button press. No installation, no connection or listener, no real host collection or execution.
- **Transfer and scope:** user-selected JSON, max 16 KiB; the import schema is versioned and checked against a built-in catalog including every observation. No arbitrary data stored. The app creates its own local event records and import audit event; duplicate scenarios are rejected and containment stops import until reset. Import does not substitute for the original five investigation checkpoints.
- **Visibility:** the standalone benign static lab requests no indexing with both meta and Cloudflare headers, without access restrictions or scanning bypass; leave portfolio links unchanged. The legacy research files remain outside public/.
- **Build:** tests regenerate the companion string from the single fixture source and compare it with the checked-in HTML, including CSP content hashes. Cloudflare existing node test gate remains unchanged.

## Additional v0.2.0 local exchange

- A genuine consented HTTP exchange is possible in a distinct local_lab/ package using the Python standard library. It is not a shell or telemetry collector. Fixed loopback only, ten-minute consent, separate scoped client/dashboard tokens, finite start/scenario-choice/stop requests and fixed ACK counters. The server generates all event data independently of user content.
- The read-only dashboard is served as a fixed local HTML string with hashed script/style CSP, same-origin authenticated GET polling and inert LogLab export. The dashboard cannot control the client; the client consents and stops itself. The server stops on expiry or Ctrl+C. No token or log persistence.
- Distribute a deterministic source-only ZIP outside public/ so users need no installation beyond Python. Never bundle the historical listener or shell code. Cloudflare continues to render the existing benign offline frontend; the live exchange is not staged on Cloudflare since it runs only on the user's own loopback.
