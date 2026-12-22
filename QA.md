# QA — v0.1.0 (2026-12-21)

- 9 Node tests passed: deterministic synthetic telemetry, checkpoints, unknown/composite inputs, containment, filtering, bounded state, export schema and CSV formula safety, clear/reset.
- Static HTML ID/reference checks, script syntax checks and presence of strict connect-src none policy passed. Static scan found no fetch/WebSocket/XMLHttpRequest/eval/Function call in the demo assets. This is not a comprehensive security audit.
- Both generated JSON and CSV were parsed by local LogLab v0.2.1 core from a previous verified checkout: 4 initial records each, source Other; shelllab.* event prefix preserved.
- Browser, actual CSP enforcement/network, file download, print, accessibility and mobile layout QA pending (Chromium executable unavailable locally). No production deployment. Legacy Python was inspected for behavior only, never executed.

# QA — v0.2.0 (2026-12-22)

- 15 Node tests passed (9 original + 6 new). Exact fixture packet validation, malformed/modified/oversized payload rejection, duplicate and containment gates, reset, bounded evidence, export schema and generated companion CSP integrity all passed.
- Browser smoke test authored at scripts/qa-browser.py; local run could not start Chromium because the executable behind the wrapper was missing. Download, print, real-browser CSP/network enforcement, mobile UX and interactive QA remain pending.
- No production merge or portfolio link planned in this workstream. Preview is a draft PR for further QA.

## Additional v0.2.0 local lab integration QA

- Eight Python unittest integration cases passed over genuine temporary IPv4 loopback ports. Verified separate token scopes, expiry, finite schema, body limit, Host/Origin checks, route and method rejection, duplicate prevention, stop state, counters, fixture audit/termination events and no arbitrary input retention.
- Python source compiled and embedded browser dashboard JS syntax checked. Actual browser dashboard rendering, file download UI, CSP enforcement and responsive layout remain unverified locally due to missing Chromium executable. Tests verify the CSP header and content hashes as configured, not full browser behavior.
- Public Node test/build gate remains in effect; local lab uses standard library only and is outside public/.
