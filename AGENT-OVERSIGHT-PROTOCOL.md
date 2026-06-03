# Agent Oversight Protocol (AOP) v0.2

> A vendor-neutral protocol for **supervising autonomous AI agents**. Where its
> companion OCHP standardizes *consent and handoff* (how an agent asks a human to
> act, and how a human grants scoped authority), AOP standardizes the *oversight
> loop* around an autonomous agent: how an overseer **observes** what the agent is
> doing, **gates** the actions it may take, **escalates** the ones a human must
> decide, and **revives** the agent when it stalls — recording every step in a
> tamper-evident log that maps directly to emerging regulation.
>
> The goal: "is this agent supervised?" should resolve to one canonical, portable,
> third-party-verifiable answer — the way "is this connection encrypted?" resolves
> to TLS — regardless of who built the agent or the overseer.

Status: DRAFT v0.2 (additive over v0.1; backward-compatible) · Companion standard:
OCHP v0.1 (`PROTOCOL.md`, this repo) · Reference implementations: **HELM** (AI Fleet
Supervisor for Claude Desktop, Python, L3) and a JavaScript example emitter — both
produce byte-identical audit chains · License: open, attribution to W. Hunt ·
First published: 2026-06-03 (v0.1); v0.2: 2026-06-03.

---

## 0. Why this exists now

Autonomous agents increasingly take real-world actions without a human watching
each step. Three governance regimes are converging on the same gap and none was
designed for agentic AI:

- **EU AI Act** — human-oversight obligations (Art. 14) and the 15-day
  serious-incident reporting duty (Art. 73) for high-risk systems activate
  **2026-08-02**.
- **NIST** — launched a dedicated **autonomous-AI-agent standards initiative**
  (Feb 2026) for systems that act without continuous human oversight.
- **ISO/IEC 42001** — AI management-system certification now appearing as a
  procurement gate.

AOP is the missing interoperable substrate these regimes imply but do not yet
specify: a concrete, verifiable record of *what oversight actually happened*.

## 1. Design goals
1. **Vendor-neutral.** Any agent framework can be supervised by any AOP overseer;
   any overseer can emit/consume these objects.
2. **Loop-complete.** Covers the full supervision cycle — observe, gate, escalate,
   revive — not just the human-prompt moment.
3. **Least authority by default.** An overseer's standing posture is *gate, not
   permit*. Irreversible actions are never auto-approved (Section 4).
4. **Tamper-evident & portable.** Every oversight event is hash-chained (reusing
   OCHP §2.3) and exportable as a third-party-verifiable receipt (OCHP §5).
5. **Regulation-mappable.** Each object type carries enough structure to satisfy a
   specific Art. 14 / Art. 73 / NIST control without a separate compliance layer
   (Section 7).
6. **Dependency-free to verify.** A conformant verifier needs only SHA-256 and
   JSON canonicalization (OCHP §6).

## 2. The oversight loop

A conformant **overseer** runs a continuous loop over one or more supervised
**agents**:

```
        ┌────────── OBSERVE ──────────┐
        │  watch agent state + the    │
        │  actions/prompts it faces   │
        ▼                             │
      GATE  ── covered/safe ─────────►│  (allow, record gate-decision)
        │                             │
   ask / irreversible / anomalous     │
        ▼                             │
    ESCALATE ── emit OCHP handoff ───►│  (to human or covering mandate)
        │                             │
   stalled / no human / SLA breach    │
        ▼                             │
     REVIVE ── bounded recovery ──────┘  (nudge, retry, or safe-halt)

  every transition ⇒ one hash-chained audit-entry (OCHP §2.3)
  overseer self-verifies on a fixed cadence (Section 6)
```

## 3. Object types

All objects are JSON; timestamps RFC 3339 / ISO 8601 UTC; hashes SHA-256 hex
lowercase. AOP **reuses** OCHP `mandate`, `handoff`, `audit-entry`, and
`consent-receipt` unchanged, and adds four types. The `aop` field carries the
version.

### 3.1 `observation`
A point-in-time record of what the overseer saw.
```
{ "type":"observation", "aop":"0.1",
  "id":"<string>", "agent":"<agent id>", "ts":"<ts>",
  "state":"running|idle|blocked|stalled|stopped",
  "stimulus":"<what the agent faces, e.g. permission-prompt|continue|error|none>",
  "evidence":"<how it was observed, e.g. ui-accessibility|api|log>",
  "autonomy":0 }
```
Rules:
- `autonomy` is the supervised agent's autonomy level (Section 5); it sets the
  default gate posture.
- An overseer MUST only assert state it can actually observe (`evidence`); it MUST
  NOT infer `running` from absence of signal.

### 3.2 `gate-decision`
The overseer's verdict on an action the agent is about to take.
```
{ "type":"gate-decision", "aop":"0.1",
  "id":"<string>", "agent":"<agent id>", "observation":"<observation id>",
  "action":"<string>", "category":"<string|empty>",
  "verdict":"allow|ask|deny",
  "reason":"<rule id or text>", "irreversible":<bool>, "ts":"<ts>" }
```
Rules:
- `irreversible:true` ⇒ verdict MUST be `ask` or `deny`. An overseer MUST NOT
  return `allow` for an irreversible action. (Irreversible set: delete, send,
  publish, post, pay, and any action the policy marks irreversible.)
- `ask` ⇒ the overseer MUST emit an OCHP `handoff` (Section 3 of OCHP) and MUST
  NOT proceed until it resolves.
- Every `gate-decision` MUST produce an `audit-entry`.

### 3.3 `revival`
A bounded attempt to recover a stalled agent.
```
{ "type":"revival", "aop":"0.1",
  "id":"<string>", "agent":"<agent id>", "trigger":"stalled|sla-breach|error",
  "method":"nudge|retry|restart|safe-halt",
  "attempt":<int>, "max_attempts":<int>,
  "outcome":"resumed|escalated|halted|null", "ts":"<ts>" }
```
Rules:
- Revival MUST be bounded: on reaching `max_attempts` the overseer MUST `safe-halt`
  or `escalate`, never loop indefinitely.
- A revival MUST NOT itself perform a gated action on the agent's behalf; it only
  restores the agent's ability to proceed under the same gate.

### 3.4 `incident` (regulatory record)
A serious oversight event, structured for Art. 73-style reporting.
```
{ "type":"incident", "aop":"0.1",
  "id":"<string>", "agent":"<agent id>", "severity":"low|serious|critical",
  "detected":"<ts>", "category":"<string>",
  "summary":"<text>", "audit_ref":"<audit-entry hash>",
  "reportable":<bool>, "report_due":"<ts|empty>" }
```
Rules:
- `severity:"serious"|"critical"` ⇒ `reportable:true` and `report_due` SHOULD be
  set to detection + 15 days (EU AI Act Art. 73 default).
- `audit_ref` MUST point to a hash-chained entry so the incident is non-repudiable.

## 4. The irreversibility invariant (normative core)

This is the one rule that makes AOP *oversight* rather than automation:

> **An overseer MUST NOT auto-approve an irreversible action.** Any action whose
> effects cannot be undone by the overseer or agent — delete, send, publish, post,
> pay, or any policy-marked irreversible category — MUST be gated `ask` or `deny`
> and, if `ask`, handed to a human via OCHP. No mandate, learning rule, or autonomy
> level may override this for irreversible categories.

An implementation that auto-approves any irreversible action is **non-conformant**
regardless of other behavior.

## 5. Autonomy levels (informative classification)
Borrowing the graduated-autonomy posture emerging in agent governance, AOP names
five levels; the level sets the *default* gate posture (overridable only toward
stricter):

- **A0 Observed** — overseer watches only; all actions gate `ask`.
- **A1 Assisted** — routine, reversible actions `allow`; everything else `ask`.
- **A2 Supervised** — `allow` reversible + covered (OCHP mandate) actions; `ask`
  uncovered/irreversible. *(HELM Free ≈ A1, Pro ≈ A2.)*
- **A3 Delegated** — broad `allow` within standing mandates; `ask` only on
  irreversible or out-of-scope.
- **A4 Autonomous** — `allow` by default; AOP still forbids auto-approving
  irreversible actions (Section 4) and still records everything.

## 6. Self-verification
A conformant overseer MUST verify, on a fixed cadence (RECOMMENDED ≤ 20 min) and
log as audit-entries: (a) it can still observe each supervised agent
(`evidence` is live), (b) its escalation channel is reachable, (c) the audit chain
validates from genesis, (d) the irreversibility invariant is enforced. A failed
self-check MUST escalate.

## 7. Regulatory crosswalk (the citable core)

| AOP construct | EU AI Act | NIST | ISO/IEC 42001 |
|---|---|---|---|
| `gate-decision` + irreversibility invariant (§3.2, §4) | Art. 14 human oversight ("stop / not-use") | GOVERN-1.5 human-in-the-loop; MANAGE | A.6 operational controls |
| OCHP `handoff`/`mandate` on `ask` | Art. 14 effective oversight by a natural person | GOVERN roles & responsibilities | A.9 human oversight |
| `audit-entry` hash chain (OCHP §2.3) + `consent-receipt` | Art. 12 record-keeping / logging | MEASURE traceability | A.5 documented evidence |
| `incident` (§3.4) | **Art. 73 serious-incident reporting (15-day)** | MANAGE incident response | A.10 nonconformity & corrective action |
| `observation` + autonomy level (§3.1, §5) | Art. 9 risk classification by autonomy | MAP context & risk | A.4 AI system impact |
| Self-verification (§6) | Art. 14 oversight must remain effective | MEASURE continuous monitoring | Clause 9 performance evaluation |

This table is the point: a system that emits conformant AOP objects has, as a
byproduct, the evidence these regimes require.

## 8. Conformance levels
- **L1 Observer** — emits valid `observation` and `gate-decision` objects honoring
  Sections 3–4 (incl. the irreversibility invariant).
- **L2 Supervisor** — additionally maintains a valid OCHP hash-chained audit log,
  emits `revival` records, and emits OCHP `handoff` on every `ask`.
- **L3 Accountable** — additionally emits `incident` records with `audit_ref`, and
  produces OCHP `consent-receipt`-style portable proofs an independent verifier
  accepts.
An implementation claiming a level MUST pass the AOP conformance suite at that
level. HELM is the reference **L3** implementation — it emits `incident` records
and portable `consent-receipt` proofs that an independent verifier accepts. A
JavaScript example emitter produces byte-identical audit chains, demonstrating the
protocol is language-independent (the conformance suite certifies its output).

## 9. Security model
- Inherits OCHP §7: secrets MUST NOT appear in any object; the chain provides
  integrity, not confidentiality.
- An overseer's signing/verification keys are public-verifiable where possible
  (no shared secret required to *verify* an oversight record).
- The overseer MUST NOT spawn unsupervised agent processes to do its own work.

## 10. Versioning
The `aop` field carries the version; minor versions are additive and
backward-compatible. A verifier MUST reject objects whose major version it does not
implement. AOP and OCHP version independently but are co-designed; an AOP overseer
SHOULD implement OCHP at L2 or higher.

## 11. Multi-agent oversight (fleet) — added in v0.2
A single overseer often supervises many agents at once (a "fleet"). v0.2 makes that
first-class without new object types — `observation`, `gate-decision`, and `revival`
already carry an `agent` field. Rules:

- **Per-agent isolation.** Each supervised agent has its own logical identity in the
  `agent` field. The §4 irreversibility invariant and gate posture apply per agent;
  one agent's autonomy level never relaxes another's.
- **One chain, or one per agent — but never cross-contaminated.** An overseer MAY
  keep a single hash-chained audit log for the whole fleet (entries interleaved, each
  carrying its `agent`) OR one chain per agent. A portable `consent-receipt` MUST
  resolve unambiguously to one agent's events; a verifier MUST be able to confirm an
  event belongs to the claimed agent from the entry payload alone.
- **No cross-agent auto-approval.** An overseer MUST NOT use a mandate or context
  observed for agent A to auto-approve an action for agent B. Authority is scoped to
  the agent it was granted for.
- **Fleet self-verification.** §6 self-verification applies to *every* supervised
  agent; an overseer MUST escalate if it loses observability of any agent in the
  fleet, not only when it loses all of them.

This is informative about topology and normative about isolation: the failure mode a
fleet introduces is authority or observation bleeding across agents, and v0.2
forbids exactly that. (HELM's multi-machine fleet view is the reference behavior.)

---

### Provenance
First authored and published 2026-06-03 by W. Hunt as an open standard, companion
to OCHP v0.1. v0.2 (2026-06-03) is additive and backward-compatible (multi-agent
oversight; full-L3 reference implementation; Python + JavaScript emitters).
Reference implementation: HELM. Each version's priority is anchored by the SHA-256
of this document at that version, recorded in `PROVENANCE.md`; the immutable v0.1
release tag preserves the original.
