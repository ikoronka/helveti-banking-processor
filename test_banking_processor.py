import pytest
from banking_processor import FeeCalculator, Transaction, TransactionType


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
