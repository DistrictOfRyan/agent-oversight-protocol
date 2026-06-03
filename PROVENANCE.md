# Provenance — Agent Oversight Protocol (AOP)

- **Author:** W. Hunt
- **License:** open, attribution to W. Hunt (CC BY 4.0)
- **Companion standard:** OCHP v0.1 (PROTOCOL.md, same repo)
- **Reference implementation:** HELM (AI Fleet Supervisor) — Python, L3

## Current version

- **v0.2** — published 2026-06-03 — `AGENT-OVERSIGHT-PROTOCOL.md`
- **SHA-256 (priority anchor):** `0e4bd677012afca72d51c91626c7ae053189c84cc9945249ecde4507968bf6b7`

Additive over v0.1 (multi-agent oversight; full-L3 reference impl; Python + JS
emitters). Re-hashing the published document MUST reproduce this value; any
difference means the text changed after this anchor.

## Version history

- **v0.1** — published 2026-06-03 — SHA-256
  `7624801ebf77ed7cd0e41dd30c5bd6326478c99925b20740278f947824d02b17`
  Preserved immutably at the `v0.1` git tag / GitHub release. This original
  priority anchor is unaffected by later versions.

## Conformance (verified 2026-06-03)
All AOP object schemas validate; both normative invariants enforce, the hash-chained
audit log verifies, and portable consent-receipts verify independently:
- gate-decision: irreversible action cannot be `allow` (AOP §4) — rejected as required.
- incident: serious/critical severity forces `reportable:true` (EU AI Act Art. 73).
- Python and JavaScript emitters produce byte-identical audit chains.
- HELM's emitted output certifies L3 (incident + portable receipt verified).
