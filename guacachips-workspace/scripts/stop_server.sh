#!/bin/bash

PID_FILE="server.pid"

if [ ! -f "$PID_FILE" ]; then
    echo "Error: Server not running (no PID file found)"
    exit 1
fi

PID=$(cat "$PID_FILE")

if kill -0 $PID 2>/dev/null; then
    echo "Stopping NeuTTS server (PID: $PID)..."
    kill $PID
    rm -f "$PID_FILE"
    echo "✓ Server stopped"
else
    echo "Warning: Process $PID not found (already stopped?)"
    rm -f "$PID_FILE"
fi
