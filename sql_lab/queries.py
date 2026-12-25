"""20 business-style SQL practice queries with plain-English explanations.

Revenue definition used throughout (completed orders only):
    quantity * unit_price * (1 - discount_pct / 100)
All data is synthetic/demo data (see data.py).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Query:
    number: int
    title: str
    question: str
    explanation: str
    sql: str


REVENUE = "oi.quantity * p.unit_price * (1 - oi.discount_pct / 100.0)"

QUERIES: list[Query] = [
    Query(
        1, "Filter and sort",
        "List customers from Lucknow, newest signups first.",
        "WHERE filters rows before sorting; ORDER BY ... DESC puts the latest signup_date first.",
        """
        SELECT customer_id, customer_name, city, segment, signup_date
        FROM customers
        WHERE city = 'Lucknow'
        ORDER BY signup_date DESC;
        """,
    ),
    Query(
        2, "Count by group",
        "How many customers are in each segment?",
        "GROUP BY collapses rows per segment; COUNT(*) counts rows in each group.",
        """
        SELECT segment, COUNT(*) AS customers
        FROM customers
        GROUP BY segment
        ORDER BY customers DESC;
        """,
    ),
    Query(
        3, "Revenue by category",
        "Total completed-order revenue per product category.",
        "Join order_items to products and orders, filter to completed orders, then SUM the line revenue per category.",
        f"""
        SELECT p.category,
               ROUND(SUM({REVENUE}), 2) AS revenue
        FROM order_items oi
        JOIN products p ON p.product_id = oi.product_id
        JOIN orders o   ON o.order_id = oi.order_id
        WHERE o.status = 'completed'
        GROUP BY p.category
        ORDER BY revenue DESC;
        """,
    ),
    Query(
        4, "HAVING: frequent buyers",
        "Which customers placed more than 8 completed orders?",
        "HAVING filters after grouping, unlike WHERE which filters before. COUNT(DISTINCT order_id) avoids double-counting multi-item orders.",
        """
        SELECT c.customer_name, COUNT(DISTINCT o.order_id) AS completed_orders
        FROM customers c
        JOIN orders o ON o.customer_id = c.customer_id
        WHERE o.status = 'completed'
        GROUP BY c.customer_id, c.customer_name
        HAVING COUNT(DISTINCT o.order_id) > 8
        ORDER BY completed_orders DESC;
        """,
    ),
    Query(
        5, "LEFT JOIN: customers with no orders",
        "Which customers have never placed an order?",
        "LEFT JOIN keeps every customer; customers with no matching order get NULL order columns, which the WHERE clause selects.",
        """
        SELECT c.customer_id, c.customer_name, c.city, c.signup_date
        FROM customers c
        LEFT JOIN orders o ON o.customer_id = c.customer_id
        WHERE o.order_id IS NULL
        ORDER BY c.customer_id;
        """,
    ),
    Query(
        6, "Top 10 customers by spend",
        "Who are the top 10 customers by completed-order revenue?",
        "Aggregate revenue per customer, sort descending, and LIMIT to 10.",
        f"""
        SELECT c.customer_name, c.city,
               ROUND(SUM({REVENUE}), 2) AS total_spent
        FROM customers c
        JOIN orders o      ON o.customer_id = c.customer_id
        JOIN order_items oi ON oi.order_id = o.order_id
        JOIN products p    ON p.product_id = oi.product_id
        WHERE o.status = 'completed'
        GROUP BY c.customer_id, c.customer_name, c.city
        ORDER BY total_spent DESC
        LIMIT 10;
        """,
    ),
    Query(
        7, "Monthly revenue trend",
        "Completed revenue by month in 2025.",
        "strftime('%Y-%m', order_date) extracts the year-month in SQLite so orders can be grouped by month.",
        f"""
        SELECT strftime('%Y-%m', o.order_date) AS month,
               COUNT(DISTINCT o.order_id) AS orders,
               ROUND(SUM({REVENUE}), 2) AS revenue
        FROM orders o
        JOIN order_items oi ON oi.order_id = o.order_id
        JOIN products p     ON p.product_id = oi.product_id
        WHERE o.status = 'completed'
        GROUP BY month
        ORDER BY month;
        """,
    ),
    Query(
        8, "Average order value",
        "What is the average value of a completed order?",
        "A subquery first totals each order, then AVG() averages those order totals. Averaging line items directly would give the wrong answer.",
        f"""
        SELECT ROUND(AVG(order_total), 2) AS avg_order_value,
               COUNT(*) AS completed_orders
        FROM (
            SELECT o.order_id, SUM({REVENUE}) AS order_total
            FROM orders o
            JOIN order_items oi ON oi.order_id = o.order_id
            JOIN products p     ON p.product_id = oi.product_id
            WHERE o.status = 'completed'
            GROUP BY o.order_id
        );
        """,
    ),
    Query(
        9, "CASE: customer value bands",
        "Label each customer High / Medium / Low value by total spend.",
        "CASE WHEN works like if/else inside SELECT. A CTE computes spend first so the CASE stays readable.",
        f"""
        WITH spend AS (
            SELECT c.customer_id, c.customer_name,
                   COALESCE(SUM(CASE WHEN o.status = 'completed'
                                     THEN {REVENUE} END), 0) AS total_spent
            FROM customers c
            LEFT JOIN orders o       ON o.customer_id = c.customer_id
            LEFT JOIN order_items oi ON oi.order_id = o.order_id
            LEFT JOIN products p     ON p.product_id = oi.product_id
            GROUP BY c.customer_id, c.customer_name
        )
        SELECT customer_name, ROUND(total_spent, 2) AS total_spent,
               CASE
                   WHEN total_spent >= 50000 THEN 'High'
                   WHEN total_spent >= 20000 THEN 'Medium'
                   ELSE 'Low'
               END AS value_band
        FROM spend
        ORDER BY total_spent DESC;
        """,
    ),
    Query(
        10, "Best-selling products",
        "Top 10 products by units sold on completed orders.",
        "SUM(quantity) per product, sorted descending. Units sold and revenue can rank products very differently.",
        """
        SELECT p.product_name, p.category, SUM(oi.quantity) AS units_sold
        FROM order_items oi
        JOIN products p ON p.product_id = oi.product_id
        JOIN orders o   ON o.order_id = oi.order_id
        WHERE o.status = 'completed'
        GROUP BY p.product_id, p.product_name, p.category
        ORDER BY units_sold DESC
        LIMIT 10;
        """,
    ),
    Query(
        11, "Order status mix",
        "What share of orders are completed, cancelled, and returned?",
        "100.0 * COUNT(*) / (SELECT COUNT(*) ...) turns counts into percentages; the .0 forces decimal division.",
        """
        SELECT status,
               COUNT(*) AS orders,
               ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM orders), 1) AS pct
        FROM orders
        GROUP BY status
        ORDER BY orders DESC;
        """,
    ),
    Query(
        12, "Revenue share by city",
        "Each city's share of total completed revenue.",
        "A window SUM() OVER () gives the grand total on every row, so each city can be divided by it without a self-join.",
        f"""
        SELECT c.city,
               ROUND(SUM({REVENUE}), 2) AS revenue,
               ROUND(100.0 * SUM({REVENUE}) / SUM(SUM({REVENUE})) OVER (), 1) AS pct_of_total
        FROM customers c
        JOIN orders o       ON o.customer_id = c.customer_id
        JOIN order_items oi ON oi.order_id = o.order_id
        JOIN products p     ON p.product_id = oi.product_id
        WHERE o.status = 'completed'
        GROUP BY c.city
        ORDER BY revenue DESC;
        """,
    ),
    Query(
        13, "Rank products within category",
        "Rank products by revenue inside their own category.",
        "RANK() OVER (PARTITION BY category ORDER BY revenue DESC) restarts ranking for each category.",
        f"""
        WITH product_revenue AS (
            SELECT p.category, p.product_name,
                   SUM({REVENUE}) AS revenue
            FROM order_items oi
            JOIN products p ON p.product_id = oi.product_id
            JOIN orders o   ON o.order_id = oi.order_id
            WHERE o.status = 'completed'
            GROUP BY p.category, p.product_name
        )
        SELECT category, product_name, ROUND(revenue, 2) AS revenue,
               RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS rank_in_category
        FROM product_revenue
        ORDER BY category, rank_in_category;
        """,
    ),
    Query(
        14, "Running total of monthly revenue",
        "Cumulative completed revenue month by month.",
        "SUM(revenue) OVER (ORDER BY month) adds each month to all previous months — a running total.",
        f"""
        WITH monthly AS (
            SELECT strftime('%Y-%m', o.order_date) AS month,
                   SUM({REVENUE}) AS revenue
            FROM orders o
            JOIN order_items oi ON oi.order_id = o.order_id
            JOIN products p     ON p.product_id = oi.product_id
            WHERE o.status = 'completed'
            GROUP BY month
        )
        SELECT month, ROUND(revenue, 2) AS revenue,
               ROUND(SUM(revenue) OVER (ORDER BY month), 2) AS running_total
        FROM monthly
        ORDER BY month;
        """,
    ),
    Query(
        15, "Month-over-month change with LAG",
        "How did revenue change versus the previous month?",
        "LAG(revenue) OVER (ORDER BY month) reads the previous row's revenue; the first month has no previous row, so it is NULL.",
        f"""
        WITH monthly AS (
            SELECT strftime('%Y-%m', o.order_date) AS month,
                   SUM({REVENUE}) AS revenue
            FROM orders o
            JOIN order_items oi ON oi.order_id = o.order_id
            JOIN products p     ON p.product_id = oi.product_id
            WHERE o.status = 'completed'
            GROUP BY month
        )
        SELECT month, ROUND(revenue, 2) AS revenue,
               ROUND(revenue - LAG(revenue) OVER (ORDER BY month), 2) AS change_vs_prev_month
        FROM monthly
        ORDER BY month;
        """,
    ),
    Query(
        16, "Each customer's latest order",
        "Most recent completed order date per customer.",
        "MAX(order_date) per customer. Dates are stored as ISO text (YYYY-MM-DD), so MAX works chronologically.",
        """
        SELECT c.customer_name, MAX(o.order_date) AS latest_order,
               COUNT(DISTINCT o.order_id) AS completed_orders
        FROM customers c
        JOIN orders o ON o.customer_id = c.customer_id
        WHERE o.status = 'completed'
        GROUP BY c.customer_id, c.customer_name
        ORDER BY latest_order DESC;
        """,
    ),
    Query(
        17, "Products priced above category average",
        "Which products cost more than their category's average price?",
        "A correlated subquery computes the average price for the same category as the outer row.",
        """
        SELECT p.product_name, p.category, p.unit_price,
               ROUND((SELECT AVG(p2.unit_price) FROM products p2
                      WHERE p2.category = p.category), 2) AS category_avg_price
        FROM products p
        WHERE p.unit_price > (SELECT AVG(p2.unit_price) FROM products p2
                              WHERE p2.category = p.category)
        ORDER BY p.category, p.unit_price DESC;
        """,
    ),
    Query(
        18, "Self-join: employees and managers",
        "List each employee with their manager's name.",
        "Joining employees to itself: e.manager_id matches m.employee_id. LEFT JOIN keeps top managers whose manager_id is NULL.",
        """
        SELECT e.employee_name AS employee,
               e.department,
               COALESCE(m.employee_name, '(no manager)') AS manager
        FROM employees e
        LEFT JOIN employees m ON m.employee_id = e.manager_id
        ORDER BY e.employee_id;
        """,
    ),
    Query(
        19, "Sales rep performance",
        "Completed orders and revenue handled by each sales rep.",
        "Orders carry employee_id, so joining employees shows who handled what. Only sales reps appear because only they take orders in this dataset.",
        f"""
        SELECT e.employee_name,
               COUNT(DISTINCT o.order_id) AS completed_orders,
               ROUND(SUM({REVENUE}), 2) AS revenue
        FROM employees e
        JOIN orders o       ON o.employee_id = e.employee_id
        JOIN order_items oi ON oi.order_id = o.order_id
        JOIN products p     ON p.product_id = oi.product_id
        WHERE o.status = 'completed'
        GROUP BY e.employee_id, e.employee_name
        ORDER BY revenue DESC;
        """,
    ),
    Query(
        20, "Discount impact",
        "How much revenue was given away as discounts on completed orders?",
        "Gross revenue minus net revenue equals discount value. Comparing the two shows the cost of discounting.",
        """
        SELECT ROUND(SUM(oi.quantity * p.unit_price), 2) AS gross_revenue,
               ROUND(SUM(oi.quantity * p.unit_price * (1 - oi.discount_pct / 100.0)), 2) AS net_revenue,
               ROUND(SUM(oi.quantity * p.unit_price * oi.discount_pct / 100.0), 2) AS discount_given
        FROM order_items oi
        JOIN products p ON p.product_id = oi.product_id
        JOIN orders o   ON o.order_id = oi.order_id
        WHERE o.status = 'completed';
        """,
    ),
]
