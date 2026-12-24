"""Invoice domain object: owns the rules for one invoice."""

STATUSES = ("PAID", "OVERDUE", "UNPAID")


def _require_whole_number(value, field_name):
    """Accept only real int values (bool, float and str are rejected)."""
    if type(value) is not int:
        raise ValueError(f"{field_name} must be a whole number, got {value!r}")
    if value < 0:
        raise ValueError(f"{field_name} cannot be negative, got {value}")
    return value


def _require_text(value, field_name):
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} cannot be empty")
    return value.strip()


class Invoice:
    """One invoice in whole MKD.

    Invariants: total >= 0, 0 <= paid <= total, days_overdue >= 0.
    Amounts can only change through apply_payment().
    """

    currency = "MKD"

    def __init__(self, invoice_id, customer, total_amount, paid_amount, days_overdue):
        invoice_id = _require_text(invoice_id, "invoice_id")
        customer = _require_text(customer, "customer")
        total_amount = _require_whole_number(total_amount, "total_amount")
        paid_amount = _require_whole_number(paid_amount, "paid_amount")
        days_overdue = _require_whole_number(days_overdue, "days_overdue")
        if paid_amount > total_amount:
            raise ValueError(
                f"paid_amount ({paid_amount}) cannot exceed total_amount ({total_amount})")

        # Everything is validated before any attribute is stored.
        self._invoice_id = invoice_id
        self._customer = customer
        self._total_amount = total_amount
        self._paid_amount = paid_amount
        self._days_overdue = days_overdue

    @property
    def invoice_id(self):
        return self._invoice_id

    @property
    def customer(self):
        return self._customer

    @property
    def total_amount(self):
        return self._total_amount

    @property
    def paid_amount(self):
        return self._paid_amount

    @property
    def days_overdue(self):
        return self._days_overdue

    @property
    def balance(self):
        return self._total_amount - self._paid_amount

    @property
    def status(self):
        if self.balance == 0:
            return "PAID"
        if self._days_overdue > 0:
            return "OVERDUE"
        return "UNPAID"

    def apply_payment(self, amount):
        """Add a payment. A failed payment raises ValueError and changes nothing."""
        if type(amount) is not int or amount <= 0:
            raise ValueError(f"Payment must be a positive whole number, got {amount!r}")
        if amount > self.balance:
            raise ValueError(
                f"Payment {amount} exceeds balance {self.balance} of {self._invoice_id}")
        self._paid_amount += amount

    def __repr__(self):
        return (f"Invoice({self._invoice_id!r}, {self._customer!r}, total={self._total_amount}, "
                f"paid={self._paid_amount}, days_overdue={self._days_overdue})")
