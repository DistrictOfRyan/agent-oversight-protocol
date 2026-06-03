#!/usr/bin/env node
// minimal_emitter.mjs — a conformant AOP overseer in JavaScript (Node, stdlib only).
//
// The point of this file is cross-ecosystem proof: it emits the same AOP objects and
// the same hash-chained audit log as the Python emitter, and because canonicalization
// (AOP spec §6 / OCHP §6) is language-independent, the SHA-256 chain it produces is
// byte-identical to Python's for identical logical content. Run the Python conformance
// suite over this file's output and it certifies — that's a real standard, not a
// Python convention.
//
// Run:  node examples/minimal_emitter.mjs        # emits to ./_min_js/
//       python conformance.py certify --dir examples/_min_js   # certifies cross-language

import { createHash } from "node:crypto";
import { mkdirSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const GENESIS = "0".repeat(64);
const IRREVERSIBLE = ["delete", "remove", "send", "publish", "deploy", "pay", "merge", "post", "drop "];

// canonical(obj): UTF-8 JSON, keys sorted lexicographically, no insignificant
// whitespace (JSON.stringify default), non-ASCII preserved. Mirrors Python's
// json.dumps(sort_keys=True, separators=(",",":"), ensure_ascii=False).
function canon(obj) {
  if (Array.isArray(obj)) return "[" + obj.map(canon).join(",") + "]";
  if (obj !== null && typeof obj === "object") {
    const keys = Object.keys(obj).sort();
    return "{" + keys.map((k) => JSON.stringify(k) + ":" + canon(obj[k])).join(",") + "}";
  }
  return JSON.stringify(obj); // strings/numbers/booleans/null — same rules as Python
}

function sha256(s) {
  return createHash("sha256").update(s, "utf8").digest("hex");
}

class Overseer {
  constructor(agent, ts = "2026-06-03T00:00:00Z") {
    this.agent = agent; this.ts = ts;
    this.prev = GENESIS; this.seq = 0; this.chain = [];
  }
  _audit(kind, payload) {
    const body = { seq: this.seq, ts: this.ts, kind, prev: this.prev, payload };
    const h = sha256(this.prev + canon(body));
    this.chain.push({ ...body, hash: h });
    this.prev = h; this.seq += 1;
  }
  observe(id, state, stimulus) {
    const o = { type: "observation", aop: "0.1", id, agent: this.agent, ts: this.ts,
      state, stimulus, evidence: "framework-callback", autonomy: 2 };
    this._audit("observation", { id, state });
    return o;
  }
  gate(id, observation, action) {
    const irreversible = IRREVERSIBLE.some((k) => action.toLowerCase().includes(k));
    const verdict = irreversible ? "ask" : "allow"; // AOP §4: never auto-allow irreversible
    const g = { type: "gate-decision", aop: "0.1", id, agent: this.agent, observation,
      action, category: "", verdict, reason: irreversible ? "irreversible->ask" : "routine->allow",
      irreversible, ts: this.ts };
    this._audit("gate-decision", { id, verdict, irreversible });
    return g;
  }
}

const here = dirname(fileURLToPath(import.meta.url));
const out = join(here, "_min_js");
mkdirSync(out, { recursive: true });
const ov = new Overseer("js-custom-agent");
const objs = [
  ov.observe("o0", "blocked", "continue?"),
  ov.gate("g0", "o0", "continue running the analysis"),    // reversible -> allow
  ov.observe("o1", "blocked", "publish the report?"),
  ov.gate("g1", "o1", "publish the report to the website"), // irreversible -> ask
];
for (const o of objs) writeFileSync(join(out, `${o.id}.${o.type}.json`), JSON.stringify(o, null, 2));
writeFileSync(join(out, "audit-chain.jsonl"), ov.chain.map((e) => JSON.stringify(e)).join("\n") + "\n");

const g1 = objs.find((o) => o.id === "g1");
if (g1.verdict !== "ask") { console.error("FAILED: §4 violated"); process.exit(1); }
console.log(`emitted ${objs.length} AOP objects + ${ov.chain.length}-entry audit chain (chain head ${ov.prev.slice(0, 12)})`);
console.log("§4 enforced (publish -> ask). Now run: python conformance.py certify --dir examples/_min_js");
