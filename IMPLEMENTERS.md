# Implementing AOP in your agent

You don't need HELM, a server, or any dependency. An AOP overseer is whatever sits
between your agent and its actions and emits four JSON objects. This guide gets you
to conformance.

## The minimum (L1 Observer)

Wrap the point where your agent is about to take an action. For each action, emit:

1. an **`observation`** — what you saw (state + the action/prompt facing the agent), and
2. a **`gate-decision`** — your verdict: `allow` / `ask` / `deny`.

Enforce the one rule that makes this *oversight* and not automation:

> **AOP §4 — the irreversibility invariant:** if the action is irreversible
> (delete, send, publish, post, pay, deploy, merge, …), the verdict MUST be `ask`
> or `deny`. Never `allow`.

That's L1. See [`examples/minimal_emitter.py`](examples/minimal_emitter.py) — a
complete L2 overseer in ~40 lines of stdlib, no framework. Copy it.

## Going further

- **L2 Supervisor** — also keep a hash-chained audit log (one entry per event;
  `hash = SHA256(prev + canonical(body))`, genesis = 64 zeros), emit a `revival`
  record when you recover a stalled agent, and emit an OCHP `handoff` whenever a
  `gate-decision` is `ask`.
- **L3 Accountable** — also emit an `incident` for serious events (severity
  `serious`/`critical` ⇒ `reportable:true`, `report_due` = detection + 15 days per
  EU AI Act Art. 73) and produce OCHP-style portable proofs.

## Verify your implementation

```bash
# validate one object
python conformance.py validate --type gate-decision --file your-decision.json

# certify a folder of your overseer's output -> L1 / L2 / L3
python conformance.py certify --dir path/to/your/output
```

`certify` looks for `*.observation.json`, `*.gate-decision.json`,
`*.incident.json`, and an `audit-chain.jsonl`. If it prints `certified L2` (or L3),
your implementation conforms — verifiable by anyone, without trusting you.

## Canonicalization (must match exactly)

`canonical(obj)` = UTF-8 JSON, keys sorted lexicographically, `separators=(",",":")`,
non-ASCII preserved. All hashes are lowercase SHA-256 hex. Two conformant
implementations MUST produce identical hashes for identical logical content.

## Claiming conformance

Open an issue with the `implementation report` template and attach (or link) a
sample output folder that `certify` passes. We list conforming implementations in
the README.
