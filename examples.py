"""The three hand-written examples used in the take-home brief."""

from checker import check_answer

REFERENCE = (
    "Customers may return unopened items within 30 days of delivery. "
    "Refunds are issued to the original payment method within five business days. "
    "Shipping fees are not refundable."
)

EXAMPLES = {
    "supported": "Unopened items may be returned within 30 days of delivery.",
    "not supported": "Customers receive a free gift with every purchase.",
    "in between": "Customers can return unopened items within 30 days for a full refund.",
}

if __name__ == "__main__":
    for name, answer in EXAMPLES.items():
        print(f"Example: {name}")
        for verdict in check_answer(REFERENCE, answer):
            print(f"  {verdict.label}: {verdict.claim} ({verdict.coverage:.0%})")
