"""Command-line runner for the SQL Practice Lab.

Examples:
    python -m sql_lab.runner --list
    python -m sql_lab.runner --query 3
    python -m sql_lab.runner --all --limit 5
"""

from __future__ import annotations

import argparse
import sqlite3

from .data import build_database
from .queries import QUERIES, Query


def run_query(conn: sqlite3.Connection, query: Query) -> tuple[list[str], list[tuple]]:
    cursor = conn.execute(query.sql)
    columns = [description[0] for description in cursor.description]
    return columns, cursor.fetchall()


def print_table(columns: list[str], rows: list[tuple], limit: int) -> None:
    shown = rows[:limit]
    widths = [
        max(len(str(column)), *(len(str(row[i])) for row in shown)) if shown else len(str(column))
        for i, column in enumerate(columns)
    ]
    print(" | ".join(str(column).ljust(widths[i]) for i, column in enumerate(columns)))
    print("-+-".join("-" * width for width in widths))
    for row in shown:
        print(" | ".join(str(value).ljust(widths[i]) for i, value in enumerate(row)))
    if len(rows) > limit:
        print(f"... ({len(rows) - limit} more rows)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run SQL practice queries on synthetic data.")
    parser.add_argument("--list", action="store_true", help="list all 20 queries")
    parser.add_argument("--query", type=int, help="run one query by number (1-20)")
    parser.add_argument("--all", action="store_true", help="run every query")
    parser.add_argument("--limit", type=int, default=10, help="rows to show per query")
    args = parser.parse_args()

    if args.list:
        for query in QUERIES:
            print(f"{query.number:>2}. {query.title} — {query.question}")
        return

    selected = QUERIES if args.all else [q for q in QUERIES if q.number == args.query]
    if not selected:
        parser.error("choose --list, --all, or --query N where N is 1-20")

    conn = build_database()
    try:
        for query in selected:
            print(f"\n=== Query {query.number}: {query.title} ===")
            print(f"Question: {query.question}")
            print(f"Why it works: {query.explanation}")
            columns, rows = run_query(conn, query)
            print_table(columns, rows, args.limit)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
