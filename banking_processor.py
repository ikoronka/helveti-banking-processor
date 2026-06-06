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
