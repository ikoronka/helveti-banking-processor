# %% [markdown]
# # Banking Transaction Processor

# %%
import logging
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# %%
transactions = pd.read_csv("transactions.csv").to_dict("records")

# %%
from enum import Enum
from dataclasses import dataclass


class TransactionType(Enum):
    """Enum for the three supported transaction types."""

    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER = "transfer"


# frozen=True makes instances immutable — transactions are value objects, not state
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
