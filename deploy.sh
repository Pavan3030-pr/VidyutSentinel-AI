#!/bin/bash
set -eu
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log &
ml=$!
/opt/java/openjdk/bin/java -Xms32m -Xmx130m -XX:ActiveProcessorCount=1 -XX:+UseSerialGC -jar api.jar --server.address=0.0.0.0 --server.port="${PORT:-10000}" &
api=$!
trap 'kill "$api" "$ml" 2>/dev/null || true' EXIT
trap 'exit 0' INT TERM
wait -n
exit 1
