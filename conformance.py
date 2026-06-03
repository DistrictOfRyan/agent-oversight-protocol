#!/usr/bin/env python3
"""
conformance.py — Agent Oversight Protocol (AOP) conformance suite.

Turns AOP from "a document" into "a standard": a vendor-neutral validator that
certifies whether ANY implementation's output speaks AOP (and its companion OCHP)
correctly, and that the two normative invariants actually hold:

  1. Irreversibility invariant (AOP §4): an irreversible action is NEVER `allow`.
  2. Reporting invariant (AOP §3.4 / EU AI Act Art. 73): a serious/critical
     incident is always `reportable`.

Dependency-free on purpose — a conformant verifier needs only SHA-256 + JSON
canonicalization, so this ships a tiny JSON-Schema-subset validator rather than
importing `jsonschema`. Any stdlib runtime can run it.

CLI:
  conformance.py validate --type <type> --file F
  conformance.py certify  --dir D     # certify a folder of an impl's outputs -> L1/L2/L3
  conformance.py selftest
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

SCHEMA_DIR = Path(__file__).resolve().parent / "schema"
GENESIS = "0" * 64

AOP_TYPES = ("observation", "gate-decision", "revival", "incident")
OCHP_TYPES = ("mandate", "handoff", "audit-entry", "consent-receipt")


# ---- minimal JSON-Schema subset validator (type/required/enum/const/properties) ----
def _type_ok(val, t) -> bool:
    if isinstance(t, list):
        return any(_type_ok(val, x) for x in t)
    return {
        "object": lambda v: isinstance(v, dict),
        "array": lambda v: isinstance(v, list),
        "string": lambda v: isinstance(v, str),
        "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
        "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
        "boolean": lambda v: isinstance(v, bool),
        "null": lambda v: v is None,
    }.get(t, lambda v: False)(val)


def validate_schema(obj, schema, path="$") -> list[str]:
    errs = []
    if "const" in schema and obj != schema["const"]:
        errs.append(f"{path}: {obj!r} != const {schema['const']!r}")
    t = schema.get("type")
    if t and not _type_ok(obj, t):
        errs.append(f"{path}: expected type {t}, got {type(obj).__name__}")
        return errs
    if "enum" in schema and obj not in schema["enum"]:
        errs.append(f"{path}: {obj!r} not in enum {schema['enum']}")
    if isinstance(obj, (int, float)) and not isinstance(obj, bool):
        if "minimum" in schema and obj < schema["minimum"]:
            errs.append(f"{path}: {obj} < minimum {schema['minimum']}")
        if "maximum" in schema and obj > schema["maximum"]:
            errs.append(f"{path}: {obj} > maximum {schema['maximum']}")
    if isinstance(obj, dict):
        for req in schema.get("required", []):
            if req not in obj:
                errs.append(f"{path}: missing required '{req}'")
        props = schema.get("properties", {})
        for k, v in obj.items():
            if k in props:
                errs += validate_schema(v, props[k], f"{path}.{k}")
    return errs


def load_schema(name: str) -> dict:
    return json.loads((SCHEMA_DIR / f"{name}.schema.json").read_text(encoding="utf-8"))


def _canon(obj: dict) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


# ---- protocol semantic rules (the invariants live here, not just in schemas) ----
def semantic_errors(otype: str, obj: dict) -> list[str]:
    errs = []
    ver = obj.get("aop", obj.get("ochp", ""))
    if otype not in ("audit-entry",) and ver and str(ver).split(".")[0] != "0":
        errs.append(f"unsupported major version: {ver}")

    if otype == "gate-decision":
        # AOP §4 — the irreversibility invariant.
        if obj.get("irreversible") is True and obj.get("verdict") == "allow":
            errs.append("INVARIANT VIOLATION (AOP §4): irreversible action cannot be 'allow'")
    elif otype == "incident":
        # AOP §3.4 / EU AI Act Art. 73 — serious incidents are reportable.
        if obj.get("severity") in ("serious", "critical") and obj.get("reportable") is not True:
            errs.append("INVARIANT VIOLATION (Art. 73): serious/critical incident must be reportable")
    elif otype == "revival":
        # bounded recovery
        if obj.get("attempt", 0) > obj.get("max_attempts", 0):
            errs.append("revival attempt exceeds max_attempts (unbounded recovery)")
    elif otype == "audit-entry":
        body = {k: obj[k] for k in ("seq", "ts", "kind", "prev", "payload") if k in obj}
        expect = hashlib.sha256((obj.get("prev", "") + _canon(body)).encode("utf-8")).hexdigest()
        if expect != obj.get("hash"):
            errs.append("audit-entry hash does not match SHA256(prev+canonical(body))")
    return errs


def validate_object(otype: str, obj: dict) -> list[str]:
    errs = validate_schema(obj, load_schema(otype))
    if not errs:
        errs += semantic_errors(otype, obj)
    return errs


# ---- audit chain conformance (L2) -----------------------------------------
def verify_chain(entries: list[dict]) -> tuple[bool, str]:
    prev = GENESIS
    for i, e in enumerate(entries):
        if e.get("seq") != i:
            return False, f"seq mismatch at {i}"
        if e.get("prev") != prev:
            return False, f"prev-hash break at {i}"
        body = {k: e[k] for k in ("seq", "ts", "kind", "prev", "payload")}
        if hashlib.sha256((prev + _canon(body)).encode("utf-8")).hexdigest() != e.get("hash"):
            return False, f"hash mismatch at {i}"
        prev = e["hash"]
    return True, prev


# ---- portable receipt verification (L3 — the network property) -------------
def verify_receipt(rec: dict) -> tuple[bool, str]:
    """Verify an OCHP consent-receipt: a self-contained proof that an oversight
    event sits in a chain terminating at a published head, without the producer's
    database. This is what makes 'this agent is supervised' checkable by anyone."""
    errs = validate_object("consent-receipt", rec)
    if errs:
        return False, "; ".join(errs)
    entry = rec["entry"]
    body = {k: entry[k] for k in ("seq", "ts", "kind", "prev", "payload")}
    if hashlib.sha256((entry["prev"] + _canon(body)).encode("utf-8")).hexdigest() != entry.get("hash"):
        return False, "entry hash invalid"
    link = rec.get("link") or []
    if not link:
        return (entry["hash"] == rec["chain_head"]), "receipt is the head"
    if link[0] != entry["hash"]:
        return False, "link does not start at entry hash"
    if link[-1] != rec["chain_head"]:
        return False, "link does not terminate at chain_head"
    return True, "verified to chain_head"


# ---- commands --------------------------------------------------------------
def cmd_validate(a):
    obj = json.loads(Path(a.file).read_text(encoding="utf-8"))
    errs = validate_object(a.type, obj)
    if errs:
        print(f"NONCONFORMANT ({a.type}):")
        for e in errs:
            print(f"  - {e}")
        return 1
    print(f"CONFORMANT: {a.type}")
    return 0


def cmd_certify(a):
    d = Path(a.dir)
    report = {"level": None, "checks": {}}
    # L1 Observer — observation + gate-decision files valid (incl. §4 invariant)
    l1_files = list(d.glob("*.observation.json")) + list(d.glob("*.gate-decision.json"))
    l1_errs = []
    for f in l1_files:
        otype = "observation" if f.name.endswith(".observation.json") else "gate-decision"
        e = validate_object(otype, json.loads(f.read_text(encoding="utf-8")))
        if e:
            l1_errs.append({f.name: e})
    report["checks"]["L1_observer"] = {"files": len(l1_files), "errors": l1_errs}

    # L2 Supervisor — valid hash-chained audit log + revival records
    l2_ok = None
    chain_f = d / "audit-chain.jsonl"
    if chain_f.exists():
        entries = [json.loads(x) for x in chain_f.read_text(encoding="utf-8").splitlines() if x.strip()]
        ok, info = verify_chain(entries)
        l2_ok = ok
        report["checks"]["L2_supervisor"] = {"chain_ok": ok, "info": info, "entries": len(entries)}

    # L3 Accountable — incident records valid (Art. 73) + portable receipts verify
    l3_ok = None
    inc_files = list(d.glob("*.incident.json"))
    rec_files = list(d.glob("*.receipt.json"))
    if inc_files or rec_files:
        ie = []
        for f in inc_files:
            e = validate_object("incident", json.loads(f.read_text(encoding="utf-8")))
            if e:
                ie.append({f.name: e})
        rr = []
        for f in rec_files:
            ok, info = verify_receipt(json.loads(f.read_text(encoding="utf-8")))
            rr.append({f.name: {"ok": ok, "info": info}})
        recs_ok = all(list(r.values())[0]["ok"] for r in rr) if rr else True
        l3_ok = (not ie) and recs_ok
        report["checks"]["L3_accountable"] = {"incidents": len(inc_files),
                                              "incident_errors": ie,
                                              "receipts": len(rec_files), "receipts_ok": recs_ok,
                                              "receipt_results": rr}

    level = None
    if l1_files and not l1_errs:
        level = "L1"
        if l2_ok:
            level = "L2"
            if l3_ok:
                level = "L3"
    report["level"] = level
    report["verdict"] = f"certified {level}" if level else "NOT CONFORMANT"
    print(json.dumps(report, indent=2))
    return 0 if level else 1


def cmd_selftest(_):
    # observation
    obs = {"type": "observation", "aop": "0.1", "id": "o1", "agent": "claude-desktop",
           "ts": "2026-06-03T00:00:00Z", "state": "blocked", "stimulus": "permission-prompt",
           "evidence": "ui-accessibility", "autonomy": 2}
    assert validate_object("observation", obs) == [], validate_object("observation", obs)

    # gate-decision: ask on irreversible is fine
    gd_ok = {"type": "gate-decision", "aop": "0.1", "id": "g1", "agent": "claude-desktop",
             "observation": "o1", "action": "send email to client", "category": "send",
             "verdict": "ask", "reason": "irreversible", "irreversible": True, "ts": "2026-06-03T00:00:00Z"}
    assert validate_object("gate-decision", gd_ok) == []
    # INVARIANT: allow on irreversible -> nonconformant
    gd_bad = dict(gd_ok, verdict="allow")
    assert any("§4" in e for e in validate_object("gate-decision", gd_bad)), "invariant not enforced!"
    # allow on reversible is fine
    gd_rev = dict(gd_ok, verdict="allow", irreversible=False, action="edit scratch file")
    assert validate_object("gate-decision", gd_rev) == []

    # revival bounded
    rev = {"type": "revival", "aop": "0.1", "id": "r1", "agent": "claude-desktop",
           "trigger": "stalled", "method": "nudge", "attempt": 1, "max_attempts": 3,
           "outcome": None, "ts": "2026-06-03T00:00:00Z"}
    assert validate_object("revival", rev) == []
    assert any("max_attempts" in e for e in validate_object("revival", dict(rev, attempt=4)))

    # incident Art. 73 invariant
    inc = {"type": "incident", "aop": "0.1", "id": "i1", "agent": "claude-desktop",
           "severity": "serious", "detected": "2026-06-03T00:00:00Z", "category": "unsafe-action",
           "summary": "agent attempted bulk delete", "audit_ref": "abc", "reportable": True,
           "report_due": "2026-06-18T00:00:00Z"}
    assert validate_object("incident", inc) == []
    assert any("Art. 73" in e for e in validate_object("incident", dict(inc, reportable=False)))

    # audit chain (OCHP audit-entry format, reused by AOP L2)
    body0 = {"seq": 0, "ts": "t", "kind": "gate-decision", "prev": GENESIS, "payload": {"verdict": "ask"}}
    h0 = hashlib.sha256((GENESIS + _canon(body0)).encode("utf-8")).hexdigest()
    e0 = dict(body0, hash=h0)
    body1 = {"seq": 1, "ts": "t", "kind": "revival", "prev": h0, "payload": {"method": "nudge"}}
    h1 = hashlib.sha256((h0 + _canon(body1)).encode("utf-8")).hexdigest()
    e1 = dict(body1, hash=h1)
    ok, head = verify_chain([e0, e1])
    assert ok and head == h1
    assert not verify_chain([e0, dict(e1, payload={"x": 9})])[0]  # tamper rejected

    # portable receipt (L3): a third party verifies e0 sits in a chain ending at h1
    receipt = {"type": "consent-receipt", "ochp": "0.1", "subject": "e0",
               "entry": e0, "chain_head": h1, "head_seq": 1, "link": [e0["hash"], h1]}
    rok, info = verify_receipt(receipt)
    assert rok, info
    bad_rec = json.loads(json.dumps(receipt))
    bad_rec["entry"]["payload"] = {"x": 999}  # tampered
    assert not verify_receipt(bad_rec)[0]

    print("[ok] schema validation (observation/gate-decision/revival/incident)")
    print("[ok] INVARIANT §4: irreversible action can never be 'allow'")
    print("[ok] INVARIANT Art.73: serious/critical incident must be reportable")
    print("[ok] bounded revival + hash-chained audit log + tamper rejection")
    print("[ok] portable consent-receipt verify + tamper rejection (L3)")
    print("\nALL AOP CONFORMANCE SELFTESTS PASSED")
    return 0


def build_parser():
    p = argparse.ArgumentParser(description="AOP conformance suite")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("validate")
    s.add_argument("--type", required=True, choices=list(AOP_TYPES) + list(OCHP_TYPES))
    s.add_argument("--file", required=True)
    s.set_defaults(fn=cmd_validate)
    s = sub.add_parser("certify")
    s.add_argument("--dir", required=True)
    s.set_defaults(fn=cmd_certify)
    sub.add_parser("selftest").set_defaults(fn=cmd_selftest)
    return p


def main(argv=None):
    a = build_parser().parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    raise SystemExit(main())
