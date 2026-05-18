#!/usr/bin/env bash
set -euo pipefail

CONTAINER_NAME="pm-app"

if [ "$(docker ps -a --filter "name=^/${CONTAINER_NAME}$" --format "{{.Names}}")" = "$CONTAINER_NAME" ]; then
  docker rm -f "$CONTAINER_NAME" >/dev/null
  echo "Stopped ${CONTAINER_NAME}"
else
  echo "${CONTAINER_NAME} is not running"
fi
