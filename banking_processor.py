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
