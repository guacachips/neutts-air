#!/bin/bash

PID_FILE="server.pid"
LOG_FILE="server.log"
SERVER_URL="http://localhost:8000"

if [ -f "$PID_FILE" ]; then
    echo "Error: Server already running (PID: $(cat $PID_FILE))"
    echo "Stop it first with: ./stop_server.sh"
    exit 1
fi

echo "Starting NeuTTS server..."
echo "This will take 30-45 seconds to load models..."

uvicorn server:app --host 0.0.0.0 --port 8000 > "$LOG_FILE" 2>&1 &
SERVER_PID=$!
echo $SERVER_PID > "$PID_FILE"

echo -n "Loading models"
for i in {1..90}; do
    sleep 1
    if curl -s "$SERVER_URL/health" > /dev/null 2>&1; then
        echo ""
        echo "✓ Server ready at $SERVER_URL"
        echo "  PID: $SERVER_PID"
        echo "  Logs: $LOG_FILE"
        echo ""
        echo "Generate audio with:"
        echo "  python generate_client.py --text \"Your text\" --ref_codes ../references/myvoice.pt --ref_text ../references/myvoice.txt"
        exit 0
    fi
    echo -n "."
done

echo ""
echo "Error: Server failed to start within 90 seconds"
echo "Check logs: tail -f $LOG_FILE"
kill $SERVER_PID 2>/dev/null
rm -f "$PID_FILE"
exit 1
