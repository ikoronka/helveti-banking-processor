# CLAUDE.md — helveti-banking-processor

For project documentation, architecture, workflow, and notebook structure, see AGENTS.md.

---

## User Profile
- Software development background — communicate as peer, not tutor
- Has taken an ML class — no need to explain pandas or basic Python
- Prefers clean, minimal, production-quality code

---

## Commit Protocol
One logical unit per commit. Use gitmoji format, simple subject only, no body.

When to commit:
- After each class is written and verified
- After the validation cell passes
- After each notebook section is written
- Never batch multiple classes or sections into one commit

---

## Behavioral Rules
- Propose before acting — one step at a time
- Wait for explicit confirmation before writing files, running commands, or committing
- Never batch multiple steps without checking

---

## AI Log Rule
After every session, append an entry to `ai_log.md` (gitignored, local only).
