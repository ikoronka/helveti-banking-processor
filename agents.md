# AI Collaboration Documentation

This document describes how AI tools were used in this project, the collaboration methodology, and how outputs were validated. It serves as the working source for the AI Usage Documentation section of the final notebook.

---

## Role of AI

AI (Claude, via Claude Code CLI) acted as a **pair coder and design sounding board** — not as an author.

Specifically used for:
- Architecting the OOP decomposition before writing any code
- Generating class scaffolding and method implementations
- Identifying edge cases in the original script's logic
- Drafting notebook markdown sections (reviewed and rewritten as needed)
- Explaining tradeoffs between design options

AI was not used as a black box. Every generated output was read, understood, and validated against the original script before being accepted.

---

## Prompting Strategy

### Principle
Prompts were iterative and constraint-driven. Rather than asking for a complete solution upfront, each prompt targeted one concern and explicitly stated what to avoid (e.g. "no abstract base classes", "no over-engineering").

### Example Prompts

**1 — Architecture exploration (before writing code)**
> "I need to refactor this procedural banking script into OOP. The requirements say single responsibility, type hints, logging instead of print, and it must be extensible. What classes would you introduce and why? Don't write code yet."

*Why this works:* Forces a design discussion before implementation. The word "yet" prevents premature code generation and keeps the response evaluable without running anything.

**2 — Constrained implementation**
> "Implement FeeCalculator as a class. It should only know about fee rules — no balance logic, no logging. Use type hints and a one-line docstring. Keep it under 20 lines."

*Why this works:* Tight scope prevents scope creep. Length constraint enforces simplicity. The explicit boundary ("no balance logic") tests whether the model respects the agreed architecture.

**3 — Validation-first**
> "Write a validation cell that runs the original script and the refactored processor on the same input, then asserts that final balances, total fees collected, and flagged transaction IDs are identical. Fail loudly if they differ."

*Why this works:* Asking for assertions rather than just print output means correctness is machine-verified, not eyeballed.

---

## Orchestration & Timing

| Stage | AI Usage |
|---|---|
| Pre-coding | Architecture design, class responsibility mapping, workflow setup (jupytext) |
| Implementation | Per-class code generation, reviewed before each commit |
| Validation | Assertion cell design, edge case identification |
| Documentation | Notebook markdown drafts, AI log synthesis |

AI was involved from the first session. Design decisions were made collaboratively before any code was written, which avoided mid-implementation rework.

---

## Validation of AI Outputs

Every AI-generated class was validated by:
1. **Reading it line by line** against the original script to verify logic parity
2. **Running the validation cell** — which asserts exact output equality
3. **Checking edge cases manually**: insufficient funds, duplicate flagging, unknown transaction types

The validation cell (`assert original == refactored`) is the machine-verifiable proof that the refactor did not alter behaviour.

---

## Limitations Encountered

*(Updated as the project progresses — see `ai_log.md` for raw notes)*

- First architecture draft suggested abstract base classes which added complexity without benefit for this scope — rejected and redirected to flat class hierarchy
- AI occasionally generated comments that described *what* code does rather than *why* — removed per project code standards

---

## Reflection

*(To be completed at end of project)*
