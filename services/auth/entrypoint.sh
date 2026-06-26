#!/bin/bash
set -e

if [ -f "/app/protos/auth.proto" ]; then
    echo "Compiling protobuf files..."
    python3 -m grpc_tools.protoc -I/app/protos --python_out=/app --grpc_python_out=/app /app/protos/auth.proto
fi

# Python snippet to check database connectivity
python3 -c "
import socket
import time
import sys

host = '${POSTGRES_SERVER:-postgres}'
port = 5432
print(f'Checking database connection to {host}:{port}...')

for _ in range(30):
    try:
        with socket.create_connection((host, port), timeout=2):
            print('Database is up and responsive!')
            sys.exit(0)
    except Exception as e:
        print(f'Database not ready yet ({e}), sleeping 1s...')
        time.sleep(1)

print('Timeout waiting for database!')
sys.exit(1)
"

echo "Running Alembic migrations..."
alembic upgrade head

if [ "$#" -gt 0 ]; then
    echo "Running custom command: $@"
    exec "$@"
else
    echo "Starting Auth Service (FastAPI)..."
    uvicorn app.main:app --host 0.0.0.0 --port 8000 &
    
    echo "Starting Auth Service (gRPC)..."
    exec python3 app/grpc_server.py
fi
