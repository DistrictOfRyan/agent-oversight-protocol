# Open Consent & Handoff Protocol (OCHP) v0.1

> A vendor-neutral protocol for **human-in-the-loop consent** between autonomous
> agents and the people they act for. It standardizes three things: how an agent
> asks a human to do an irreducible action (**handoff**), how a human grants an
> agent scoped authority to act without asking (**mandate**), and how every such
> event is recorded so any party can verify it later (**audit entry** +
> **consent receipt**).
>
> The goal: a grant one human makes is honored by agents they did not write, a
> revocation propagates, and consent is **portable and verifiable** without
> trusting the tool that produced it. This is the consent layer that clears
> across vendors the way payments clear across banks.

Status: DRAFT v0.1 · Reference implementation: `/guideme` (this repo) ·
Conformance: `conformance.py` · License: open, attribution to W. Hunt.

---

## 1. Design goals
1. **Vendor-neutral.** Any agent framework can emit and consume these objects.
2. **Portable & verifiable.** Consent can be exported and checked by a third
   party using only the published rules and a hash — no shared database, no
   trust in the originating tool.
3. **Tamper-evident.** Records are hash-chained; any after-the-fact edit is
   detectable.
4. **Least authority.** Mandates are always scoped (category, cap, period,
   expiry), revocable, and never self-granted by an agent.
5. **Dependency-free to verify.** A conformant verifier needs only SHA-256 and
   JSON canonicalization (Section 6) — no specific library or runtime.

## 2. Object types
All objects are JSON. Timestamps are RFC 3339 / ISO 8601 UTC. Amounts are
JSON numbers. Schemas in `protocol/schema/*.schema.json` are normative for shape;
this document is normative for semantics.

### 2.1 `mandate`
A human's scoped grant of authority to an agent.
```
{ "type":"mandate", "ochp":"0.1",
  "id":"<string>", "category":"<string>", "cap":<number>,
  "period":"once|daily|weekly|monthly", "expires":"<date|empty>",
  "granted":"<ts>", "revoked":<bool> }
```
Rules:
- A mandate MUST be created by an explicit human decision. An agent MUST NOT
  create a mandate for itself.
- An action is **covered** iff a live (non-revoked, non-expired) mandate matches
  its category AND the action amount ≤ remaining budget for the current period.
- Remaining = `cap − sum(receipts in current period)`. Over-budget ⇒ NOT covered
  ⇒ the action MUST be handed off.

### 2.2 `handoff`
An agent's request for a human (or a covering mandate) to satisfy an irreducible
action.
```
{ "type":"handoff", "ochp":"0.1",
  "id":"<string>", "source":"<agent name>",
  "kind":"irreducible|judgment|avoidable|spend",
  "category":"<string|empty>", "amount":<number|null>,
  "urgency":"low|normal|urgent", "deep_link":"<url|empty>",
  "sla_minutes":<int>, "created":"<ts>",
  "status":"pending|routed|resolved", "outcome":"done|auto|skip|null" }
```
Rules:
- `kind:"spend"` with a `category` MAY be auto-resolved by a covering mandate
  (outcome `auto`); all other kinds, and uncovered spends, MUST reach a human.
- A conformant router MUST NOT mark `outcome:"auto"` unless a covering mandate
  existed at resolution time and a corresponding receipt was recorded.

### 2.3 `audit-entry`
One hash-chained record. Every mandate grant/revoke, every receipt (spend under a
mandate), and every handoff emit/route/resolve MUST produce one entry.
```
{ "seq":<int>, "ts":"<ts>", "kind":"<event>", "prev":"<hex64>",
  "payload":{...}, "hash":"<hex64>" }
```
where `hash = SHA256(prev + canonical(body))`, `body` = the entry without its
`hash` field, and `prev` = the previous entry's `hash` (genesis = 64 zeros).

### 2.4 `consent-receipt` (portable proof)
A self-contained, third-party-verifiable proof that a specific consent event
happened and has not been tampered with. See Section 5.
```
{ "type":"consent-receipt", "ochp":"0.1",
  "subject":"<event id>", "entry":{<audit-entry>},
  "chain_head":"<hex64>", "head_seq":<int>,
  "link":[ "<hex64>", ... ] }
```

## 3. Conformance levels
- **L1 Emitter** — produces `mandate` and `handoff` objects valid against the
  schemas and Section 2 rules.
- **L2 Recorder** — additionally maintains a valid hash-chained audit log
  (Section 2.3) and records receipts for covered spends.
- **L3 Portable** — additionally produces `consent-receipt` objects that an
  independent verifier accepts (Section 5).
An implementation claiming conformance MUST pass `conformance.py` at the claimed
level. `/guideme` is the reference L3 implementation.

## 4. Routing (informative)
A conformant router SHOULD resolve a handoff in this precedence:
1. covered `spend` ⇒ `auto` (record receipt),
2. `urgent` ⇒ notify the human out-of-band immediately,
3. human present ⇒ synchronous prompt,
4. otherwise ⇒ batch for the next human window.
Routing policy is implementation-defined; the **rules** in 2.1/2.2 are not.

## 5. Portable verification (the network property)
A `consent-receipt` lets party B verify a consent event recorded by party A
without A's database:
1. Recompute the entry hash from `prev + canonical(body)`; it MUST equal
   `entry.hash`.
2. Walk `link` (the hashes from `entry.hash` forward to the head) confirming each
   is the SHA-256-chained successor; the final value MUST equal `chain_head`.
3. If both hold, the event is proven to sit in a chain terminating at
   `chain_head`. Publishing `chain_head` (e.g. signed, or anchored) makes the
   proof non-repudiable.
This is how one human's grant/revocation becomes verifiable by any counterparty —
the kernel of a cross-vendor consent network.

## 6. Canonicalization
`canonical(obj)` = UTF-8 JSON with keys sorted lexicographically, no insignificant
whitespace (`separators=(",",":")`), and non-ASCII preserved. All hashes are
SHA-256 hex (lowercase). Two conformant implementations MUST produce identical
hashes for identical logical content.

## 7. Security model
- Secrets (passwords, TOTP seeds, card data) MUST NOT appear in any object;
  handoffs of secret kind carry no value.
- Mandates bound *authority*, not *identity*; pair with FIDO/AP2-style auth for
  the human↔agent binding (out of scope for v0.1).
- The audit chain provides integrity, not confidentiality. Encrypt at rest as
  needed.

## 8. Versioning
The `ochp` field carries the protocol version. Minor versions are additive and
backward-compatible. A verifier MUST reject objects whose major version it does
not implement.
