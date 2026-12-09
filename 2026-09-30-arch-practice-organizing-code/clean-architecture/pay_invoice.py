from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol


# ---- Domain ----
class PaymentRejected(Exception):
    pass


@dataclass
class Invoice:
    id: str
    total: Decimal
    paid: Decimal = Decimal(0)

    @property
    def settled(self) -> bool:
        return self.paid == self.total

    def pay(self, amount: Decimal) -> None:
        if amount <= 0:
            raise PaymentRejected("amount must be positive")
        if self.paid + amount > self.total:
            raise PaymentRejected(f"overpayment: {self.total - self.paid} outstanding")
        self.paid += amount


# ---- Application: use case + ports ----
class InvoiceRepository(Protocol):
    def find(self, invoice_id: str) -> Invoice | None: ...
    def save(self, invoice: Invoice) -> None: ...


class ReceiptSender(Protocol):
    def send(self, invoice: Invoice) -> None: ...


class PayInvoice:
    def __init__(self, invoices: InvoiceRepository, receipts: ReceiptSender):
        self._invoices, self._receipts = invoices, receipts

    def handle(self, invoice_id: str, amount: Decimal) -> str:
        invoice = self._invoices.find(invoice_id)
        if invoice is None:
            return f"{invoice_id}: not found"
        try:
            invoice.pay(amount)
        except PaymentRejected as e:
            return f"{invoice_id}: rejected, {e}"
        self._invoices.save(invoice)
        if invoice.settled:
            self._receipts.send(invoice)
        return f"{invoice_id}: paid {amount}, {invoice.total - invoice.paid} left"


# ---- Infrastructure: adapters ----
class InMemoryInvoices:
    def __init__(self):
        self._rows: dict[str, Invoice] = {}

    def find(self, invoice_id):
        return self._rows.get(invoice_id)

    def save(self, invoice):
        self._rows[invoice.id] = invoice


class RecordingReceipts:  # a test double: no SMTP server needed
    def __init__(self):
        self.sent: list[str] = []

    def send(self, invoice):
        self.sent.append(invoice.id)


# ---- A test, which is the real payoff ----
repo, receipts = InMemoryInvoices(), RecordingReceipts()
repo.save(Invoice("INV-1", Decimal("120")))
use_case = PayInvoice(repo, receipts)

print(use_case.handle("INV-1", Decimal("100")))
print(use_case.handle("INV-1", Decimal("50")))
print(use_case.handle("INV-1", Decimal("20")))
assert receipts.sent == ["INV-1"], receipts.sent
print("receipts sent:", receipts.sent)
