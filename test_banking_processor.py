import pandas as pd
import pytest
from banking_processor import FeeCalculator, Transaction, TransactionProcessor, TransactionReport, TransactionType


class TestFeeCalculator:
    def setup_method(self):
        self.calc = FeeCalculator()

    def test_withdrawal_small_fee(self):
        assert self.calc.calculate(TransactionType.WITHDRAWAL, 300) == 2.0

    def test_withdrawal_large_fee(self):
        assert self.calc.calculate(TransactionType.WITHDRAWAL, 1200) == 5.0

    def test_withdrawal_boundary(self):
        assert self.calc.calculate(TransactionType.WITHDRAWAL, 1000) == 2.0
        assert self.calc.calculate(TransactionType.WITHDRAWAL, 1001) == 5.0

    def test_transfer_small_fee(self):
        assert self.calc.calculate(TransactionType.TRANSFER, 2200) == 10.0

    def test_transfer_large_fee(self):
        assert self.calc.calculate(TransactionType.TRANSFER, 12000) == 25.0

    def test_transfer_boundary(self):
        assert self.calc.calculate(TransactionType.TRANSFER, 5000) == 10.0
        assert self.calc.calculate(TransactionType.TRANSFER, 5001) == 25.0

    def test_deposit_no_fee(self):
        assert self.calc.calculate(TransactionType.DEPOSIT, 1200) == 0.0


class TestTransaction:
    def test_frozen(self):
        t = Transaction(id=1, type=TransactionType.DEPOSIT, amount=100.0, account="A100")
        with pytest.raises(Exception):
            t.amount = 999.0


class TestTransactionProcessor:
    def setup_method(self):
        self.proc = TransactionProcessor(
            {"A100": 1000.0, "A200": 2500.0},
            FeeCalculator(),
        )

    def test_deposit_increases_balance(self):
        self.proc.process(Transaction(id=1, type=TransactionType.DEPOSIT, amount=500.0, account="A100"))
        assert self.proc.balances["A100"] == 1500.0

    def test_deposit_no_fee(self):
        self.proc.process(Transaction(id=1, type=TransactionType.DEPOSIT, amount=500.0, account="A100"))
        assert self.proc.fees_collected == 0.0

    def test_withdrawal_success(self):
        self.proc.process(Transaction(id=1, type=TransactionType.WITHDRAWAL, amount=300.0, account="A100"))
        assert self.proc.balances["A100"] == 698.0  # 1000 - 300 - 2
        assert self.proc.fees_collected == 2.0

    def test_withdrawal_insufficient_funds(self):
        self.proc.process(Transaction(id=1, type=TransactionType.WITHDRAWAL, amount=9999.0, account="A100"))
        assert self.proc.balances["A100"] == 1000.0
        assert 1 in self.proc.flagged
        assert self.proc.fees_collected == 0.0

    def test_transfer_success(self):
        self.proc.process(Transaction(id=1, type=TransactionType.TRANSFER, amount=2200.0, account="A200"))
        assert self.proc.balances["A200"] == 290.0  # 2500 - 2200 - 10
        assert self.proc.fees_collected == 10.0

    def test_transfer_insufficient_funds(self):
        self.proc.process(Transaction(id=1, type=TransactionType.TRANSFER, amount=2200.0, account="A100"))
        assert self.proc.balances["A100"] == 1000.0
        assert 1 in self.proc.flagged
        assert self.proc.fees_collected == 0.0

    def test_suspicious_transaction_flagged(self):
        self.proc.process(Transaction(id=5, type=TransactionType.DEPOSIT, amount=15000.0, account="A100"))
        assert 5 in self.proc.flagged

    def test_rejected_transfer_flagged_twice(self):
        # transfer rejected (insufficient funds) AND suspicious (>10000) — id appears twice
        self.proc.process(Transaction(id=6, type=TransactionType.TRANSFER, amount=12000.0, account="A100"))
        assert self.proc.flagged.count(6) == 2

    def test_unknown_type_flagged(self):
        t = Transaction(id=9, type=TransactionType.DEPOSIT, amount=100.0, account="A100")
        object.__setattr__(t, "type", "invalid")
        self.proc.process(t)
        assert 9 in self.proc.flagged

    def test_new_account_initialised(self):
        self.proc.process(Transaction(id=1, type=TransactionType.DEPOSIT, amount=100.0, account="A999"))
        assert self.proc.balances["A999"] == 100.0

    def test_process_all(self):
        txns = [
            Transaction(id=1, type=TransactionType.DEPOSIT, amount=1200.0, account="A100"),
            Transaction(id=2, type=TransactionType.WITHDRAWAL, amount=300.0, account="A100"),
        ]
        self.proc.process_all(txns)
        assert self.proc.balances["A100"] == 1898.0  # 1000 + 1200 - 300 - 2


class TestIntegration:
    def test_full_run_matches_original(self):
        processor = TransactionProcessor(
            {"A100": 1000, "A200": 2500, "A300": 400},
            FeeCalculator(),
        )
        raw = pd.read_csv("transactions.csv").to_dict("records")
        processor.process_all([
            Transaction(id=r["id"], type=TransactionType(r["type"]), amount=r["amount"], account=r["account"])
            for r in raw
        ])
        assert processor.balances == {"A100": 1898.0, "A200": 5290.0, "A300": 348.0}
        assert processor.fees_collected == 14.0
        assert processor.flagged == [6, 6]
