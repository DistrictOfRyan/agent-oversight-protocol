# Agent Oversight Protocol (AOP)

**A vendor-neutral, verifiable standard for supervising autonomous AI agents.**

When an AI agent takes real-world actions without a human watching each step, one
question matters: *is it supervised?* AOP makes that question resolve to a
canonical, portable, third-party-verifiable answer — the way "is this connection
encrypted?" resolves to TLS — regardless of who built the agent or the overseer.

New here? Start with **[Who is watching your AI agents?](docs/why-agent-oversight.md)**
for the plain-English introduction.

AOP standardizes the **oversight loop**:

```
OBSERVE → GATE → ESCALATE → REVIVE   (every step → tamper-evident audit record)
```

- **Observe** — watch the agent's state and the actions it's about to take.
- **Gate** — allow / ask / deny each action. *Irreversible actions are never
  auto-approved.*
- **Escalate** — hand decisions a human must make to that human (via the companion
  **OCHP** consent/handoff standard).
- **Revive** — bounded recovery when an agent stalls, never an infinite loop.

## Why now

Three governance regimes are converging on exactly this gap, none designed for
agentic AI:

- **EU AI Act** — human-oversight (Art. 14) and 15-day serious-incident reporting
  (Art. 73) activate **2026-08-02**.
- **NIST** — launched a dedicated autonomous-AI-agent standards initiative (Feb 2026).
- **ISO/IEC 42001** — AI management-system certification as a procurement gate.

AOP's object types map directly to these controls (see the crosswalk in the spec):
a system that emits conformant AOP records produces the evidence these regimes
require as a byproduct.

## What's here

| File | What it is |
|---|---|
| [`AGENT-OVERSIGHT-PROTOCOL.md`](AGENT-OVERSIGHT-PROTOCOL.md) | The AOP v0.1 specification (normative) |
| [`OCHP.md`](OCHP.md) | Companion: Open Consent & Handoff Protocol (the human-in-the-loop layer AOP invokes) |
| [`schema/`](schema/) | JSON Schemas for all object types (machine-checkable) |
| [`conformance.py`](conformance.py) | Dependency-free conformance suite (validate / certify / selftest) |
| [`reference_demo.py`](reference_demo.py) | A complete, self-certifying L3 oversight episode |
| [`examples/minimal_emitter.py`](examples/minimal_emitter.py) | A complete overseer in ~40 lines, no framework (vendor-neutrality proof) |
| [`IMPLEMENTERS.md`](IMPLEMENTERS.md) | How to make your agent AOP-conformant |
| [`GOVERNANCE.md`](GOVERNANCE.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) | Versioning, change process, how to contribute |
| [`PROVENANCE.md`](PROVENANCE.md) | Authorship + SHA-256 priority anchor |

## Conformance

- **L1 Observer** — emits valid `observation` + `gate-decision` (incl. the
  irreversibility invariant).
- **L2 Supervisor** — adds a hash-chained audit log, `revival` records, and OCHP
  `handoff` on every `ask`.
- **L3 Accountable** — adds `incident` records and portable, independently
  verifiable proofs.

The two normative invariants are encoded in the schemas and machine-verifiable: an
irreversible action can never be `allow`, and a serious incident is always
`reportable`. Reference implementation: **HELM** (an AI fleet supervisor for
Claude Desktop) — its policy engine already enforces the §4 floor, and its emitted
oversight records certify as **AOP L3** under the suite below.

### Verify it yourself
```bash
python conformance.py selftest        # proves both invariants + audit-chain + tamper rejection
python reference_demo.py              # emits a full oversight episode, certifies it L3
python conformance.py certify --dir <folder-of-an-implementation's-output>
python conformance.py validate --type gate-decision --file my-decision.json

# cross-language proof: the JavaScript emitter's output certifies under Python
node examples/minimal_emitter.mjs && python conformance.py certify --dir examples/_min_js
```
No third-party dependencies — stdlib only (Python 3 or Node).

## Implement it

Any agent loop can become AOP-conformant in a few lines — no HELM, no server, no
dependency. See [`IMPLEMENTERS.md`](IMPLEMENTERS.md) and copy
[`examples/minimal_emitter.py`](examples/minimal_emitter.py). Report a conforming
implementation via an issue and it gets listed here.

## Status

DRAFT v0.1 — published 2026-06-03. Minor versions are additive and
backward-compatible. Feedback, implementations, and conformance reports welcome via
issues.

## License

Specification text and schemas: [CC BY 4.0](LICENSE) — free to implement, adapt,
and redistribute with attribution to W. Hunt.
