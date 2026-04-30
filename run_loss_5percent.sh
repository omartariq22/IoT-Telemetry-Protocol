
# ITTP 5% Packet Loss Test
# Simulates poor network conditions with 5% packet loss

echo "Starting 5% Packet Loss Test..."
echo "This will randomly drop 5% of packets between client and server"
echo

# Configuration
INTERFACE="lo"  # Loopback interface (localhost)
LOSS_PERCENT="5%"
SERVER_LOG="server_loss_5percent.log"
CLIENT_LOG="client_loss_5percent.log"
TEST_DURATION=20

echo "Test Configuration:"
echo "  - Packet Loss: $LOSS_PERCENT"
echo "  - Interface: $INTERFACE" 
echo "  - Duration: $TEST_DURATION seconds"
echo

# Step 1: Apply 5% packet loss to network
echo "🔧 Applying 5% packet loss to network..."
sudo tc qdisc add dev $INTERFACE root netem loss $LOSS_PERCENT

if [ $? -eq 0 ]; then
    echo "✅ Network impairment applied: 5% packet loss active"
else
    echo "❌ Failed to apply network impairment"
    exit 1
fi

# Step 2: Start server in background
echo "🖥️  Starting ITTP server..."
python3 -u server.py > "$SERVER_LOG" 2>&1 &
SERVER_PID=$!
echo "Server started with PID: $SERVER_PID"
sleep 2  # Give server time to start

# Step 3: Run client
echo "📡 Starting ITTP client (will run for $TEST_DURATION seconds)..."
python3 -u client.py > "$CLIENT_LOG" 2>&1 &
CLIENT_PID=$!

# Step 4: Wait for test duration
echo "⏰ Running test for $TEST_DURATION seconds..."
sleep $TEST_DURATION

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
echo "📊 Test Complete!"
echo "Log files created:"
echo "  - Server: $SERVER_LOG" 
echo "  - Client: $CLIENT_LOG"
echo "  - CSV: ittp_server_log.csv"
echo
echo "Next: Run 'python analyze_results.py' to see the impact of packet loss!"