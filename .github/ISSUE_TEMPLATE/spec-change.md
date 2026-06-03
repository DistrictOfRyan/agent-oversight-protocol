---
name: Spec change
about: Propose a change to the AOP specification
title: "[spec] <short description>"
labels: spec-change
---

**Problem** — what's missing, ambiguous, or wrong today:

**Proposed change:**

**Compatibility impact:**
- [ ] Additive / backward-compatible (minor version)
- [ ] Breaking (major version)
- [ ] Touches a normative invariant (§4 irreversibility / Art. 73 reportability) —
      requires major bump + rationale + migration path

**Affected artifacts** (a merged change updates these together):
- [ ] `AGENT-OVERSIGHT-PROTOCOL.md`
- [ ] `schema/`
- [ ] `conformance.py` (+ new selftest)
- [ ] `CHANGELOG.md`

See `GOVERNANCE.md` for the process.
