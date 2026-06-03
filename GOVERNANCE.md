# AOP governance

AOP is an open specification. This document says how it changes, so implementers
can build on it without fear of the ground shifting.

## Versioning

The `aop` field on every object carries the protocol version (currently `0.1`).

- **Minor versions (0.1 → 0.2)** are **additive and backward-compatible**: new
  optional fields, new object types, new conformance guidance. A verifier for an
  older minor version MUST continue to accept newer minor-version objects
  (ignoring fields it doesn't know).
- **Major versions (0.x → 1.0)** MAY break compatibility. A verifier MUST reject
  objects whose major version it does not implement.
- The two normative invariants — §4 (irreversible ≠ `allow`) and Art. 73
  reportability — are **stable across all minor versions** and will not be weakened
  without a major-version bump and a stated rationale.

AOP and its companion OCHP version independently but are co-designed.

## How the spec changes

1. **Propose** via a GitHub issue (use the `spec change` template) describing the
   problem, the proposed change, and its compatibility impact.
2. **Discuss** in the open. Changes that affect conformance or the invariants get
   extra scrutiny and a stated migration path.
3. **Adopt** via a PR that updates the spec, the schemas, the conformance suite
   (with new selftests), and `CHANGELOG.md` together — they ship as one unit.
4. Each released spec version records its **SHA-256 anchor** in `PROVENANCE.md`.
   Published version text is immutable; corrections ship as a new version.

## Stewardship

The protocol is authored and currently stewarded by W. Hunt (CC BY 4.0). The intent
is to move governance to a neutral multi-stakeholder body as adoption grows;
stewardship is a responsibility to keep the spec implementable and vendor-neutral,
not ownership of the ideas. Contributions are welcome from anyone.

## Conformance is the source of truth

Where prose and `conformance.py` disagree about whether something conforms, that's
a bug — file it. The suite and the spec are meant to say the same thing, and the
suite is what implementers run.
