# 🍽️ Arewa Restaurant Management Studio

**A local-first Python desktop application for restaurant ordering, inventory management and transparent sales analytics, inspired by Northern Nigerian cuisine.**

## Why I built it

Small restaurants often manage menus, customer orders and stock manually. I built Arewa Restaurant Management Studio as a practical Python software engineering portfolio project to explore object-oriented design and reliable business workflows.

## Features

- **Desktop GUI:** Tkinter tabs for menu management, ordering and sales insights.
- **Menu and inventory:** register dishes, edit prices, restock meals and calculate stock value.
- **Ordering:** walk-in and takeaway orders, multi-item basket, inventory checks and itemised receipts.
- **Sales:** transaction history, total revenue, average order value and top-selling dishes.
- **Explainable insights:** simple low-stock alerts and descriptive sales statistics.
- **Persistence:** local JSON data storage.
- **Tests:** standard-library `unittest` regression tests.

> **AI transparency:** This project does **not** implement machine learning or an LLM. Its insights are rule-based. Demand forecasting is a possible future extension that would require suitable data and proper evaluation.

## Quick start

Requirements: **Python 3.9+**, with Tkinter available. No third-party Python packages or API keys required.

```bash
python app.py
```

Run tests:

```bash
python -m unittest -v test_core.py
```

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Tkinter desktop GUI |
| `restaurant_core.py` | OOP models, business rules and JSON persistence |
| `test_core.py` | Automated regression tests |
| `.gitignore` | Excludes private local customer data and generated files |
| `LICENSE` | MIT licence |

## Design decisions

- The `Meal`, `OrderItem`, `Order` and `Restaurant` classes separate the business model from the user interface.
- Python `Decimal` is used for currency arithmetic.
- Orders are validated against stock before inventory is deducted.
- Receipts retain prices at the time of sale, even if prices change later.
- Data is stored locally and is not sent to external services.

## Privacy

The application creates `restaurant_data.json` alongside the source code. This file may contain customer names and orders, so it is excluded from Git with `.gitignore`. **Never publish real customer data.** Use fictional records for demonstrations and screenshots.

## Roadmap

- [x] OOP business logic
- [x] Desktop interface
- [x] Local persistence and tests
- [x] Explainable descriptive analytics
- [ ] Screenshot gallery and UI accessibility review
- [ ] SQLite persistence and CSV export
- [ ] Evaluated demand forecasting using an appropriate dataset
- [ ] Optional privacy-conscious LLM assistant

## Status

Portfolio release. Business-logic tests are included; desktop UI behavior should also be checked on the target operating system.

## License

MIT. See [LICENSE](LICENSE).
