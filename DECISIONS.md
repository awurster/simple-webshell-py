# Decisions — v0.1.0

- **Purpose:** make the defensive investigation visible, rather than build a remotely controllable shell. The 2021 legacy source remains untouched, outside the static app's deploy directory.
- **Interaction:** exact-match virtual read-only commands, suggested observations, generated evidence, category/notice filtering, checkpoint progress, simulated containment and reset. The exercise starts immediately but does not execute anything.
- **Design:** responsive split workspace, light/dark icon switch, muted theme-aware project footer, accessible native controls, expandable evidence. Dark terminal canvas stays visually distinct in either overall theme. Warnings have text, not color alone.
- **Data:** deterministic example.invalid identity, TEST-NET IPs, stable UTC timestamps, bounded in-memory state. JSON/CSV export selected evidence in LogLab-compatible schema. No user command text retained in evidence or persisted. No integrations.
- **Maturity:** prototype, not a production security product. Native agent renderer adapters, full mobile and real-browser QA, accessibility assessment and print/export UI testing are pending. No public portfolio deployment authorized in this workstream.
