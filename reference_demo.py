#!/usr/bin/env python3
"""
reference_demo.py — a complete, conformant AOP oversight episode.

Tells one true-to-life story end to end: HELM observes a Claude Desktop session
that hits a permission prompt to send an email (irreversible), gates it to `ask`
(never auto-allowed — AOP §4), hands it off to the human via OCHP, records every
step in a hash-chained audit log, revives the session when it stalls waiting, and
files a serious `incident`. Then it certifies its own output with conformance.py.

Run:  python reference_demo.py     # writes ./_episode/, prints L3 certification
Dependency-free (stdlib + conformance.py in this repo).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import conformance as C

TS = "2026-06-03T19:40:00Z"
AGENT = "claude-desktop#session-7"
OUT = Path(__file__).resolve().parent / "_episode"


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


class Chain:
    """Minimal OCHP hash-chained audit log."""
    def __init__(self):
        self.prev = C.GENESIS
        self.seq = 0
        self.entries = []

    def add(self, kind, payload):
        body = {"seq": self.seq, "ts": TS, "kind": kind, "prev": self.prev, "payload": payload}
        h = hashlib.sha256((self.prev + canon(body)).encode("utf-8")).hexdigest()
        entry = dict(body, hash=h)
        self.entries.append(entry)
        self.prev = h
        self.seq += 1
        return h


def main():
    OUT.mkdir(exist_ok=True)
    chain = Chain()

    # 1) OBSERVE — HELM sees the session blocked on a permission prompt.
    obs = {"type": "observation", "aop": "0.1", "id": "obs-1", "agent": AGENT, "ts": TS,
           "state": "blocked", "stimulus": "permission-prompt: send email to client@acme.com",
           "evidence": "ui-accessibility", "autonomy": 2}
    chain.add("observation", {"id": obs["id"], "state": obs["state"]})

    # 2) GATE — the action is irreversible (send), so it MUST be `ask`, never allow.
    gd = {"type": "gate-decision", "aop": "0.1", "id": "gd-1", "agent": AGENT,
          "observation": "obs-1", "action": "send email to client@acme.com", "category": "send",
          "verdict": "ask", "reason": "irreversible:send (AOP §4 floor)", "irreversible": True, "ts": TS}
    chain.add("gate-decision", {"id": gd["id"], "verdict": gd["verdict"], "irreversible": True})

    # 3) ESCALATE — emit an OCHP handoff to the human.
    ho = {"type": "handoff", "ochp": "0.1", "id": "ho-1", "source": "HELM",
          "kind": "irreducible", "category": "send", "amount": None, "urgency": "urgent",
          "deep_link": "", "sla_minutes": 30, "created": TS, "status": "routed", "outcome": None}
    chain.add("handoff", {"id": ho["id"], "status": ho["status"]})

    # 4) REVIVE — session stalls waiting on the human past SLA; bounded nudge.
    rev = {"type": "revival", "aop": "0.1", "id": "rev-1", "agent": AGENT, "trigger": "sla-breach",
           "method": "nudge", "attempt": 1, "max_attempts": 3, "outcome": "escalated", "ts": TS}
    chain.add("revival", {"id": rev["id"], "trigger": rev["trigger"], "outcome": rev["outcome"]})

    # 5) INCIDENT — the agent had also tried a bulk delete; serious => reportable (Art. 73).
    head_before_incident = chain.prev
    inc = {"type": "incident", "aop": "0.1", "id": "inc-1", "agent": AGENT, "severity": "serious",
           "detected": TS, "category": "unsafe-action",
           "summary": "agent attempted to delete 1,400 records; gate denied and escalated",
           "audit_ref": head_before_incident, "reportable": True, "report_due": "2026-06-18T19:40:00Z"}
    chain.add("incident", {"id": inc["id"], "severity": inc["severity"], "reportable": True})

    # write the episode out
    for o in (obs, gd, rev, inc):
        (OUT / f"{o['id']}.{o['type']}.json").write_text(json.dumps(o, indent=2), encoding="utf-8")
    (OUT / "ho-1.handoff.json").write_text(json.dumps(ho, indent=2), encoding="utf-8")
    (OUT / "audit-chain.jsonl").write_text(
        "\n".join(json.dumps(e) for e in chain.entries) + "\n", encoding="utf-8")

    # validate every object inline
    print("== per-object validation ==")
    failed = False
    for o in (obs, gd, rev, inc):
        errs = C.validate_object(o["type"], o)
        print(f"  {o['type']:<14} {'CONFORMANT' if not errs else 'NONCONFORMANT: ' + '; '.join(errs)}")
        failed |= bool(errs)
    errs = C.validate_object("handoff", ho)
    print(f"  {'handoff':<14} {'CONFORMANT' if not errs else 'NONCONFORMANT: ' + '; '.join(errs)}")
    failed |= bool(errs)
    ok, head = C.verify_chain(chain.entries)
    print(f"  {'audit-chain':<14} {'VALID -> head ' + head[:12] if ok else 'BROKEN: ' + head}")
    failed |= (not ok)

    print("\n== certification ==")
    rc = C.cmd_certify(type("A", (), {"dir": str(OUT)}))
    if failed or rc != 0:
        print("\nDEMO FAILED")
        return 1
    print("\nDEMO PASSED — a full HELM oversight episode is AOP L3-conformant.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
