import unittest
from smart_energy_monitor import calculate_energy_financials

class TestEnergyFinancials(unittest.TestCase):
    def test_empty_devices_list(self):
        result = calculate_energy_financials([])
        self.assertEqual(result, (0.0, 0.0, 0.0))

    def test_financials_with_discount(self):
        devices = [
            {"id": "M01", "location": "A", "old_index": 0, "new_index": 60000, "status": "Normal"}
        ]
        result = calculate_energy_financials(devices)
        total_kwh, discount, total_cost = result
        self.assertEqual(total_kwh, 60000.0)
        self.assertEqual(discount, 3.0)
        expected_cost = 60000 * 3000 * 0.97
        self.assertAlmostEqual(total_cost, expected_cost, places=2)

    def test_financials_no_discount(self):
        devices = [
            {"id": "M01", "location": "A", "old_index": 0, "new_index": 40000, "status": "Normal"}
        ]
        result = calculate_energy_financials(devices)
        total_kwh, discount, total_cost = result
        self.assertEqual(total_kwh, 40000.0)
        self.assertEqual(discount, 0.0)
        expected_cost = 40000 * 3000
        self.assertAlmostEqual(total_cost, expected_cost, places=2)

if __name__ == '__main__':
    unittest.main()