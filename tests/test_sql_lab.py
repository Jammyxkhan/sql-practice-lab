"""Tests for the SQL Practice Lab (synthetic data, standard library only).

Run from the project root:
    python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sql_lab.data import build_database
from sql_lab.queries import QUERIES
from sql_lab.runner import run_query


class DatasetTests(unittest.TestCase):
    def setUp(self):
        self.conn = build_database()

    def tearDown(self):
        self.conn.close()

    def count(self, table):
        return self.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    def test_expected_row_counts(self):
        self.assertEqual(self.count("customers"), 60)
        self.assertEqual(self.count("products"), 24)
        self.assertEqual(self.count("employees"), 8)
        self.assertEqual(self.count("orders"), 300)
        self.assertGreater(self.count("order_items"), 300)

    def test_foreign_keys_are_valid(self):
        violations = self.conn.execute("PRAGMA foreign_key_check").fetchall()
        self.assertEqual(violations, [])

    def test_dataset_is_deterministic(self):
        other = build_database()
        try:
            query = "SELECT COUNT(*), ROUND(SUM(quantity), 2) FROM order_items"
            self.assertEqual(
                self.conn.execute(query).fetchone(),
                other.execute(query).fetchone(),
            )
        finally:
            other.close()

    def test_some_customers_have_no_orders(self):
        rows = self.conn.execute(
            """
            SELECT COUNT(*) FROM customers c
            LEFT JOIN orders o ON o.customer_id = c.customer_id
            WHERE o.order_id IS NULL
            """
        ).fetchone()[0]
        self.assertEqual(rows, 5)


class QueryTests(unittest.TestCase):
    def setUp(self):
        self.conn = build_database()

    def tearDown(self):
        self.conn.close()

    def test_twenty_unique_numbered_queries(self):
        self.assertEqual(len(QUERIES), 20)
        self.assertEqual([q.number for q in QUERIES], list(range(1, 21)))
        self.assertEqual(len({q.title for q in QUERIES}), 20)

    def test_every_query_has_explanation_and_runs(self):
        for query in QUERIES:
            with self.subTest(query=query.number):
                self.assertTrue(query.question.strip())
                self.assertTrue(query.explanation.strip())
                columns, rows = run_query(self.conn, query)
                self.assertTrue(columns)
                self.assertGreater(len(rows), 0)

    def test_status_percentages_sum_to_100(self):
        query = next(q for q in QUERIES if q.number == 11)
        _, rows = run_query(self.conn, query)
        self.assertAlmostEqual(sum(row[2] for row in rows), 100.0, delta=0.2)

    def test_city_revenue_shares_sum_to_100(self):
        query = next(q for q in QUERIES if q.number == 12)
        _, rows = run_query(self.conn, query)
        self.assertAlmostEqual(sum(row[2] for row in rows), 100.0, delta=0.5)

    def test_discount_math_is_consistent(self):
        query = next(q for q in QUERIES if q.number == 20)
        _, rows = run_query(self.conn, query)
        gross, net, discount = rows[0]
        self.assertAlmostEqual(gross, net + discount, delta=0.02)
        self.assertGreater(discount, 0)

    def test_running_total_ends_at_total_revenue(self):
        monthly = run_query(self.conn, next(q for q in QUERIES if q.number == 7))[1]
        running = run_query(self.conn, next(q for q in QUERIES if q.number == 14))[1]
        self.assertEqual(len(monthly), 12)
        self.assertAlmostEqual(
            running[-1][2], sum(row[2] for row in monthly), delta=0.05
        )


if __name__ == "__main__":
    unittest.main()
