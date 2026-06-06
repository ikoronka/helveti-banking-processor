# CLAUDE.md — helveti-banking-processor

## Project
University individual assignment — **Focus A: Structured Python**.
Refactor a procedural banking transaction processor into a clean OOP solution.

**Submit:** `banking_processor.ipynb` + `transactions.csv`

---

## User Profile
- Software development background — communicate as peer, not tutor
- Has taken an ML class — no need to explain pandas or basic Python
- Prefers clean, minimal, production-quality code
- Develops in `.py`, generates notebook only at submission

---

## One-Time Setup

Install jupytext (converts `.py` → `.ipynb`):
```bash
pip install jupytext
```

Convert to notebook for submission:
```bash
jupytext --to notebook banking_processor.py
```

Sync after edits to either file:
```bash
jupytext --sync banking_processor.py
```

The `.ipynb` is **generated output** — git-ignored. Only `.py` files are tracked.

---

## Architecture

Five classes, one responsibility each:

| Class | Role |
|---|---|
| `TransactionType` | Enum: `DEPOSIT`, `WITHDRAWAL`, `TRANSFER` |
| `Transaction` | Dataclass — data container, zero logic |
| `FeeCalculator` | Fee rules only — returns fee given type + amount |
| `TransactionProcessor` | Applies transactions, updates balances, tracks fees + flagged |
| `TransactionReport` | Formats and outputs the end-of-run summary |

- Use Python's `logging` module — no bare `print()` in business logic
- Type hints on all function signatures
- One-line docstrings on all classes and public methods
- No abstract base classes, no factories, no patterns not required by the task

---

## Commit Protocol (granular, always)

One logical unit per commit. Use conventional commit format:

```
feat: add Transaction dataclass and TransactionType enum
feat: implement FeeCalculator with withdrawal and transfer rules
feat: implement TransactionProcessor with balance updates and flagging
feat: add AuditLogger structured logging setup
feat: add TransactionReport summary output
test: add validation cell asserting parity with original script
docs: add notebook markdown sections 1–3
docs: complete results, reflection, and AI usage sections
```

**When to commit:**
- After each class is written and manually verified
- After the validation cell passes (original output == refactored output)
- After each notebook section is written
- Never batch multiple classes or sections into one commit

---

## Notebook Sections (mandatory structure)

| # | Section | Content |
|---|---|---|
| 1 | Problem Framing | What the original script does wrong, what the refactor achieves |
| 2 | Data Understanding | Load CSV, show transactions, describe starting balances |
| 3 | Method / Approach | Justify the 5-class design, explain each responsibility |
| 4 | Implementation | The actual classes — clean, commented, typed |
| 5 | Results, Validation & Robustness | Run original + refactored, assert identical outputs |
| 6 | Interpretation & Critical Reflection | Tradeoffs, limitations, what changes at scale |
| 7 | AI Usage Documentation | Synthesised from `ai_log.md` — see subsections below |

**Section 7 subsections (mandatory):**
Role of AI · Prompting Strategy (≥2 example prompts) · Orchestration & Timing · Validation of AI Outputs · Limitations of AI · Reflection

---

## CSV Dataset

`transactions.csv` holds the 6 transactions — this is the submission dataset.
Starting balances stay hardcoded in the notebook (they are initial state, not transaction data).

Notebook loads data with:
```python
import pandas as pd
transactions = pd.read_csv("transactions.csv").to_dict("records")
```

---

## AI Log Rule

After every session where AI generated or significantly modified code, append an entry to `ai_log.md`:
- Date and what was worked on
- Prompts used (verbatim or close paraphrase)
- What was accepted vs. changed and why
- Any place where AI output was wrong, incomplete, or needed correction

This is the raw material for Section 7. Do not reconstruct it from memory at the end.
