#!/bin/bash

# -----------------------------
# ITTP Delay + Jitter Test
# -----------------------------
# Simulates high-latency network with 100ms delay and 10ms jitter

echo "Starting Delay + Jitter Test..."
echo "This will add 100ms delay with 10ms jitter to all packets"
echo

# Configuration
INTERFACE="lo"           # Loopback interface
DELAY="100ms"            # Base delay
JITTER="10ms"            # Random variation
SERVER_LOG="server_delay_jitter.log"
CLIENT_LOG="client_delay_jitter.log"
TEST_DURATION=20

echo "Test Configuration:"
echo "  - Delay: $DELAY"
echo "  - Jitter: $JITTER"
echo "  - Interface: $INTERFACE"
echo "  - Duration: $TEST_DURATION seconds"
echo

# Step 1: Apply delay + jitter to network
echo "🔧 Applying $DELAY delay with $JITTER jitter..."
sudo tc qdisc add dev $INTERFACE root netem delay $DELAY $JITTER

if [ $? -eq 0 ]; then
    echo "✅ Network impairment applied: Delay + Jitter active"
else
    echo "❌ Failed to apply network impairment"
    exit 1
fi

# Step 2: Start server in background
echo "🖥️  Starting ITTP server..."
python3 -u server.py > "$SERVER_LOG" 2>&1 &
SERVER_PID=$!
echo "Server started with PID: $SERVER_PID"
sleep 3  # Extra time because packets are delayed now

# Step 3: Run client
echo "📡 Starting ITTP client (will run for $TEST_DURATION seconds)..."
python3 -u client.py > "$CLIENT_LOG" 2>&1 &
CLIENT_PID=$!

# Step 4: Wait for test duration (plus extra for delayed packets)
EXTENDED_DURATION=$((TEST_DURATION + 5))
echo "⏰ Running test for $EXTENDED_DURATION seconds (extra time for delayed packets)..."
sleep $EXTENDED_DURATION

# Step 5: Stop client and server
echo "🛑 Stopping client and server..."
kill $CLIENT_PID 2>/dev/null
kill $SERVER_PID 2>/dev/null
wait $SERVER_PID 2>/dev/null

# Step 6: Remove network impairment
echo "🔧 Removing network impairment..."
sudo tc qdisc del dev $INTERFACE root

if [ $? -eq 0 ]; then
    echo "✅ Network impairment removed"
else
    echo "⚠️  Warning: Could not remove network impairment"
fi

# Step 7: Show results
echo
echo "📊 Delay + Jitter Test Complete!"
echo "Log files created:"
echo "  - Server: $SERVER_LOG"
echo "  - Client: $CLIENT_LOG"
echo "  - CSV: ittp_server_log.csv"
echo
echo "What to expect:"
echo "  - Packets arrived ~100ms late"
echo "  - Some packets may arrive out of order"
echo "  - Server should reorder by timestamp"
echo
echo "Next: Run 'python analyze_results.py' to see the impact!"