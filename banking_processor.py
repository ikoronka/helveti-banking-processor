# %% [markdown]
# # Banking Transaction Processor

# %%
import logging
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# %%
transactions = pd.read_csv("transactions.csv").to_dict("records")
