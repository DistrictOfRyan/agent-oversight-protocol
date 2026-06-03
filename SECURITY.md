# Security model & disclosure

AOP is a protocol, not a service, so its "security" is about what its records can
and cannot be trusted to prove.

## What the protocol guarantees
- **Integrity, not confidentiality.** The audit chain (`hash = SHA256(prev +
  canonical(body))`) makes any after-the-fact edit detectable: change one entry and
  every subsequent hash breaks. It does **not** encrypt anything — encrypt at rest
  if your oversight records are sensitive.
- **Portable verification.** A consent-receipt lets a third party verify an event
  sits in a chain terminating at a published head, using only SHA-256 + JSON. They
  do not need to trust the tool that produced it.
- **The irreversibility invariant (§4).** No mandate, autonomy level, or learned
  rule may cause an irreversible action to be auto-approved. Conformance enforces
  this; an implementation that violates it is non-conformant.

## What it does NOT guarantee
- **Identity.** AOP binds *authority and oversight*, not *who the human or agent
  is*. Pair it with an identity/authorization layer (e.g. FIDO/AP2-style auth, or
  the NIST/NCCoE agent-identity work) for the human↔agent binding.
- **That the overseer saw the truth.** Conformance proves the records are
  internally consistent and untampered, not that the overseer's observations were
  complete. An overseer must only assert state it can actually observe (spec §3.1).
- **Non-repudiation by itself.** Publishing or anchoring the chain head (e.g.
  signing it, or timestamping it publicly) is what makes a proof non-repudiable.

## Reporting an issue
Found a way to forge a conformant-looking record, break the chain verification, or
bypass the §4 invariant while still certifying? That's a protocol-level security
bug and the most valuable kind of report. Open a GitHub issue with the
`conformance report` template and a reproducing object/chain, or contact the
maintainer privately if the finding is sensitive. Protocol-breaking findings take
priority over everything else.
