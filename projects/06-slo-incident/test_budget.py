import unittest
from budget import calculate

class BudgetTests(unittest.TestCase):
    def test_budget_exhaustion(self):
        r = calculate(1_000_000, 1500, '0.999')
        self.assertEqual(r['allowed_bad_events'], 1000)
        self.assertEqual(r['remaining_bad_events'], -500)
        self.assertEqual(r['budget_consumed_percent'], 150)
        self.assertEqual(r['burn_rate'], 1.5)

    def test_zero_errors(self):
        self.assertEqual(calculate(10_000, 0, '0.99')['observed_sli'], 1)

    def test_invalid_measurement(self):
        for args in [(0, 0, '.999'), (10, 11, '.99'), (10, -1, '.99'), (10, 0, '1')]:
            with self.assertRaises(ValueError):
                calculate(*args)

if __name__ == '__main__':
    unittest.main()
