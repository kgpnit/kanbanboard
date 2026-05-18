#!/usr/bin/env bash
set -euo pipefail

IMAGE_NAME="pm-app"
CONTAINER_NAME="pm-app"
VOLUME_NAME="pm-data"
PORT="8000"
ENV_ARGS=()

if [ -f ".env" ]; then
  ENV_ARGS=(--env-file ".env")
fi

docker build -t "$IMAGE_NAME" .

if [ "$(docker ps -a --filter "name=^/${CONTAINER_NAME}$" --format "{{.Names}}")" = "$CONTAINER_NAME" ]; then
  docker rm -f "$CONTAINER_NAME" >/dev/null
fi

docker volume create "$VOLUME_NAME" >/dev/null
docker run -d --name "$CONTAINER_NAME" -p "${PORT}:8000" -v "${VOLUME_NAME}:/app/backend/data" "${ENV_ARGS[@]}" "$IMAGE_NAME" >/dev/null

for attempt in $(seq 1 30); do
  if curl -fsS "http://localhost:${PORT}/api/health" >/dev/null; then
    break
  fi
  if [ "$attempt" = "30" ]; then
    curl -fsS "http://localhost:${PORT}/api/health" >/dev/null
  fi
  sleep 1
done

echo "Project Management MVP running at http://localhost:${PORT}"
echo "Health check: http://localhost:${PORT}/api/health"
