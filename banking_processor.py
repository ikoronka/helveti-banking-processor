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
