#!/bin/bash

echo "Running ALL Interval Tests: 1s, 5s, 30s"
echo "========================================"
echo

# Run 1-second test (baseline)
echo "1️⃣  Testing 1-second interval..."
bash baseline_test.sh
echo

# Run 5-second test
echo "2️⃣  Testing 5-second interval..."
bash run_interval_5s.sh
echo

# Run 30-second test
echo "3️⃣  Testing 30-second interval..."
bash run_interval_30s.sh
echo

echo "========================================"
echo "✅ All Interval Tests Completed!"
echo
echo "Generated CSV files:"
echo "  - ittp_log_1s.csv    (1-second interval)"
echo "  - ittp_log_5s.csv    (5-second interval)"
echo "  - ittp_log_30s.csv   (30-second interval)"
echo
echo "Run analyze_results.py on each file to compare metrics!"