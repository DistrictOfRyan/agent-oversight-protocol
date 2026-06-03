# Provenance — Agent Oversight Protocol (AOP) v0.1

- **Author:** W. Hunt
- **First authored / published:** 2026-06-03
- **Document:** AGENT-OVERSIGHT-PROTOCOL.md
- **SHA-256 (priority anchor):** `7624801ebf77ed7cd0e41dd30c5bd6326478c99925b20740278f947824d02b17`
- **Companion standard:** OCHP v0.1 (PROTOCOL.md, same repo)
- **Reference implementation:** HELM (AI Fleet Supervisor)
- **License:** open, attribution to W. Hunt

The SHA-256 above fixes the exact byte content of v0.1 at this date. Re-hashing the
published document MUST reproduce this value; any difference means the text changed
after this anchor. To make the priority claim public and non-repudiable, publish the
document at a dated public URL and (optionally) anchor this hash via OpenTimestamps.

## Conformance (verified 2026-06-03)
All four AOP object schemas validate; both normative invariants enforce under
jsonschema:
- gate-decision: irreversible action cannot be `allow` (AOP s4) — rejected as required.
- incident: serious/critical severity forces `reportable:true` (EU AI Act Art. 73) — rejected as required.
