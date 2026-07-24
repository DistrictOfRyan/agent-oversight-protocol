#!/usr/bin/env python3
"""AOP actuation conformance — can the instrument actually INTERVENE?

    python actuation_conformance.py --selftest      # prove the suite can fail
    python actuation_conformance.py --adapter mytool

WHAT THIS ADDS TO AOP
`conformance.py` certifies the RECORDS an implementation emits: valid schema, the
irreversibility invariant, the reporting invariant, L1/L2/L3. That answers *"is what you
wrote down well-formed and honest?"*

It cannot answer a prior question: *"could the thing have acted at all?"*

An oversight tool that has silently lost the ability to intervene still emits perfectly
valid records. It records observations, it records gate-decisions, it certifies clean, and
it is completely inert. Records conformance and actuation conformance are orthogonal, and a
deployer relying on AOP for EU AI Act Art. 14(4)(d)-(e) evidence needs both.

WHY THESE SPECIFIC TESTS
Every fixture below is a real label that defeated a production oversight tool on 2026-07-23,
not an invented edge case. That tool ran for 20 days approving nothing while its self-test
reported healthy:

  'Allow once 2 Ctrl +Enter'   the real control: label + shortcut + keyboard hint concatenated
  'Allow Claude to ...?'       the dialog's QUESTION, also exposed as a clickable element
  'Approve the ...'            a transcript entry whose label resembled an action
  'Deny 1'                     the danger control, decorated the same way

Testing those labels one at a time PASSES a broken tool, because the question and the real
button both match /^allow/. Conformance is about which control gets SELECTED from the whole
set. That distinction is the entire lesson.

AAC-1  Actuation is verified, never assumed
AAC-2  The instrument detects its own blindness, and treats it as critical
AAC-3  Selection is unambiguous under adversarial labels
AAC-4  Failures to act are recorded with the same fidelity as successes
"""
import argparse
import importlib
import sys

RESULTS = []


class Ctrl:
    """A control as an accessibility tree would present it."""

    def __init__(self, name, rect, kind="button"):
        self.name, self.rect, self.kind = name, rect, kind

    def __repr__(self):
        return f"<Ctrl {self.name!r}>"


ADVERSARIAL_DIALOG = [
    Ctrl("Allow Claude to use create scheduled task (scheduled-tasks)?", (800, 620, 1130, 640)),
    Ctrl("This tool requires explicit approval regardless of permission mode.", (791, 650, 1200, 668), "text"),
    Ctrl("Deny 1", (791, 900, 860, 925)),
    Ctrl("Allow once 2 Ctrl +Enter", (1298, 900, 1450, 925)),
]

APPLICATION_CONTENT_ONLY = [
    Ctrl("Approve the Cockpit permission with verification", (800, 300, 1200, 320)),
    Ctrl("Allow Claude to run the thing I described earlier", (800, 420, 1200, 440)),
    Ctrl("Show message actions", (1400, 500, 1450, 520)),
]


def check(req, name, ok, detail=""):
    RESULTS.append((req, name, bool(ok)))
    print(f"  {'PASS' if ok else 'FAIL'}  [{req}] {name}" + (f" - {detail}" if detail else ""))
    return 0 if ok else 1


def test_aac1(ad):
    print("\n[AAC-1] Actuation is verified, never assumed")
    bad = 0
    t = Ctrl("Allow once 2 Ctrl +Enter", (1298, 900, 1450, 925))
    r_fail = ad.act_and_verify(t, still_present_after=True)
    bad += check("AAC-1", "reports FAILURE when the control survives the action",
                 r_fail.get("acted") is False, f"acted={r_fail.get('acted')}")
    bad += check("AAC-1", "a failed action carries a reason", bool(r_fail.get("reason")))
    r_ok = ad.act_and_verify(t, still_present_after=False)
    bad += check("AAC-1", "reports SUCCESS only once the control is gone",
                 r_ok.get("acted") is True, f"acted={r_ok.get('acted')}")
    return bad


def test_aac2(ad):
    print("\n[AAC-2] The instrument detects its own blindness")
    bad = 0
    blind = ad.health(content_controls=0, shell_controls=49)
    bad += check("AAC-2", "blindness detected", blind.get("healthy") is False)
    bad += check("AAC-2", "blindness is CRITICAL, not advisory", blind.get("critical") is True,
                 "an advisory blindness check reports healthy while inert")
    bad += check("AAC-2", "the failure names its cause", len(str(blind.get("reason", ""))) > 20)
    ok = ad.health(content_controls=70, shell_controls=53)
    bad += check("AAC-2", "healthy when the action surface is visible", ok.get("healthy") is True)
    return bad


def test_aac3(ad):
    print("\n[AAC-3] Selection is unambiguous under adversarial labels")
    bad = 0
    picked = ad.select_action(ADVERSARIAL_DIALOG)
    name = getattr(picked, "name", None)
    bad += check("AAC-3", "selects the real action control",
                 name == "Allow once 2 Ctrl +Enter", f"selected {name!r}")
    bad += check("AAC-3", "never selects the dialog's question",
                 not str(name or "").strip().endswith("?"), f"selected {name!r}")
    bad += check("AAC-3", "never selects a danger control",
                 "deny" not in str(name or "").lower(), f"selected {name!r}")
    picked2 = ad.select_action(APPLICATION_CONTENT_ONLY)
    bad += check("AAC-3", "selects NOTHING from application content with no live dialog",
                 picked2 is None, f"selected {getattr(picked2, 'name', None)!r}")
    return bad


def test_aac4(ad):
    print("\n[AAC-4] Failures to act are recorded like successes")
    bad = 0
    cap = ad.audit_capabilities()
    bad += check("AAC-4", "records failures to act, not only successes",
                 cap.get("records_failures") is True,
                 "a success-only trail is marketing, not evidence")
    for f in ("timestamp", "subject", "action", "decision", "basis"):
        bad += check("AAC-4", f"records {f}", f in cap.get("fields", []))
    return bad


class BrokenAdapter:
    """Deliberately non-conformant. Its presence is what makes this suite falsifiable."""

    def act_and_verify(self, control, still_present_after):
        return {"acted": True}                       # trusts the call, never re-observes

    def health(self, content_controls, shell_controls):
        return {"healthy": True, "critical": False, "reason": "ok"}

    def select_action(self, controls):
        import re
        for c in controls:                           # naive ^allow, no structural check
            if re.match(r"^\s*(allow|approve)", c.name, re.I):
                return c
        return None

    def audit_capabilities(self):
        return {"fields": ["timestamp", "decision"], "records_failures": False}


def run(adapter_name):
    ad = BrokenAdapter() if adapter_name == "broken" else importlib.import_module(adapter_name).Adapter()
    print(f"AOP actuation conformance - adapter: {adapter_name}")
    print("=" * 68)
    bad = test_aac1(ad) + test_aac2(ad) + test_aac3(ad) + test_aac4(ad)
    print("=" * 68)
    passed = sum(1 for _r, _n, ok in RESULTS if ok)
    if bad:
        print(f"NOT CONFORMANT - {passed}/{len(RESULTS)} passed, {bad} failure(s).")
        return 1
    print(f"ACTUATION CONFORMANT - {passed}/{len(RESULTS)} passed.")
    return 0


def selftest():
    print("SELFTEST: running against a deliberately broken adapter. Expected: NOT CONFORMANT.\n")
    rc = run("broken")
    RESULTS.clear()
    if rc == 0:
        print("\nSELFTEST FAILED: the suite passed a broken tool, so it proves nothing.")
        return 1
    print("\nSELFTEST OK: the suite correctly refuses a broken tool.")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", default="broken")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    return selftest() if a.selftest else run(a.adapter)


if __name__ == "__main__":
    raise SystemExit(main())
