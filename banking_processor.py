# %% [markdown]
# # Banking Transaction Processor
# **Focus A: Structured Python** | Individual Assignment
#
# [github.com/ikoronka/helveti-banking-processor](https://github.com/ikoronka/helveti-banking-processor)

# %%
import logging
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# %% [markdown]
# ## 1. Problem Framing
#
# The original script processes six banking transactions in a single flat loop.
# It works, but everything is bundled together: fee calculation, balance updates,
# flagging, and output all happen in one place. Variable names like `a`, `amt`,
# and `tp` are cryptic. There are no type hints, no docstrings, and no way to
# test individual parts in isolation. If you wanted to add a new transaction type
# or change the fee structure, you would have to edit the main loop directly.
#
# The goal of this refactor is to split those concerns into five separate classes,
# each with one job. The refactored code produces identical results to the original
# while being easier to read, test, and extend.

# %% [markdown]
# ## 2. Data Understanding
#
# The dataset contains six transactions across three accounts.
# Starting balances are hardcoded because they represent initial account state,
# not transaction events, so they do not belong in the CSV.
#
# **Starting balances:** A100: 1000 | A200: 2500 | A300: 400
#
# One transaction worth noting: id 6 is a transfer of 12000 from A100.
# It is rejected because A100 does not have enough funds, and it also exceeds
# the 10000 suspicious threshold. This means it gets added to the flagged list
# twice, which the refactored code reproduces exactly.

# %%
transactions_df = pd.read_csv("transactions.csv")
transactions = transactions_df.to_dict("records")
transactions_df

# %% [markdown]
# ## 3. Method / Approach
#
# The design uses five classes, each with one responsibility:
#
# | Class | Role |
# |---|---|
# | `TransactionType` | Enum defining the three valid transaction types |
# | `Transaction` | Dataclass holding the data for one transaction, no logic |
# | `FeeCalculator` | Calculates fees given a transaction type and amount |
# | `TransactionProcessor` | Applies transactions, updates balances, tracks fees and flags |
# | `TransactionReport` | Logs the final summary |
#
# This follows the single responsibility principle. Each class can be read, tested,
# and changed without touching the others. For example, if the fee rules change,
# only `FeeCalculator` needs to be updated. If a new transaction type is added,
# `TransactionType` gets a new member, `FeeCalculator` gets a new rule, and
# `TransactionProcessor._dispatch` gets a new branch.
#
# Structured logging replaces bare print statements throughout. Every decision point
# (deposit processed, transfer rejected, suspicious transaction) produces a
# level-tagged log message. This makes the processing trace easy to follow and audit.
#
# No abstract base classes or factories were used. The task does not require
# polymorphism and adding those patterns would be over-engineering for this scope.

# %% [markdown]
# ## 4. Implementation

# %%
from enum import Enum
from dataclasses import dataclass


class TransactionType(Enum):
    """Enum for the three supported transaction types."""

    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER = "transfer"


# frozen=True: transactions are value objects, modifying them after creation is not valid
@dataclass(frozen=True)
class Transaction:
    """Immutable data container for a single transaction."""

    id: int
    type: TransactionType
    amount: float
    account: str


# %%
class FeeCalculator:
    """Calculates transaction fees based on type and amount."""

    def calculate(self, transaction_type: TransactionType, amount: float) -> float:
        """Returns the fee for a given transaction type and amount."""
        if transaction_type == TransactionType.WITHDRAWAL:
            return 5.0 if amount > 1000 else 2.0
        if transaction_type == TransactionType.TRANSFER:
            return 25.0 if amount > 5000 else 10.0
        return 0.0


# %%
class TransactionProcessor:
    """Applies transactions to account balances, tracking fees and flagged IDs."""

    def __init__(self, balances: dict[str, float], fee_calculator: FeeCalculator) -> None:
        """Initialises processor with starting balances and a fee calculator."""
        self.balances = dict(balances)
        self._fee_calc = fee_calculator
        self.fees_collected: float = 0.0
        self.flagged: list[int] = []

    def process(self, transaction: Transaction) -> None:
        """Applies a single transaction, updating balance, fees, and flagged list."""
        self.balances.setdefault(transaction.account, 0.0)
        self._dispatch(transaction)
        if transaction.amount > 10000:
            logger.warning("Suspicious transaction: %d", transaction.id)
            self.flagged.append(transaction.id)

    def process_all(self, transactions: list[Transaction]) -> None:
        """Processes a list of transactions in order."""
        for t in transactions:
            self.process(t)

    def _dispatch(self, t: Transaction) -> None:
        """Routes a transaction to the appropriate handler by type."""
        if t.type == TransactionType.DEPOSIT:
            self.balances[t.account] += t.amount
            logger.info("Deposit done for %s", t.account)
        elif t.type == TransactionType.WITHDRAWAL:
            self._process_withdrawal(t)
        elif t.type == TransactionType.TRANSFER:
            self._process_transfer(t)
        else:
            logger.warning("Unknown transaction type for %s", t.account)
            self.flagged.append(t.id)

    def _process_withdrawal(self, t: Transaction) -> None:
        """Applies a withdrawal, flagging if funds are insufficient."""
        if t.amount > self.balances[t.account]:
            logger.warning("Insufficient funds for %s", t.account)
            self.flagged.append(t.id)
        else:
            fee = self._fee_calc.calculate(t.type, t.amount)
            self.balances[t.account] -= t.amount + fee
            self.fees_collected += fee
            logger.info("Withdrawal done for %s", t.account)

    def _process_transfer(self, t: Transaction) -> None:
        """Applies a transfer, flagging if funds are insufficient."""
        fee = self._fee_calc.calculate(t.type, t.amount)
        if self.balances[t.account] >= t.amount + fee:
            self.balances[t.account] -= t.amount + fee
            self.fees_collected += fee
            logger.info("Transfer done for %s", t.account)
        else:
            logger.warning("Transfer rejected for %s", t.account)
            self.flagged.append(t.id)


# %%
class TransactionReport:
    """Formats and outputs the end-of-run transaction summary."""

    def __init__(self, processor: TransactionProcessor) -> None:
        """Initialises report from a completed processor."""
        self._processor = processor

    def generate(self) -> None:
        """Logs final balances, total fees collected, and flagged transaction IDs."""
        logger.info("Balances:")
        for account, balance in self._processor.balances.items():
            logger.info("  %s: %s", account, balance)
        logger.info("Fees collected: %s", self._processor.fees_collected)
        logger.info("Flagged: %s", self._processor.flagged)

# %% [markdown]
# ## 5. Results, Validation & Robustness
#
# The cell below runs the refactored processor on all six transactions and generates
# the final report. The validation cell that follows runs the original script in an
# isolated namespace and asserts that final balances, fees collected, and flagged IDs
# are identical.
#
# One thing to note: the original script stores balances as integers (e.g. 1898)
# while the refactored processor uses floats (e.g. 1898.0). Python treats these as
# equal in comparisons, so the assertion passes. The float representation is more
# appropriate for financial data anyway.
#
# Edge cases covered by both the test suite and this validation:
# - Insufficient funds for withdrawal and transfer
# - Suspicious transaction flagging for amounts above 10000
# - Double flagging when a transaction is both rejected and over the threshold (id 6)
# - Automatic initialisation of unknown accounts to 0

# %%
processor = TransactionProcessor(
    {"A100": 1000, "A200": 2500, "A300": 400},
    FeeCalculator(),
)
processor.process_all([
    Transaction(id=r["id"], type=TransactionType(r["type"]), amount=r["amount"], account=r["account"])
    for r in transactions
])
TransactionReport(processor).generate()

# %%
ns = {}
exec(open("instruction_script.py").read(), ns)

assert processor.balances == ns["balances"], f"Balances mismatch: {processor.balances} != {ns['balances']}"
assert processor.fees_collected == ns["fees_collected"], f"Fees mismatch: {processor.fees_collected} != {ns['fees_collected']}"
assert processor.flagged == ns["flagged"], f"Flagged mismatch: {processor.flagged} != {ns['flagged']}"

print("Validation passed: refactored output matches original exactly.")

# %% [markdown]
# ## 6. Interpretation & Critical Reflection
#
# The refactored design makes the original logic explicit and testable.
# The double-flagging behavior of transaction 6 is preserved exactly.
# Whether this is intentional in the original or a side effect of the code structure
# is debatable, but reproducing the original behavior was the requirement.
#
# **Tradeoffs:**
#
# `FeeCalculator` as a class rather than a standalone function adds a small amount
# of overhead but makes it injectable. For this scale it makes no practical
# difference, but it is the right structure if fee rules ever need to vary by
# account type or context.
#
# Using an enum for `TransactionType` adds a conversion step when loading from CSV
# but removes the risk of silent string typos in the processing logic.
#
# **At scale:**
#
# The in-memory balance dict would need to be replaced with a database.
# The processor would need to handle concurrent transactions safely.
# The `FeeCalculator` could load rules from a config file rather than hardcoding them.
# The logging setup could be extended with file handlers or structured JSON output
# for log aggregation.
#
# **Limitations:**
#
# The implementation is faithful to the original, including its quirks.
# It does not validate that transaction amounts are positive, that account IDs
# follow a format, or that the CSV is well-formed. These would be important
# additions in a production system.

# %% [markdown]
# ## 7. AI Usage Documentation
#
# ### Role of AI
#
# Claude (via Claude Code CLI) was used as a pair coder and design sounding board
# throughout the project. It was not used as a black box. The workflow was:
# propose, review, then act, one step at a time. Every generated output was read
# and verified before being accepted.
#
# AI was used for: class design before any code was written, generating method
# implementations, identifying edge cases in the original script, and drafting
# this notebook's written sections.
#
# ### Prompting Strategy
#
# Prompts were kept short and constraint-driven. Each prompt targeted one concern
# and explicitly stated what to avoid.
#
# **Prompt 1 - architecture before code:**
# > "I need to refactor this procedural banking script into OOP. The requirements
# > say single responsibility, type hints, logging instead of print, and it must
# > be extensible. What classes would you introduce and why? Don't write code yet."
#
# This forced a design discussion before any implementation. The word "yet" prevented
# premature code generation and kept the output easy to evaluate without running anything.
#
# **Prompt 2 - constrained implementation:**
# > "Implement FeeCalculator as a class. It should only know about fee rules,
# > no balance logic, no logging. Use type hints and a one-line docstring."
#
# The explicit boundary ("no balance logic") meant the output could be checked
# against the agreed architecture. Tight scope prevented the AI from expanding
# the class beyond its single responsibility.
#
# **Prompt 3 - questioning the AI's suggestion:**
# > "Is frozen=True really necessary for our use case?"
#
# When the AI proposed making `Transaction` immutable, instead of accepting it,
# the suggestion was challenged directly. The AI confirmed it was not strictly
# necessary for this scope and added a comment explaining the intent rather than
# treating it as a hard requirement. This is an example of critically evaluating
# output rather than accepting it at face value.
#
# ### Orchestration & Timing
#
# | Stage | AI Usage |
# |---|---|
# | Pre-coding | Class design, responsibility mapping, workflow setup |
# | Implementation | Per-class code generation, reviewed before each commit |
# | Testing | Test case design, edge case identification |
# | Documentation | Notebook section drafts, reviewed and edited |
#
# AI was involved from the first session before any code was written.
# Agreeing on the design upfront avoided rework mid-implementation.
#
# ### Validation of AI Outputs
#
# Every generated class was checked line by line against the original script.
# A test suite of 20 tests covers `FeeCalculator`, `Transaction`,
# `TransactionProcessor`, and a full integration run. The validation cell above
# is the final machine-verified proof that the refactor did not change the behavior.
#
# ### Limitations of AI
#
# Two notable errors occurred:
#
# 1. **Cross-project hallucination:** During planning, the AI generated a code block
# for `transactions.csv` that contained a SQLAlchemy ORM column definition
# (`is_summer_sublet: Mapped[bool | None] = mapped_column(Boolean, nullable=True)`)
# from an unrelated project. This was caught during plan review before any code
# was written. It is an example of how AI can produce plausible-looking but
# completely wrong output when context from different projects bleeds together.
#
# 2. **Over-abstraction instinct:** The AI's first architecture draft suggested
# abstract base classes for the transaction types. This would have added complexity
# without any benefit for this scope. It was rejected and the constraint "no ABCs,
# no patterns not required by the task" was explicitly added to the project
# instructions.
#
# ### Reflection
#
# AI works best when given tight constraints and evaluated critically at each step.
# The biggest risk is accepting output that looks correct without checking whether
# it actually fits the agreed design. The approach here, one concern at a time with
# explicit boundaries, kept the AI output narrow enough to evaluate properly.
#
# The most valuable use was the pre-coding design session. Having the class
# structure agreed before writing any code meant the implementation phase was
# straightforward with no structural rework. This is a pattern worth repeating.
