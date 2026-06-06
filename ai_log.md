# AI Usage Log

Raw session notes. Synthesised into `agents.md` → notebook Section 7 at the end.

---

## Session 1 — 2026-06-06 | Project planning & architecture design

**Tool:** Claude (claude-sonnet-4-6) via Claude Code CLI

### What was covered
- Evaluated the original procedural script — identified mixed concerns, poor naming (`a`, `amt`, `tp`), bare `print()` statements, no type hints, no structure
- Designed the OOP architecture before writing any code
- Discussed workflow: develop in `.py` with jupytext, export to `.ipynb` only for submission
- Reviewed assignment requirements (Focus A, 7 mandatory notebook sections, CSV submission)
- Set up project scaffolding: CLAUDE.md, agents.md, ai_log.md, .gitignore

### Prompts used (paraphrased)
1. *"This is an individual university project to refactor a banking processor. Plan it out and explain it to me because I need it translated to non boring stuff."*
2. *"These are the project specifics [pasted full rubric]. Could you incorporate that into your plan?"*
3. *"What do you estimate the time effort to be if I use AI assisted coding?"* → ~3–4 hours
4. *"In what format would you recommend to document it?"* → ai_log.md during work, synthesise at end
5. *"Go through all the deliverables once more, very concise."*
6. *"Create a master prompt for the agent to pair code with me. Emphasise granular commits, make me look smart, include jupytext install instructions."*

### Design decisions made & rationale
- **5-class design** (Transaction, TransactionType, FeeCalculator, TransactionProcessor, TransactionReport) — single responsibility, easy to extend with new transaction types later
- **`logging` over `print()`** — timestamps, severity levels, redirectable without touching business logic
- **`transactions.csv` as submission dataset** — original data was hardcoded; loading from CSV makes the notebook reproducible for anyone
- **Flat class hierarchy, no ABCs** — the task does not require polymorphism, adding abstractions would be over-engineering
- **Jupytext workflow** — `.py` file is the source of truth, git-tracked; notebook generated at submission only

### What was accepted vs. changed
- Architecture accepted as proposed — no significant changes
- First suggestion included abstract base classes → redirected to flat hierarchy (noted as AI over-engineering instinct)
- Commit protocol designed collaboratively, conventional commit format chosen for clarity

### AI errors / corrections
- Initial architecture draft leaned toward over-abstraction (ABCs for transaction types) — corrected by explicitly constraining to "no patterns not required by the task"

---

<!-- Add new sessions below this line using the same format -->
