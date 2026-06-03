# Who is watching your AI agents?

*A short introduction to the Agent Oversight Protocol (AOP).*

We handed software the ability to act on its own — send the email, run the deploy,
move the money — and then we mostly stopped watching each step. The question that
matters now is simple, and almost nobody can answer it cleanly: **when an autonomous
agent takes an action, is anything supervising it, and can you prove it?**

AOP is a small, open standard that makes that question answerable. It describes the
loop any overseer runs around an agent — **observe** what it's doing, **gate** the
actions it may take, **escalate** the ones a human must decide, **revive** it when
it stalls — and it records every step in a tamper-evident log. Think of it as the
TLS of agent oversight: boring, verifiable, and the same no matter who built the
agent or the watcher.

**One rule does the heavy lifting.** An overseer may never auto-approve an
irreversible action. Delete, send, publish, pay, deploy — those always reach a
human. That single invariant is what separates *oversight* from *automation that
happens to log things*, and in AOP it is not a promise in a doc, it is checked by
code.

**Why now.** Three regimes are converging on exactly this gap and none was built for
agents: the EU AI Act's human-oversight and 15-day incident-reporting duties go live
August 2, 2026; NIST launched a dedicated AI Agent Standards Initiative this year,
one pillar of which is community-led open-source protocol development for agents;
and ISO/IEC 42001 is showing up in procurement. A system that emits AOP records
produces the evidence these regimes ask for as a byproduct, not as a separate
compliance project.

**It is real, not a slide.** The spec ships with a dependency-free conformance suite
and a reference implementation (HELM, an agent supervisor for Claude Desktop) whose
output certifies at the protocol's top level. You can clone it, run one command, and
verify any implementation's conformance yourself without trusting the vendor. A
complete overseer fits in about forty lines of standard-library code
([`examples/minimal_emitter.py`](../examples/minimal_emitter.py)).

**Read it, run it, implement it.** Start with the [spec](../AGENT-OVERSIGHT-PROTOCOL.md)
and [`IMPLEMENTERS.md`](../IMPLEMENTERS.md). Issues and implementations welcome. If
you are building agents that act without a human watching every step, this is the
layer you will wish you had the first time one of them does something you cannot take
back.
