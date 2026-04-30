#!/bin/bash

echo "Starting 30-Second Interval Test..."
echo "Sensor will send data every 30 seconds"
echo

SERVER_LOG="server_interval_30s.log"
CLIENT_LOG="client_interval_30s.log"
CSV_LOG="ittp_log_30s.csv"
TEST_DURATION=120  # 2 minutes for few packets

echo "🖥️  Starting ITTP server..."
python3 -u server.py > "$SERVER_LOG" 2>&1 &
SERVER_PID=$!
echo "Server started with PID: $SERVER_PID"
sleep 2

echo "📡 Starting ITTP client (30-second intervals, $TEST_DURATION seconds)..."
python3 -u client.py --interval 30 --duration $TEST_DURATION > "$CLIENT_LOG" 2>&1 &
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
echo "✅ 30-Second Interval Test Complete!"
echo "Logs: $SERVER_LOG, $CLIENT_LOG, $CSV_LOG"
echo "3/4 packets expected in 2 minutes"