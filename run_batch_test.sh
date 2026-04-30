#!/bin/bash

echo "Testing Different Batch Sizes"
echo "=============================="
echo

# Test different batch sizes
for BATCH_SIZE in 1 3 5; do
    echo "🧪 Testing Batch Size: $BATCH_SIZE"
    echo "----------------------------------"
    
    # Unique log files for each test
    SERVER_LOG="server_batch_${BATCH_SIZE}.log"
    CLIENT_LOG="client_batch_${BATCH_SIZE}.log"
    CSV_LOG="ittp_log_batch_${BATCH_SIZE}.csv"
    
    echo "🖥️  Starting server..."
    python3 -u server.py > "$SERVER_LOG" 2>&1 &
    SERVER_PID=$!
    sleep 2
    
    echo "📡 Starting client (batch=$BATCH_SIZE)..."
    python3 -u client.py --batch $BATCH_SIZE --duration 30 > "$CLIENT_LOG" 2>&1
    
    echo "🛑 Stopping server..."
    kill $SERVER_PID 2>/dev/null
    wait $SERVER_PID 2>/dev/null
    
    # Rename CSV
    if [ -f "ittp_server_log.csv" ]; then
        mv ittp_server_log.csv "$CSV_LOG"
        echo "📊 CSV saved: $CSV_LOG"
    fi
    
    # Quick analysis
    if [ -f "$CSV_LOG" ]; then
        PACKETS=$(wc -l < "$CSV_LOG")
        echo "📈 Packets received: $((PACKETS - 1))"  # Subtract header
    fi
    
    echo
done

echo "✅ Batch Size Tests Complete!"
echo
echo "Generated files:"
echo "  - ittp_log_batch_1.csv"
echo "  - ittp_log_batch_3.csv" 
echo "  - ittp_log_batch_5.csv"
echo
echo "Compare efficiency:"
echo "  python analyze_results.py ittp_log_batch_1.csv"
echo "  python analyze_results.py ittp_log_batch_3.csv"
echo "  python analyze_results.py ittp_log_batch_5.csv"