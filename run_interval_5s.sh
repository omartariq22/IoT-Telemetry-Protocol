#!/bin/bash

echo "Starting 5-Second Interval Test..."
echo "Sensor will send data every 5 seconds"
echo

SERVER_LOG="server_interval_5s.log"
CLIENT_LOG="client_interval_5s.log"
CSV_LOG="ittp_log_5s.csv"
TEST_DURATION=60  # Longer test for slow intervals

echo "🖥️  Starting ITTP server..."
python3 -u server.py > "$SERVER_LOG" 2>&1 &
SERVER_PID=$!
echo "Server started with PID: $SERVER_PID"
sleep 2

echo "📡 Starting ITTP client (5-second intervals, $TEST_DURATION seconds)..."
python3 -u client.py --interval 5 --duration $TEST_DURATION > "$CLIENT_LOG" 2>&1 &
CLIENT_PID=$!

echo "⏰ Running test for $TEST_DURATION seconds..."
sleep $TEST_DURATION

echo "🛑 Stopping client and server..."
kill $CLIENT_PID 2>/dev/null
kill $SERVER_PID 2>/dev/null
wait $SERVER_PID 2>/dev/null

# Rename CSV for this test
if [ -f "ittp_server_log.csv" ]; then
    mv ittp_server_log.csv "$CSV_LOG"
    echo "📁 Log saved: $CSV_LOG"
fi

echo
echo "✅ 5-Second Interval Test Complete!"
echo "Logs: $SERVER_LOG, $CLIENT_LOG, $CSV_LOG"