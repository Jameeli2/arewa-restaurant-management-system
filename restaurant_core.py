"""Arewa Restaurant domain model and local JSON persistence."""
from dataclasses import dataclass, asdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path
import json

DATA_FILE = Path(__file__).with_name('restaurant_data.json')


def money(value):
    return f'₦{value:,.2f}'


@dataclass
class Meal:
    id: int
    name: str
    category: str
    price: Decimal
    quantity: int

    def stock_value(self):
        return self.price * self.quantity


@dataclass
class OrderItem:
    meal_id: int
    name: str
    quantity: int
    unit_price: Decimal

    def subtotal(self):
        return self.unit_price * self.quantity


@dataclass
class Order:
    id: int
    customer: str
    order_type: str
    timestamp: str
    items: list

    def total(self):
        return sum((item.subtotal() for item in self.items), Decimal('0'))


class Restaurant:
    def __init__(self, path=DATA_FILE):
        self.path = Path(path)
        self.meals = []
        self.orders = []
        if self.path.exists():
            self.load()

    def load(self):
        data = json.loads(self.path.read_text(encoding='utf-8'))
        self.meals = [Meal(int(m['id']), m['name'], m['category'], Decimal(m['price']), int(m['quantity'])) for m in data['meals']]
        self.orders = [Order(int(o['id']), o['customer'], o['order_type'], o['timestamp'], [OrderItem(int(i['meal_id']), i['name'], int(i['quantity']), Decimal(i['unit_price'])) for i in o['items']]) for o in data['orders']]

    def save(self):
        meals = [{**asdict(m), 'price': str(m.price)} for m in self.meals]
        orders = [{**{k: v for k, v in asdict(o).items() if k != 'items'}, 'items': [{**asdict(i), 'unit_price': str(i.unit_price)} for i in o.items]} for o in self.orders]
        temp = self.path.with_suffix('.tmp')
        temp.write_text(json.dumps({'meals': meals, 'orders': orders}, indent=2, ensure_ascii=False), encoding='utf-8')
        temp.replace(self.path)

    def find_meal(self, meal_id):
        return next((m for m in self.meals if m.id == meal_id), None)

    def add_meal(self, name, category, price, quantity):
        price = Decimal(str(price))
        quantity = int(quantity)
        if not name.strip() or not category.strip() or not price.is_finite() or price <= 0 or quantity < 0:
            raise ValueError('Enter a meal name, category, positive price and nonnegative quantity.')
        meal = Meal(max((m.id for m in self.meals), default=0) + 1, name.strip(), category.strip(), price, quantity)
        self.meals.append(meal)
        self.save()
        return meal

    def update_price(self, meal_id, price):
        meal = self.find_meal(meal_id)
        price = Decimal(str(price))
        if meal is None or not price.is_finite() or price <= 0:
            raise ValueError('Unknown meal or invalid price.')
        meal.price = price
        self.save()

    def restock(self, meal_id, quantity):
        meal = self.find_meal(meal_id)
        if meal is None or not isinstance(quantity, int) or quantity <= 0:
            raise ValueError('Unknown meal or invalid restock quantity.')
        meal.quantity += quantity
        self.save()

    def stock_value(self):
        return sum((m.stock_value() for m in self.meals), Decimal('0'))

    def create_order(self, customer, order_type, selections):
        if not customer.strip() or order_type not in ('Walk-in', 'Takeaway') or not selections:
            raise ValueError('Enter customer, order type and at least one meal.')
        requested = {}
        for meal_id, qty in selections:
            if not isinstance(qty, int) or qty <= 0:
                raise ValueError('Order quantities must be positive integers.')
            requested[meal_id] = requested.get(meal_id, 0) + qty
        for meal_id, qty in requested.items():
            meal = self.find_meal(meal_id)
            if meal is None or qty > meal.quantity:
                raise ValueError(f'Insufficient stock or unknown meal ID {meal_id}.')
        items = [OrderItem(meal_id, self.find_meal(meal_id).name, qty, self.find_meal(meal_id).price) for meal_id, qty in requested.items()]
        order = Order(max((o.id for o in self.orders), default=0) + 1, customer.strip(), order_type, datetime.now().astimezone().isoformat(timespec='seconds'), items)
        for meal_id, qty in requested.items():
            self.find_meal(meal_id).quantity -= qty
        self.orders.append(order)
        self.save()
        return order

    def total_sales(self):
        return sum((o.total() for o in self.orders), Decimal('0'))

    def popular_meals(self):
        totals = {}
        for order in self.orders:
            for item in order.items:
                totals[item.name] = totals.get(item.name, 0) + item.quantity
        return sorted(totals.items(), key=lambda row: (-row[1], row[0]))
