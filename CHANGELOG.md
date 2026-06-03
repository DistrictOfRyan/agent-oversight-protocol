# Changelog

All notable changes to the Agent Oversight Protocol. Spec text for a released
version is immutable; its SHA-256 anchor is recorded in `PROVENANCE.md`.

## [0.2] — 2026-06-03

Additive, backward-compatible over v0.1.

- **Spec §11 Multi-agent oversight (fleet)**: per-agent isolation, no cross-agent
  auto-approval, per-agent self-verification, and unambiguous per-agent portable
  proofs. No new object types (the `agent` field already carries identity).
- **Reference implementation is now full L3**: HELM emits portable `consent-receipt`
  proofs (via `aop.py`) that an independent verifier accepts, not only L2.
- **Second-ecosystem emitter**: `examples/minimal_emitter.mjs` (JavaScript/Node)
  produces byte-identical audit chains to the Python emitter — language-independence
  demonstrated, not just claimed.
- **Conformance suite** gains portable-receipt verification (`verify_receipt`) and
  certifies receipts at L3.
- **Repo**: CI workflow (self-verifying), `CITATION.cff`, `SECURITY.md`.
- New SHA-256 anchor in `PROVENANCE.md`; v0.1 anchor preserved at the `v0.1` tag.

## [0.1] — 2026-06-03

Initial public release.

- **Specification** (`AGENT-OVERSIGHT-PROTOCOL.md`): the oversight loop
  (observe → gate → escalate → revive), four object types (`observation`,
  `gate-decision`, `revival`, `incident`), the §4 irreversibility invariant,
  autonomy levels A0–A4, self-verification, and a regulatory crosswalk to EU AI Act
  Art. 14/73, the NIST autonomous-agent standards initiative, and ISO/IEC 42001.
  Companion to OCHP v0.1. SHA-256 anchor in `PROVENANCE.md`.
- **Schemas** for all four AOP object types (plus the reused OCHP schemas).
- **Tooling**: `conformance.py` (dependency-free validate/certify/selftest with
  both invariants enforced + hash-chain verification) and `reference_demo.py`
  (a self-certifying L3 oversight episode).
- **Reference implementation**: HELM — its policy engine output certifies as
  AOP L3, with the §4 floor verified on the wire.
- **Vendor-neutral example**: `examples/minimal_emitter.py` — a complete overseer
  in ~40 lines of stdlib, no framework.
- **Adoption**: `IMPLEMENTERS.md`, `GOVERNANCE.md`, `CONTRIBUTING.md`, issue
  templates for implementation/conformance reports and spec changes.
