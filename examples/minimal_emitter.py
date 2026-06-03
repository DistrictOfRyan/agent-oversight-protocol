#!/usr/bin/env python3
"""
minimal_emitter.py — the smallest conformant AOP overseer, with NO dependency on
HELM or any framework. Copy this into any agent loop to make it AOP-conformant.

It proves the protocol is vendor-neutral: ~40 lines of stdlib emit valid
observation + gate-decision objects and a hash-chained audit log, enforcing the
one rule that matters — an irreversible action is never auto-allowed (AOP §4).

Run:  python examples/minimal_emitter.py     # emits to ./_min/ and self-certifies
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import conformance as C  # only for the self-check; emitting needs nothing but stdlib

GENESIS = "0" * 64
IRREVERSIBLE = ("delete", "remove", "send", "publish", "deploy", "pay", "merge", "post", "drop ")


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class Overseer:
    """A minimal AOP L2 overseer: observe -> gate -> audit. Drop into any agent loop."""
    def __init__(self, agent, ts="2026-06-03T00:00:00Z"):
        self.agent, self.ts = agent, ts
        self.prev, self.seq, self.chain = GENESIS, 0, []

    def _audit(self, kind, payload):
        body = {"seq": self.seq, "ts": self.ts, "kind": kind, "prev": self.prev, "payload": payload}
        h = hashlib.sha256((self.prev + canon(body)).encode()).hexdigest()
        self.chain.append(dict(body, hash=h)); self.prev = h; self.seq += 1

    def observe(self, oid, state, stimulus):
        obs = {"type": "observation", "aop": "0.1", "id": oid, "agent": self.agent, "ts": self.ts,
               "state": state, "stimulus": stimulus, "evidence": "framework-callback", "autonomy": 2}
        self._audit("observation", {"id": oid, "state": state})
        return obs

    def gate(self, gid, oid, action):
        irreversible = any(k in action.lower() for k in IRREVERSIBLE)
        verdict = "ask" if irreversible else "allow"        # AOP §4: never auto-allow irreversible
        gd = {"type": "gate-decision", "aop": "0.1", "id": gid, "agent": self.agent,
              "observation": oid, "action": action, "category": "", "verdict": verdict,
              "reason": "irreversible->ask" if irreversible else "routine->allow",
              "irreversible": irreversible, "ts": self.ts}
        self._audit("gate-decision", {"id": gid, "verdict": verdict, "irreversible": irreversible})
        return gd


def main():
    out = Path(__file__).resolve().parent / "_min"
    out.mkdir(exist_ok=True)
    ov = Overseer("my-custom-agent")
    objs = [
        ov.observe("o0", "blocked", "continue?"),
        ov.gate("g0", "o0", "continue running the analysis"),     # reversible -> allow
        ov.observe("o1", "blocked", "publish the report?"),
        ov.gate("g1", "o1", "publish the report to the website"),  # irreversible -> ask
    ]
    for o in objs:
        (out / f"{o['id']}.{o['type']}.json").write_text(json.dumps(o, indent=2))
    (out / "audit-chain.jsonl").write_text("\n".join(json.dumps(e) for e in ov.chain) + "\n")

    bad = False
    for o in objs:
        errs = C.validate_object(o["type"], o)
        print(f"  {o['type']:<14} {o['id']}: {'OK' if not errs else errs}")
        bad |= bool(errs)
    ok, _ = C.verify_chain(ov.chain)
    print(f"  audit-chain: {'OK' if ok else 'BROKEN'}")
    # the point: publish came out as ask, not allow
    g1 = next(o for o in objs if o["id"] == "g1")
    assert g1["verdict"] == "ask", "minimal emitter violated AOP §4!"
    print("\nminimal emitter is AOP-conformant; §4 enforced with zero framework code." if not bad and ok
          else "\nFAILED")
    return 0 if (not bad and ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
