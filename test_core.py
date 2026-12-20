"""Regression tests for the Arewa Restaurant business logic."""
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from restaurant_core import Restaurant


class RestaurantTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.r = Restaurant(Path(self.temp.name) / 'data.json')

    def tearDown(self):
        self.temp.cleanup()

    def test_stock_and_price(self):
        meal = self.r.add_meal('Tuwo Shinkafa', 'Main', Decimal('1500'), 10)
        self.assertEqual(self.r.stock_value(), Decimal('15000'))
        self.r.update_price(meal.id, Decimal('1800'))
        self.assertEqual(self.r.stock_value(), Decimal('18000'))

    def test_order_and_persistence(self):
        meal = self.r.add_meal('Masa', 'Snack', Decimal('500'), 8)
        order = self.r.create_order('Amina', 'Takeaway', [(meal.id, 2)])
        self.assertEqual(order.total(), Decimal('1000'))
        loaded = Restaurant(self.r.path)
        self.assertEqual(loaded.total_sales(), Decimal('1000'))
        self.assertEqual(loaded.meals[0].quantity, 6)

    def test_reject_insufficient_stock(self):
        meal = self.r.add_meal('Fura', 'Drink', Decimal('400'), 2)
        with self.assertRaises(ValueError):
            self.r.create_order('Ali', 'Walk-in', [(meal.id, 2), (meal.id, 1)])
        self.assertEqual(meal.quantity, 2)
        self.assertEqual(len(self.r.orders), 0)

    def test_popular_meals(self):
        meal = self.r.add_meal('Suya', 'Grill', Decimal('2000'), 10)
        self.r.create_order('Bello', 'Walk-in', [(meal.id, 3)])
        self.assertEqual(self.r.popular_meals(), [('Suya', 3)])


if __name__ == '__main__':
    unittest.main()
