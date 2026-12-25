# SQL Practice Lab

20 business-style SQL queries — from basic filtering to window functions —
running on a small synthetic e-commerce database in SQLite. Each query comes
with the business question it answers and a plain-English explanation of why
it works.

> **Data honesty note:** every row in this project is **synthetic/demo data**
> generated in code with a fixed random seed (`sql_lab/data.py`). No real
> customers, orders, or revenue are involved, and the numbers are not meant
> to represent any real business.

## What this demonstrates

- Filtering, sorting, `GROUP BY` / `HAVING`, and aggregate functions
- Joins: inner, `LEFT JOIN` (find customers with no orders), and self-join
  (employees and their managers)
- Subqueries and correlated subqueries
- CTEs (`WITH ...`) for readable multi-step logic
- Window functions: `RANK()`, running totals with `SUM() OVER (...)`,
  `LAG()` for month-over-month change, and share-of-total calculations
- `CASE WHEN` for customer value bands
- Date grouping with `strftime`
- Writing tests that verify query results, not just that queries run

## Dataset (synthetic)

| Table         | Rows | Contents                                              |
|---------------|------|-------------------------------------------------------|
| `customers`   | 60   | Name, city, segment (Retail/SMB/Enterprise), signup   |
| `products`    | 24   | Name, category, unit price                            |
| `employees`   | 8    | Sales reps, analysts, and their managers              |
| `orders`      | 300  | Customer, sales rep, date (2025), status              |
| `order_items` | 750  | Product, quantity, discount % per order line          |

Five customers deliberately have no orders, so the `LEFT JOIN` practice
query has something to find. Revenue throughout means completed orders only:
`quantity * unit_price * (1 - discount_pct / 100)`.

```
customers ──< orders ──< order_items >── products
employees ──< orders        (orders.employee_id = sales rep)
employees ──< employees     (manager_id self-reference)
```

## Setup

No third-party packages are needed — only Python 3.10+ standard library
(`sqlite3`, `argparse`, `unittest`).

```bash
git clone https://github.com/Jammyxkhan/sql-practice-lab.git
cd sql-practice-lab
```

## Usage

```bash
# List all 20 queries
python -m sql_lab.runner --list

# Run one query (question + explanation + results)
python -m sql_lab.runner --query 3

# Run everything, showing 5 rows per query
python -m sql_lab.runner --all --limit 5

# Optional: build a practice.db file to explore in any SQLite tool
python -m sql_lab.data
```

Example output (`--query 3`, synthetic data):

```
=== Query 3: Revenue by category ===
Question: Total completed-order revenue per product category.
category    | revenue
------------+-----------
Furniture   | 2951170.65
Electronics | 2526155.05
Accessories | 334220.05
Lifestyle   | 286497.55
Stationery  | 190089.45
```

## The 20 queries

| #  | Topic                                  | Business question                              |
|----|----------------------------------------|------------------------------------------------|
| 1  | Filter and sort                        | Customers from Lucknow, newest first           |
| 2  | Count by group                         | Customers per segment                          |
| 3  | Revenue by category                    | Completed revenue per product category         |
| 4  | `HAVING`                               | Customers with more than 8 completed orders    |
| 5  | `LEFT JOIN`                            | Customers who never ordered                    |
| 6  | Top N                                  | Top 10 customers by spend                      |
| 7  | Date grouping                          | Monthly revenue trend                          |
| 8  | Subquery                               | Average order value                            |
| 9  | `CASE` + CTE                           | High / Medium / Low customer value bands       |
| 10 | Aggregation                            | Best-selling products by units                 |
| 11 | Percentages                            | Completed / cancelled / returned mix           |
| 12 | Window share-of-total                  | Revenue share by city                          |
| 13 | `RANK()`                               | Product rank within its category               |
| 14 | Running total                          | Cumulative monthly revenue                     |
| 15 | `LAG()`                                | Month-over-month revenue change                |
| 16 | `MAX` per group                        | Each customer's latest order                   |
| 17 | Correlated subquery                    | Products priced above category average         |
| 18 | Self-join                              | Employees and their managers                   |
| 19 | Join + aggregate                       | Sales rep performance                          |
| 20 | Derived metrics                        | How much revenue discounts gave away           |

Full SQL and explanations live in [`sql_lab/queries.py`](sql_lab/queries.py).

## Tests

```bash
python -m unittest discover -s tests -v
```

10 tests cover: expected row counts, foreign-key validity, deterministic
data generation, all 20 queries executing with non-empty results, status and
city percentages summing to 100, discount math (`gross = net + discount`),
and the running total ending at total revenue.

## Project structure

```
sql-practice-lab/
├── sql_lab/
│   ├── __init__.py
│   ├── data.py       # schema + deterministic synthetic data generator
│   ├── queries.py    # the 20 queries with questions and explanations
│   └── runner.py     # CLI: --list / --query N / --all
├── tests/
│   └── test_sql_lab.py
├── README.md
└── requirements.txt  # empty: standard library only
```

## About

Built as part of my learning journey as a fresher data analyst — practising
the SQL patterns that come up in real reporting work: revenue by category,
top customers, monthly trends, and window functions. Feedback and
suggestions are welcome.

— Jameel Ur Rahman Khan · [GitHub](https://github.com/Jammyxkhan) ·
[LinkedIn](https://www.linkedin.com/in/jameel-ur-rahman-khan-76a873312)
