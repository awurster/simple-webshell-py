# QA — v0.1.0 (2026-12-21)

- 9 Node tests passed: deterministic synthetic telemetry, checkpoints, unknown/composite inputs, containment, filtering, bounded state, export schema and CSV formula safety, clear/reset.
- Static HTML ID/reference checks, script syntax checks and presence of strict connect-src none policy passed. Static scan found no fetch/WebSocket/XMLHttpRequest/eval/Function call in the demo assets. This is not a comprehensive security audit.
- Both generated JSON and CSV were parsed by local LogLab v0.2.1 core from a previous verified checkout: 4 initial records each, source Other; shelllab.* event prefix preserved.
- Browser, actual CSP enforcement/network, file download, print, accessibility and mobile layout QA pending (Chromium executable unavailable locally). No production deployment. Legacy Python was inspected for behavior only, never executed.
