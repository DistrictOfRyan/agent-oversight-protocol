# Contributing to AOP

Three kinds of contribution, all welcome:

## 1. Implement AOP and report it
Build an overseer that emits AOP (see [`IMPLEMENTERS.md`](IMPLEMENTERS.md)). Open an
issue with the **implementation report** template and attach an output folder that
`python conformance.py certify --dir <folder>` passes. Conforming implementations
get listed in the README — this is how the standard grows.

## 2. File a conformance result
Found an object some tool emits that you think should (or shouldn't) certify? Open a
**conformance report** issue with the object(s) attached and what you expected.
Conformance disagreements are high priority — the suite is supposed to be the
arbiter.

## 3. Propose a spec change
Use the **spec change** template (see [`GOVERNANCE.md`](GOVERNANCE.md) for the
process). Spec + schema + conformance suite + CHANGELOG change together in one PR.

## Ground rules
- **Keep it vendor-neutral.** Nothing in the spec or schemas may assume a specific
  framework, vendor, or runtime. The conformance suite stays dependency-free
  (stdlib only).
- **Don't weaken the invariants.** §4 (irreversible ≠ `allow`) and Art. 73
  reportability are load-bearing. Changes near them need a major-version bump and a
  rationale.
- **Tests travel with changes.** A schema or rule change without a matching
  `conformance.py` selftest won't be merged.

## Running the suite
```bash
python conformance.py selftest     # must pass
python reference_demo.py           # must certify L3
python examples/minimal_emitter.py # vendor-neutral example, must self-certify
```
