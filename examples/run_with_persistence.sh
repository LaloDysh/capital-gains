#!/bin/bash

echo "=== Running Nubank Test Cases with Persistence ==="

# Setup database
python scripts/setup_db.py

echo "Case #1 with persistence:"
python main_with_persistence.py < examples/input_case1.txt

echo "Case #2 with persistence:"
python main_with_persistence.py < examples/input_case2.txt

echo "=== Portfolio History ==="
python main_with_persistence.py --history

echo "=== Exporting Portfolio Data ==="
python scripts/export_portfolio.py default portfolio_export.json

echo "=== Done ==="