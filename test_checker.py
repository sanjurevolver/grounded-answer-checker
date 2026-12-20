import unittest

from checker import check_answer


REFERENCE = (
    "Customers may return unopened items within 30 days of delivery. "
    "Refunds are issued to the original payment method within five business days. "
    "Shipping fees are not refundable."
)


class CheckerExamples(unittest.TestCase):
    def test_supported_claim(self):
        result = check_answer(REFERENCE, "Unopened items may be returned within 30 days of delivery.")[0]
        self.assertEqual(result.label, "SUPPORTED")

    def test_unsupported_claim(self):
        result = check_answer(REFERENCE, "Customers receive a free gift with every purchase.")[0]
        self.assertEqual(result.label, "NOT_SUPPORTED")

    def test_partially_supported_claim(self):
        result = check_answer(REFERENCE, "Customers can return unopened items within 30 days for a full refund.")[0]
        self.assertEqual(result.label, "PARTIALLY_SUPPORTED")

    def test_each_sentence_gets_its_own_verdict(self):
        results = check_answer(REFERENCE, "Shipping fees are not refundable. Refunds arrive instantly.")
        self.assertEqual([item.label for item in results], ["SUPPORTED", "NOT_SUPPORTED"])

    def test_opposite_of_explicit_policy_negation_is_contradicted(self):
        result = check_answer(REFERENCE, "Shipping fees are refundable.")[0]
        self.assertEqual(result.label, "CONTRADICTED")


if __name__ == "__main__":
    unittest.main()
