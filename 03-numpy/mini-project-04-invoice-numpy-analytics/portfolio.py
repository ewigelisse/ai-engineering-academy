"""InvoicePortfolio: a collection of Invoice objects (composition, not inheritance)."""

from models import STATUSES


class InvoicePortfolio:
    def __init__(self):
        self._invoices = {}  # invoice_id -> Invoice, keeps insertion order

    def add_invoice(self, invoice):
        if invoice.invoice_id in self._invoices:
            raise ValueError(f"Duplicate invoice_id {invoice.invoice_id}")
        self._invoices[invoice.invoice_id] = invoice

    def get_invoice(self, invoice_id):
        try:
            return self._invoices[invoice_id]
        except KeyError:
            raise KeyError(f"Unknown invoice_id {invoice_id}") from None

    def apply_payment(self, invoice_id, amount):
        """Look up an invoice and pay through its own validated method."""
        self.get_invoice(invoice_id).apply_payment(amount)

    def invoices(self):
        """Return a new list, so callers cannot change the internal dictionary."""
        return list(self._invoices.values())

    def count(self):
        return len(self._invoices)

    def __len__(self):
        return self.count()

    @property
    def total_invoiced(self):
        return sum(inv.total_amount for inv in self._invoices.values())

    @property
    def total_paid(self):
        return sum(inv.paid_amount for inv in self._invoices.values())

    @property
    def total_outstanding(self):
        return sum(inv.balance for inv in self._invoices.values())

    @property
    def overdue_outstanding(self):
        return sum(inv.balance for inv in self._invoices.values() if inv.status == "OVERDUE")

    @property
    def status_counts(self):
        counts = {status: 0 for status in STATUSES}
        for invoice in self._invoices.values():
            counts[invoice.status] += 1
        return counts

    def summary(self):
        """Report dictionary built from the current state (same keys as v0.3)."""
        return {
            "invoice_count": self.count(),
            "total_invoiced_mkd": self.total_invoiced,
            "total_paid_mkd": self.total_paid,
            "total_outstanding_mkd": self.total_outstanding,
            "overdue_outstanding_mkd": self.overdue_outstanding,
            "status_counts": self.status_counts,
        }
