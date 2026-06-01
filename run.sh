#!/bin/bash

echo "🚀 Starting Procurement Graph System (FULL AUTO MODE)..."

# -----------------------------
# 1. Start PostgreSQL
# -----------------------------
echo "🗄️ Starting PostgreSQL..."
sudo service postgresql start

# -----------------------------
# 2. Go to project root
# -----------------------------
cd "$(dirname "$0")"

# -----------------------------
# 3. Activate venv
# -----------------------------
echo "🐍 Activating virtual environment..."
source venv/bin/activate

# -----------------------------
# 4. Pick free port
# -----------------------------
PORTS=(8000 8001 8002)
PORT=""

echo "🔍 Finding free port..."

for P in "${PORTS[@]}"; do
    if ! lsof -i:$P > /dev/null; then
        PORT=$P
        break
    else
        echo "⚠️ Port $P in use"
    fi
done

# fallback cleanup if none free
if [ -z "$PORT" ]; then
    echo "💀 All ports busy — freeing them..."
    for P in "${PORTS[@]}"; do
        fuser -k $P/tcp 2>/dev/null
    done
    PORT=8000
fi

echo "✅ Using port: $PORT"

# -----------------------------
# 5. Clean old ngrok
# -----------------------------
echo "🌐 Stopping old ngrok..."
pkill ngrok 2>/dev/null

# -----------------------------
# 6. Start FastAPI (background)
# -----------------------------
echo "⚡ Starting FastAPI..."
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port $PORT &
API_PID=$!

sleep 2

# -----------------------------
# 7. Start ngrok on same port
# -----------------------------
echo "🌍 Starting ngrok tunnel..."

ngrok http $PORT > ngrok.log &
NGROK_PID=$!

sleep 3

# -----------------------------
# 8. Extract public URL
# -----------------------------
echo "🔎 Fetching ngrok URL..."

NGROK_URL=$(curl -s http://127.0.0.1:4040/api/tunnels \
| grep -o 'https://[a-zA-Z0-9.-]*\.ngrok-free\.app' \
| head -n 1)

# -----------------------------
# 9. Output results
# -----------------------------
echo ""
echo "=================================="
echo "🚀 SYSTEM READY"
echo "=================================="
echo "Local API:   http://127.0.0.1:$PORT"
echo "Public API:  $NGROK_URL"
echo "=================================="
echo ""

echo "👉 Use PUBLIC API in Lovable:"
echo "$NGROK_URL"
echo ""

# -----------------------------
# 10. Keep script alive
# -----------------------------
wait $API_PID
